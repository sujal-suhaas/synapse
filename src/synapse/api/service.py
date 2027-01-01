"""Loopback-only v1 operations, snapshots and durable feed."""

from __future__ import annotations

import asyncio
import sqlite3
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, FastAPI, Query, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

from synapse.acquisition.intake import Intake
from synapse.api import arena, simulation, teams, training
from synapse.api.behavior import BehaviorStudy, behavior
from synapse.api.forecast import Comparison, comparison
from synapse.api.independent import Independent, independent_report
from synapse.api.inference import InferenceSummary, inference_report
from synapse.api.layouts import LayoutScore, layout_report
from synapse.api.transfer import TransferReport, transfer_report
from synapse.api.vision import VisionStudy, latest_vision
from synapse.core.cli import distribution
from synapse.core.jobs.domain import Fault, Object, stamp
from synapse.core.jobs.supervisor import Supervisor
from synapse.core.resources import Refused
from synapse.datasets.review import Replay, Summary, replay, summary
from synapse.monitoring.live import Stream
from synapse.monitoring.project import Tracker
from synapse.monitoring.space import Inventory
from synapse.spatial.calibration import Calibration, calibration
from synapse.storage.catalog import Catalog
from synapse.storage.schema import VERSION

from . import intake
from . import models as m
from . import operations as views
from .boundary import PREFIX, Guard, key, parse, problem, revision
from .session import Sessions
from .static import mount_client

Limit = Annotated[int, Query(ge=1, le=200)]
Page = Annotated[str | None, Query(max_length=66)]


