"""An owner thread controls a single local worker independently of HTTP lifetimes."""

from __future__ import annotations

import multiprocessing as mp
import sqlite3
from collections.abc import Callable
from contextlib import ExitStack
from multiprocessing.process import BaseProcess
from threading import Event, Thread
from time import monotonic
from types import TracebackType

from synapse.core.jobs import runner
from synapse.core.jobs.domain import Fault
from synapse.core.resources import Refused
from synapse.storage.catalog import Catalog, Claim
from synapse.storage.files import gate


class Supervisor:
    def __init__(
        self,
        book: Catalog,
        *,
        interval: float = 0.5,
        dispatch_hold: Callable[[], str | None] | None = None,
    ) -> None:
        self.book = book
        self.dispatch_hold = dispatch_hold or (lambda: None)
        self.interval = interval
        self.closing = Event()
        self.active: BaseProcess | None = None
        self.fault: str | None = None
        self._locks = ExitStack()
        self.thread = Thread(target=self._loop, name="synapse-owner", daemon=True)

    def __enter__(self) -> Supervisor:
        try:
            self._locks.enter_context(gate(self.book.root, "owner"))
            self.book.initialize()
            self.book.recover()
            self.thread.start()
            return self
        except BaseException:
            self._locks.close()
            raise

    def __exit__(
        self, kind: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        self.closing.set()
        self.thread.join(15)
        if self.thread.is_alive():
            raise Fault("owner_still_active", 503)
        self._locks.close()

    def _loop(self) -> None:
        while not self.closing.is_set():
            try:
                with self.book.read() as db:
                    queued = db.execute(
                        "SELECT 1 FROM jobs WHERE state='QUEUED' LIMIT 1"
                    ).fetchone()
                claim = self.book.claim(hold=self.dispatch_hold()) if queued else None
                if claim is None:
                    self.closing.wait(0.2 if not queued else 1)
                    continue
                self._process(claim)
                self.fault = None
            except (Fault, Refused, OSError, sqlite3.Error, ValueError):
                # A failed commit or uncertain owner leaves its reservation in place.
                self.fault = "recovery_required"
                return

    def _process(self, claim: Claim) -> None:
        ctx = mp.get_context("spawn")
        parent, child = ctx.Pipe(duplex=True)
        process = ctx.Process(
            target=runner.run,
            args=(self.book.root, claim, child, self.interval),
            name="synapse-diagnostic",
            daemon=True,
        )
        outcome = "interrupted"
        try:
            with parent:
                try:
                    process.start()
                    self.active = process
                finally:
                    child.close()
                outcome = self._supervise(claim, parent, process)
        except (OSError, EOFError, ValueError, Refused, Fault, sqlite3.Error):
            outcome = "interrupted"
        finally:
            if process.pid is not None:
                process.join(5)
                if process.is_alive():
                    raise Fault("worker_still_active", 503)
                if process.exitcode:
                    outcome = "interrupted"
            self.active = None
            process.close()
        try:
            self.book.finish(claim, outcome=outcome)
        except (OSError, Refused, Fault) as exc:
            if outcome != "complete" or (isinstance(exc, Fault) and exc.code != "output_mismatch"):
                raise
            self.book.finish(claim, outcome="failed")

    def _supervise(self, claim: Claim, pipe: runner.Channel, process: BaseProcess) -> str:
        last = monotonic()
        ready = False
        while not self.closing.is_set():
            if not pipe.poll(0.2):
                if not process.is_alive() or monotonic() - last > 15:
                    return "interrupted"
                continue
            message = runner.receive(pipe)
            last = monotonic()
            if self.book.budget._free() < self.book.profile.reserve:
                return "storage"
            if not ready and message == ["ready", claim.attempt, claim.generation]:
                ready = True
                state = self.book.started(claim, hold=self.dispatch_hold())
            elif ready and len(message) == 3 and message[0] == "step":
                completed, value = message[1:]
                if type(completed) is not int or type(value) is not int:
                    return "failed"
                state = self.book.progress(claim, completed, value, hold=self.dispatch_hold())
            elif ready and message == ["complete"]:
                return "complete"
            else:
                return "failed"
            if state != "RUNNING":
                pipe.send_bytes(b"stop")
                return "boundary"
            pipe.send_bytes(b"go")
        return "interrupted"
