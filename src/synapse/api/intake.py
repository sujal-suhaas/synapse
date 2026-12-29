"""Authenticated opaque handles, review, preview, confirmation and status endpoints."""

from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Query, Request

from synapse.acquisition import registry
from synapse.acquisition.intake import Intake
from synapse.acquisition.rights.policy import Review
from synapse.core.jobs.domain import Object, digest

from . import evidence as m
from .boundary import key, revision
from .models import Id

Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=1000000)]


def owner(request: Request) -> str:
    return digest(request.state.owner.cookie.encode())


def router(intake: Intake) -> APIRouter:
    api = APIRouter()
    book = intake.book

    @api.get("/inbox", response_model=m.Inbox)
    def inbox(request: Request) -> Object:
        return intake.picker.choices(owner(request))

    @api.get("/sources", response_model=m.Page[m.Source])
    def sources(limit: Limit = 50, offset: Offset = 0) -> Object:
        return registry.page(book, "sources", limit, offset)

    @api.post("/sources", response_model=m.Accepted, status_code=201)
    def register(body: m.Register, request: Request) -> Object:
        return intake.register(
            owner(request),
            key(request),
            body.listing,
            body.handles,
            body.category,
            body.provider,
            body.retention,
        )

    @api.get("/sources/{source}", response_model=m.Source)
    def source_detail(source: Id) -> Object:
        with book.read() as db:
            return registry.detail(db, "sources", source)

    @api.post("/sources/{source}/reviews", response_model=m.Accepted)
    def review(source: Id, body: m.ReviewChange, request: Request) -> Object:
        return intake.review(key(request), source, revision(request), Review(**body.model_dump()))

    @api.post("/imports/preview", response_model=m.PreviewView)
    def preview(body: m.Check, request: Request) -> Object:
        return intake.preview(owner(request), key(request), body.source, revision(request))

    @api.post("/imports/preview/cancel")
    def cancel_preview(body: m.Check, request: Request) -> dict[str, bool]:
        intake.cancel_preview(owner(request), key(request), body.source)
        return {"acknowledged": True}

    @api.post("/imports", response_model=m.Accepted, status_code=202)
    def begin(body: m.Confirm, request: Request) -> Object:
        return intake.start(
            owner(request),
            key(request),
            body.source,
            revision(request),
            body.preview,
            body.ordinals,
        )

    @api.get("/imports", response_model=m.Page[m.Batch])
    def batches(limit: Limit = 10, offset: Offset = 0) -> Object:
        return registry.page(book, "imports", limit, offset)

    @api.get("/imports/{batch}", response_model=m.Batch)
    def batch_detail(batch: Id) -> Object:
        with book.read() as db:
            return registry.detail(db, "imports", batch)

    @api.post("/imports/items/{item}/commands", response_model=m.Accepted, status_code=202)
    def import_control(item: Id, body: m.ImportCommand, request: Request) -> Object:
        return intake.control(key(request), item, revision(request), body.action)

    @api.get("/demos", response_model=m.Page[m.Demo])
    def demos(
        limit: Limit = 50,
        offset: Offset = 0,
        order: Literal["recent", "oldest", "largest"] = "recent",
    ) -> Object:
        return registry.page(book, "demos", limit, offset, order)

    @api.get("/demos/{demo}", response_model=m.Demo)
    def demo_detail(demo: Id) -> Object:
        with book.read() as db:
            return registry.detail(db, "demos", demo)

    return api