def build(
    book: Catalog, sessions: Sessions, *, interval: float = 0.5, workspace: Path | None = None
) -> FastAPI:
    root = workspace or book.root
    hardware = Stream(book, root)
    owner = Supervisor(book, interval=interval, dispatch_hold=hardware.dispatch_hold)
    inventory = Inventory(book, root)
    tracker = Tracker(root)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        with owner, hardware:
            try:
                yield
            finally:
                inventory.close()

    app = FastAPI(
        title="SYNAPSE local operations",
        version="1.0.0",
        openapi_url=None,
        docs_url=None,
        redoc_url=None,
        lifespan=lifespan,
        redirect_slashes=False,
    )
    app.add_middleware(Guard, sessions=sessions)
    api = APIRouter(prefix=PREFIX)

    @app.exception_handler(Fault)
    async def known(request: Request, exc: Fault) -> JSONResponse:
        return problem(exc)

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError) -> JSONResponse:
        return problem(Fault("invalid_parameter", 422))

    @app.exception_handler(HTTPException)
    async def missing(request: Request, exc: HTTPException) -> JSONResponse:
        return problem(Fault("unsupported_operation", exc.status_code))

    async def busy(request: Request, exc: Exception) -> JSONResponse:
        return problem(Fault("busy", 503))

    for exception in (Refused, OSError, sqlite3.Error):
        app.add_exception_handler(exception, busy)

    @api.post("/pair", response_model=m.SessionView)
    def pair(body: m.Pair, response: Response) -> Object:
        session = sessions.pair(body.code)
        response.set_cookie(
            sessions.name,
            session.cookie,
            max_age=sessions.lifetime,
            httponly=True,
            samesite="strict",
            path=PREFIX,
        )
        return session.view()

    @api.get("/session", response_model=m.SessionView)
    def session(request: Request) -> Object:
        view: Object = request.state.owner.view()
        return view

    @api.post("/sign-out")
    def logout(body: m.Strict, request: Request, response: Response) -> dict[str, bool]:
        sessions.revoke(request.state.owner)
        response.delete_cookie(sessions.name, path=PREFIX, httponly=True, samesite="strict")
        return {"signed_out": True}

    @api.get("/vision/study")
    def vision_study() -> VisionStudy | None:
        return latest_vision(root)

    @api.get("/system", response_model=m.System)
    def system() -> Object:
        return {
            "schema": 1,
            "version": distribution("synapse-offline") or "source",
            "status": "degraded" if owner.fault else "ready",
            "issue": owner.fault,
            "cpu_slots": 1,
            "database_version": VERSION,
            "observed_at": stamp(),
            "capabilities": {
                "synthetic_motion": owner.fault,
                "hardware": None,
                "storage": None,
                "project": None,
                "cleanup": "review_only",
                "import": owner.fault,
                "calibration": None,
                "training": owner.fault,
                "simulation": owner.fault,
            },
        }

    @api.get("/snapshot", response_model=m.Snapshot)
    def snapshot() -> Object:
        return {**book.snapshot(), "system": system()}

    @api.get("/hardware", response_model=views.Hardware)
    def readings(
        after: Annotated[int, Query(ge=0, le=2**53 - 1)] = 0,
        limit: Annotated[int, Query(ge=1, le=300)] = 300,
    ) -> Object:
        return hardware.snapshot(after, limit)

    @api.get("/storage", response_model=views.Storage)
    def storage() -> Object:
        return inventory.snapshot()

    @api.get("/maps/calibration")
    def grid() -> Calibration:
        return calibration()

    @api.get("/pilot")
    def pilot() -> Summary | None:
        return summary(book)

    def recorded[T](reader: Callable[[Path], T]) -> T:
        try:
            return reader(root)
        except Fault as exc:
            if exc.code == "output_mismatch" and owner.deferred and not owner.fault:
                raise Fault("verifying_demos", 503) from None
            raise

    @api.get("/inference")
    def inference() -> InferenceSummary | None:
        return recorded(inference_report)

    @api.get("/transfer/layouts")
    def layouts() -> list[LayoutScore] | None:
        return layout_report(root)

    @api.get("/transfer/independent")
    def recordings() -> Independent | None:
        return recorded(independent_report)

    @api.get("/transfer")
    def transfer() -> TransferReport | None:
        return recorded(transfer_report)

    @api.get("/pilot/behavior")
    def behavior_study() -> BehaviorStudy | None:
        return behavior(book)

    @api.get("/pilot/forecast")
    def forecast() -> Comparison | None:
        return comparison(book)

    @api.get("/pilot/replay")
    def pilot_replay() -> Replay | None:
        return replay(book)

    @api.get("/project", response_model=views.Project)
    def project() -> Object:
        return tracker.snapshot()

    @api.get("/jobs", response_model=m.Jobs)
    def jobs(limit: Limit = 50, after: Page = None, state: m.State | None = None) -> Object:
        return book.page(logs=False, limit=limit, after=after, state=state)

    @api.get("/jobs/{job_id}", response_model=m.Job)
    def job(job_id: m.Id, response: Response) -> Object:
        item = book.job(job_id)
        response.headers["ETag"] = f'"r{item["revision"]}"'
        return item

    @api.get("/logs", response_model=m.Logs)
    def logs(limit: Limit = 50, after: Page = None, job_id: m.Id | None = None) -> Object:
        return book.page(logs=True, limit=limit, after=after, job=job_id)

    @api.get("/settings", response_model=m.Settings)
    def preferences(response: Response) -> Object:
        with book.read() as db:
            result = book.preferences(db)
        response.headers["ETag"] = f'"r{result["revision"]}"'
        return result

    @api.patch("/settings", response_model=m.Receipt)
    def save(body: m.Change, request: Request) -> Object:
        changes = body.model_dump(exclude_unset=True)
        if not changes or None in changes.values():
            raise Fault("invalid_settings", 422)
        result = book.command(key(request), "settings", revision=revision(request), changes=changes)
        if "sample_seconds" in changes:
            hardware.wake.set()
        return result

    @api.post("/diagnostics", status_code=202, response_model=m.Receipt)
    def start(body: m.Start, request: Request) -> Object:
        if owner.fault:
            raise Fault("recovery_required", 503)
        return book.command(key(request), "create", preset=body.preset)

    @api.post("/jobs/{job_id}/commands", status_code=202, response_model=m.Receipt)
    def command(job_id: m.Id, body: m.Command, request: Request) -> Object:
        if owner.fault:
            raise Fault("recovery_required", 503)
        return book.command(key(request), body.action, job=job_id, revision=revision(request))

    @api.get("/events", response_model=m.Events)
    def events(after: m.Cursor, limit: Limit = 100) -> Object:
        return book.events(after, limit)

    @api.websocket("/events")
    async def stream(ws: WebSocket) -> None:
        await ws.accept()
        try:
            raw = await asyncio.wait_for(ws.receive_text(), 5)
            after = m.Subscribe.model_validate(parse(raw.encode())).after
            while True:
                sessions.lookup(ws.state.owner.cookie)
                page = await asyncio.to_thread(book.events, after, 100)
                if page["items"]:
                    sessions.lookup(ws.state.owner.cookie)
                    await asyncio.wait_for(ws.send_json({"type": "events", **page}), 2)
                    after = page["items"][-1]["cursor"]
                    if page["has_more"]:
                        continue
                try:
                    message = await asyncio.wait_for(ws.receive(), timeout=0.25)
                    if message["type"] == "websocket.disconnect":
                        return
                    await ws.close(1008)
                    return
                except TimeoutError:
                    pass
        except WebSocketDisconnect:
            return
        except Fault as exc:
            await ws.close(4401 if exc.status == 401 else 4410 if exc.status == 410 else 1008)
        except (ValueError, ValidationError, KeyError, TypeError):
            await ws.close(1008)
        except (TimeoutError, sqlite3.Error, Refused, OSError):
            await ws.close(1013)

    api.include_router(intake.router(Intake(owner)))
    api.include_router(training.router(book, root))
    api.include_router(simulation.router(root))
    api.include_router(arena.router(root))
    api.include_router(teams.router(root))
    app.include_router(api)
    mount_client(app, root)
    return app
