"""Isolated real loopback service for verify_console.py. No external listener."""

from __future__ import annotations

import os
import socket
import sys
import tempfile
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from threading import Thread

from synapse.api.launcher import server_for
from synapse.api.service import build
from synapse.api.session import Sessions
from synapse.core.resources import Profile, Refused, Request, Reservations
from synapse.monitoring.sensors import Sensors
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory


@contextmanager
def budget(root: Path, limits: Profile) -> Iterator[None]:
    if "--timed" not in sys.argv:
        yield
        return
    source = Sensors(root)
    try:
        data = source.sample()
        if (
            data["plugged"] is not True
            or (data["ram_available_bytes"] or 0) < limits.ram_headroom
            or source.gpu.issue not in (None, "cpu_selected")
            or source.gpu.alias
            and (
                data["thermal_throttle"] is not False
                or data["power_brake"] is not False
                or data["gpu_temperature_c"] is None
                or data["gpu_temperature_c"] >= 75
            )
        ):
            raise Refused("Timing preflight requires external power, cooling and headroom.")
    finally:
        source.close()
    ledger = Reservations(root, limits)
    token, _ = ledger.reserve(Request("temporary", 32 * 1024**2), exclusive=True)
    try:
        directory(root, ".runtime", "diagnostics", "console")
        yield
    finally:
        ledger.release(token)


def main() -> None:
    if sys.stdout.isatty() or sys.stdin.isatty():
        raise SystemExit("Use verify_console.py to open private control pipes.")
    root = Path.cwd().resolve()
    limits = Profile.load(root / "configs/hardware/laptop.json")
    scratch = directory(root, ".runtime", "qa")
    with (
        budget(root, limits),
        tempfile.TemporaryDirectory(dir=scratch) as folder,
        socket.socket() as sock,
    ):
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sessions = Sessions(port)
        book = Catalog(Path(folder), limits)
        config = directory(book.root, "configs", "hardware") / "laptop.json"
        config.write_bytes((root / "configs/hardware/laptop.json").read_bytes())
        if "--intake" in sys.argv:
            sys.path.insert(0, str(root))
            from tests.intake_samples import bundle, demo

            inbox = directory(book.root, "demos", "inbox") / "Session A"
            inbox.mkdir()
            (inbox / "match.dem").write_bytes(demo())
            (inbox / "review.zip").write_bytes(
                bundle(
                    {
                        "same.dem": demo(),
                        "independent.dem": demo(b"de_anubis"),
                        "../escape.dem": demo(),
                        "nested.zip": b"nested",
                    }
                )
            )
            (inbox.parent / "unsupported.rar").write_bytes(b"unsupported")
        service = server_for(build(book, sessions, workspace=root), port)
        thread = Thread(target=service.run, kwargs={"sockets": [sock]})
        thread.start()
        try:
            start = time.monotonic()
            while not service.started:
                if not thread.is_alive() or time.monotonic() - start > 20:
                    raise RuntimeError("Test service could not start")
                time.sleep(0.02)
            print(sessions.origin, flush=True)
            # A synchronous read held open on a Windows input pipe can delay
            # the spawned interpreter. Poll only our private test pipe.
            fd = sys.stdin.fileno()
            os.set_blocking(fd, False)
            while thread.is_alive():
                try:
                    command = os.read(fd, 1)
                except BlockingIOError:
                    time.sleep(0.05)
                    continue
                if command != b"p":
                    break
                print(sessions.issue(), flush=True)
        finally:
            service.should_exit = True
            thread.join(20)
            if thread.is_alive():
                raise RuntimeError("Test service could not stop")


if __name__ == "__main__":
    try:
        main()
    except Refused as error:
        raise SystemExit(str(error)) from None
