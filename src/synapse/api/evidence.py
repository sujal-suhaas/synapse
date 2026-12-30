"""Exact local intake shapes. No input, output, URL or filesystem path parameter."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from synapse.acquisition.limits import LIMITS
from synapse.acquisition.rights.policy import (
    Basis,
    Category,
    Decision,
    Provider,
    Purpose,
    Retention,
    Reviewer,
    Status,
)

from .models import Id, Revision, Strict


class Choice(Strict):
    handle: Id
    label: str
    folder: bool
    count: int
    bytes: int
    modified_ms: int | None


class Inbox(Strict):
    listing: Id
    ttl_seconds: int
    file_limit: int
    choices: list[Choice]
    warnings: dict[str, int]


class Register(Strict):
    listing: Id
    handles: Annotated[list[Id], Field(min_length=1, max_length=LIMITS.files)]
    category: Category
    provider: Provider
    retention: Retention


class ReviewChange(Strict):
    reviewer: Reviewer = "local_owner"
    decision: Decision
    purpose: Purpose
    basis: Basis
    evidence: Id
    expires: Annotated[str, Field(max_length=40)] | None = None


class Permission(Strict):
    purpose: Purpose
    status: Status
    id: Id | None
    basis: Basis | None
    evidence: Id | None
    reviewer: Reviewer | None
    reviewed: str | None
    expires: str | None


class Source(Strict):
    id: Id
    category: Category
    provider: Provider
    retention: Retention
    created: str
    revision: Revision
    file_count: int
    reviews: list[Permission]


class Accepted(Strict):
    id: Id
    revision: Revision


class Check(Strict):
    source: Id


class Confirm(Check):
    preview: Id
    ordinals: Annotated[list[int], Field(min_length=1, max_length=LIMITS.members)] | None = None


class CandidateView(Strict):
    ordinal: int
    member: int | None
    bytes: int
    map_name: str | None
    build: int | None
    reason: str | None
    existing: Id | None
    same_as: int | None


class PreviewView(Strict):
    id: Id
    source: Id
    items: list[CandidateView]
    eligible: int
    bytes: int
    peak: int
    remaining: int
    reserve: int
    issue: str | None
    ttl_seconds: int


type ItemAction = Literal["cancel", "retry"]


class ImportCommand(Strict):
    action: ItemAction


class ImportItem(Strict):
    id: Id
    ordinal: int
    state: Literal[
        "queued",
        "copying",
        "cancelling",
        "cancelled",
        "interrupted",
        "failed",
        "quarantined",
        "imported",
        "duplicate",
    ]
    bytes: int
    progress: int
    updated: str
    revision: Revision
    generation: int
    map_name: str | None
    reason: str | None
    demo: Id | None
    actions: list[ItemAction]


class Batch(Strict):
    id: Id
    source: Id
    review: Id
    created: str
    allowed: bool
    items: list[ImportItem]


class Origin(Strict):
    source: Id
    review: Id
    category: Category
    provider: Provider
    imported: str
    allowed: bool


class Demo(Strict):
    id: Id
    status: Literal["verified", "recheck", "damaged", "restricted"]
    bytes: int
    imported: str
    sha256: str | None
    map_name: str | None
    protocol: int | None
    build: int | None
    profile: str
    origins: list[Origin]
    gaps: dict[str, str]
    parse_status: Literal["not_parsed"]
    training_eligible: Literal[False]
    quality: Literal["header_only"]
    match_review: Literal["required"]


class Page[T](Strict):
    items: list[T]
    total: int
    offset: int
