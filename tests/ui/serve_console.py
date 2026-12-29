"""Isolated real loopback service for verify_console.py. No external listener."""

from __future__ import annotations

import os
import socket
import sys
import tempfile
import time
from pathlib import Path
from threading import Thread

from synapse.api.launcher import server_for
from synapse.api.service import build
from synapse.api.session import Sessions
from synapse.core.resources import Profile
from synapse.storage.catalog import Catalog
from synapse.storage.files import directory


def main() -> None:
    if sys.stdout.isatty() or sys.stdin.isatty():
        raise SystemExit("Use verify_console.py to open private control pipes.")
    root = Path.cwd().resolve()
    limits = Profile.load(root / "configs/hardware/laptop.json")
    scratch = directory(root, ".runtime", "qa")
    with tempfile.TemporaryDirectory(dir=scratch) as folder, socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sessions = Sessions(port)
        book = Catalog(Path(folder), limits)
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
    main()
