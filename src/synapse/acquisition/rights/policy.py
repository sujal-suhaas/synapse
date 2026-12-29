"""Review vocabulary and fail-closed decisions, independent of storage and transport."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal, get_args

from synapse.core.jobs.domain import Fault, identifier

type Category = Literal["professional", "personal", "simulated"]
type Provider = Literal["tournament", "hltv", "recording", "test_fixture", "simulator"]
type Purpose = Literal["intake", "analysis", "training", "disclosure"]
type Decision = Literal["allow", "deny", "withdraw"]
type Basis = Literal[
    "written_consent", "own_recording", "fixture_terms", "original", "insufficient", "rescinded"
]
type Status = Literal["allowed", "denied", "withdrawn", "expired", "unknown", "recheck"]
type Retention = Literal["until_review", "until_expiry"]
type Reviewer = Literal["local_owner", "project_agent"]

PURPOSES: tuple[Purpose, ...] = get_args(Purpose.__value__)
ORIGINS: dict[Provider, tuple[Category, tuple[Basis, ...]]] = {
    "tournament": ("professional", ("written_consent",)),
    "hltv": ("professional", ("written_consent",)),
    "recording": ("personal", ("own_recording", "written_consent")),
    "test_fixture": ("personal", ("fixture_terms",)),
    "simulator": ("simulated", ("original",)),
}


def scope_id(scope: str) -> str:
    if not re.fullmatch("[0-9a-f]{64}", scope):
        raise Fault("invalid_scope", 422)
    return scope


def canonical(value: str) -> str:
    try:
        when = datetime.fromisoformat(value)
        if when.tzinfo is None:
            raise ValueError
        return when.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    except (ValueError, OverflowError, TypeError):
        raise Fault("invalid_expiry", 422) from None


@dataclass(frozen=True)
class Review:
    purpose: Purpose
    decision: Decision
    basis: Basis
    evidence: str
    expires: str | None = None
    reviewer: Reviewer = "local_owner"

    def validate(self, provider: Provider, retention: Retention, now: str) -> str | None:
        identifier(self.evidence)
        if self.purpose not in PURPOSES or self.reviewer not in get_args(Reviewer.__value__):
            raise Fault("invalid_review", 422)
        if self.decision == "allow":
            if self.basis not in ORIGINS[provider][1]:
                raise Fault("evidence_required", 422)
            if provider == "test_fixture" and self.purpose != "intake":
                raise Fault("intake_only", 422)
            if retention == "until_expiry" and self.expires is None:
                raise Fault("expiry_required", 422)
            if self.expires is not None:
                expires = canonical(self.expires)
                if expires <= now:
                    raise Fault("invalid_expiry", 422)
                return expires
        elif (self.decision, self.basis) not in (
            ("deny", "insufficient"),
            ("withdraw", "rescinded"),
        ) or self.expires is not None:
            raise Fault("invalid_review", 422)
        return None
