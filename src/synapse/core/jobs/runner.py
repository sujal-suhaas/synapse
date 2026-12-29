"""A spawned diagnostic writes one stage. It never opens the metadata database."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from synapse.core.jobs.domain import encoded, result_bytes, segment
from synapse.storage.catalog import Claim
from synapse.storage.files import gate, output_path, write_new

if sys.platform == "win32":
    from multiprocessing.connection import PipeConnection as Connection
else:
    from multiprocessing.connection import Connection

Channel = Connection


def exchange(pipe: Connection, message: list[str | int]) -> bool:
    pipe.send_bytes(encoded(message))
    if not pipe.poll(10):
        raise TimeoutError
    return pipe.recv_bytes(16) == b"go"


def run(root: Path, claim: Claim, pipe: Connection, interval: float) -> None:
    try:
        with pipe, gate(root, "worker"):
            if not exchange(pipe, ["ready", claim.attempt, claim.generation]):
                return
            error = sum(map(segment, range(claim.completed)))
            if error != claim.error_mm:
                pipe.send_bytes(b'["failed"]')
                return
            for index in range(claim.completed, claim.total):
                time.sleep(interval)
                value = segment(index)
                error += value
                if not exchange(pipe, ["step", index + 1, value]):
                    return
            write_new(
                output_path(root, claim.artifact, staging=True),
                result_bytes(claim.job, claim.total, error),
            )
            pipe.send_bytes(b'["complete"]')
    except (EOFError, BrokenPipeError, TimeoutError):
        # Lost supervision. Never publish or request another step without the coordinator.
        return


def receive(pipe: Connection) -> list[str | int]:
    value = json.loads(pipe.recv_bytes(256))
    if (
        not isinstance(value, list)
        or not 1 <= len(value) <= 3
        or any(type(part) not in (str, int) for part in value)
    ):
        raise ValueError("invalid worker message")
    return value
