"""Short-lived reader process. Only the coordinator can write the catalog."""

from __future__ import annotations

import json
import multiprocessing as mp
import re
import sys
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path
from time import monotonic

from synapse.core.jobs.domain import Fault, encoded
from synapse.core.jobs.runner import Channel, exchange
from synapse.core.resources import Refused
from synapse.storage.files import gate

from .header import Header
from .inspection import Candidate, inspect_selection, transfer
from .limits import LIMITS
from .scheduler import Attempt


def _restrict(event: str, args: tuple[object, ...]) -> None:
    # Defense in depth for this stdlib-only reader. This is not an OS sandbox.
    if event.startswith(
        ("socket.", "subprocess.", "os.spawn", "os.exec", "os.system", "os.startfile")
    ):
        raise PermissionError


def _run(root: Path, pipe: Channel, ids: list[str], job: Attempt | None) -> None:
    with pipe:
        try:
            with gate(root, "worker"):
                sys.addaudithook(_restrict)
                if not exchange(pipe, ["ready"]):
                    return
                if job is None:
                    rows = inspect_selection(root, ids, cancel=pipe.poll)
                    pipe.send_bytes(encoded(["preview", [asdict(c) for c in rows]]))
                else:

                    def callback(amount: int) -> None:
                        if not exchange(pipe, ["progress", amount]):
                            raise Fault("worker_stopped")

                    transfer(root, job.candidate, job.attempt, job.existing, callback)
                    pipe.send_bytes(b'["verified"]')
        except (OSError, Fault, Refused, ValueError, TimeoutError) as error:
            code = error.code if isinstance(error, Fault) else "input_unavailable"
            try:
                pipe.send_bytes(encoded(["error", code]))
            except OSError:
                pass


def _decode(raw: object, ids: list[str]) -> list[Candidate]:
    if not isinstance(raw, list) or not 0 < len(raw) <= LIMITS.members:
        raise Fault("invalid_worker_result")
    results = []
    for row in raw:
        if not isinstance(row, dict):
            raise Fault("invalid_worker_result")
        try:
            obj = row.pop("header")
            header = Header(**obj) if obj is not None else None
            c = Candidate(header=header, **row)
            if (
                c.identity not in ids
                or type(c.member) is not int
                or not -1 <= c.member < LIMITS.members
                or type(c.size) is not int
                or not 0 <= c.size < 2**63
            ):
                raise ValueError
            if c.reason is not None:
                if not re.fullmatch("[a-z_]{1,48}", c.reason) or header or c.sha256:
                    raise ValueError
            elif (
                not header
                or not 0 < c.size <= LIMITS.member_bytes
                or not re.fullmatch("[a-f0-9]{64}", c.sha256 or "")
                or (
                    header.map_name is not None
                    and not re.fullmatch("(de|cs|ar|gd|dz)_[a-z0-9_]{1,48}", header.map_name)
                )
                or any(
                    value is not None and (type(value) is not int or not 0 < value < 2**31)
                    for value in (header.build, header.protocol)
                )
            ):
                raise ValueError
        except (TypeError, ValueError, KeyError):
            raise Fault("invalid_worker_result") from None
        results.append(c)
    if (
        len({(c.identity, c.member) for c in results}) != len(results)
        or {c.identity for c in results} != set(ids)
        or sum(c.size for c in results if not c.reason) > LIMITS.batch_bytes
    ):
        raise Fault("invalid_worker_result")
    return results


def _supervise(
    pipe: Channel,
    ids: list[str],
    job: Attempt | None,
    service: Callable[[int | None], None],
) -> list[Candidate]:
    now = monotonic()
    deadline = now + (LIMITS.item_seconds if job else LIMITS.preview_seconds) + 5
    ready = False
    last = now
    while monotonic() < deadline:
        if not pipe.poll(0.25):
            service(None)
            if job and monotonic() - last > 15:
                raise Fault("worker_stopped")
            continue
        last = monotonic()
        message = json.loads(pipe.recv_bytes(128 * 1024))
        if not isinstance(message, list) or not 1 <= len(message) <= 2:
            break
        if (
            message[0] == "error"
            and len(message) == 2
            and isinstance(message[1], str)
            and re.fullmatch("[a-z_]{1,48}", message[1])
        ):
            raise Fault(message[1])
        if not ready and message == ["ready"]:
            ready = True
            service(None)
        elif not ready:
            break
        elif job and message == ["verified"]:
            service(None)
            return []
        elif not job and message[0] == "preview" and len(message) == 2:
            service(None)
            return _decode(message[1], ids)
        elif job and message[0] == "progress" and len(message) == 2 and type(message[1]) is int:
            service(message[1])
        else:
            break
        pipe.send_bytes(b"go")
    else:
        raise Fault("time_limit")
    raise Fault("invalid_worker_result")


def execute(
    root: Path, ids: list[str], job: Attempt | None, service: Callable[[int | None], None]
) -> list[Candidate]:
    """Bound all replies, close on loss of supervision and prove exit before publication."""
    ctx = mp.get_context("spawn")
    owner, child = ctx.Pipe(duplex=True)
    process = ctx.Process(
        target=_run, args=(root, child, ids, job), name="synapse-intake", daemon=True
    )
    try:
        with owner:
            try:
                process.start()
            finally:
                child.close()
            try:
                result = _supervise(owner, ids, job, service)
            except Fault:
                try:
                    owner.send_bytes(b"stop")
                except OSError:
                    pass
                raise
    except (ValueError, EOFError, OSError):
        raise Fault("worker_stopped") from None
    finally:
        if process.pid is not None:
            process.join(2)
            if process.is_alive():
                process.terminate()
                process.join(3)
            if process.is_alive():
                raise Fault("worker_still_active", 503)
        exitcode = process.exitcode
        process.close()
    if exitcode != 0:
        raise Fault("worker_stopped")
    return result
