"""Same bytes can have different origins. A grant belongs to one origin only."""

from dataclasses import replace
from unittest.mock import patch

import pytest

from synapse.acquisition.rights import ledger
from synapse.acquisition.rights.ledger import append, describe, freeze, recheck, register
from synapse.acquisition.rights.policy import Review
from synapse.core.jobs.domain import Fault, digest, uid
from synapse.storage.catalog import Catalog
from synapse.storage.recovery import backup, restore_check

SCOPE = digest(b"one selected item")


def test_unknown_denied_expired_and_wrong_purpose(book: Catalog) -> None:
    with book.write() as db:
        source = register(db, "personal", "recording", SCOPE, 1, "until_review")
        assert {v["status"] for v in describe(db, source)["reviews"]} == {"unknown"}
        with pytest.raises(Fault, match="permission_unknown"):
            freeze(db, source, SCOPE, "intake")
        with pytest.raises(Fault, match="permission_unknown"):
            recheck(db, (), "training")
        append(db, source, 1, Review("intake", "deny", "insufficient", uid()))
        with pytest.raises(Fault, match="permission_denied"):
            freeze(db, source, SCOPE, "intake")
        allow = Review("intake", "allow", "own_recording", uid(), "2099-05-31T05:30+05:30")
        with pytest.raises(Fault, match="stale_revision"):
            append(db, source, 1, allow)
        append(db, source, 2, allow)
        intake = freeze(db, source, SCOPE, "intake")
        with pytest.raises(Fault, match="wrong_purpose"):
            recheck(db, [intake], "analysis")
        with pytest.raises(Fault, match="permission_unknown"):
            freeze(db, source, SCOPE, "training")
        with pytest.raises(Fault, match="scope_changed"):
            freeze(db, source, digest(b"other files"), "intake")
        with patch.object(ledger, "stamp", return_value="2099-05-31T00:00:00.000Z"):
            with pytest.raises(Fault, match="permission_expired"):
                recheck(db, [intake], "intake")
            assert describe(db, source)["reviews"][0]["status"] == "expired"


def test_mixed_manifest_withdrawal_and_no_silent_substitution(book: Catalog) -> None:
    with book.write() as db:
        a, b = [
            register(db, "professional", "tournament", SCOPE, 1, "until_review") for _ in range(2)
        ]
        permission = Review("intake", "allow", "written_consent", uid())
        for source in [a, b]:
            append(db, source, 1, permission)
        append(db, a, 2, replace(permission, purpose="training"))
        first = freeze(db, a, SCOPE, "training")
        with pytest.raises(Fault, match="permission_unknown"):
            freeze(db, b, SCOPE, "training")
        append(db, b, 2, replace(permission, evidence=uid(), purpose="training"))
        both = (first, freeze(db, b, SCOPE, "training"))
        recheck(db, both, "training")
        append(db, a, 3, Review("training", "withdraw", "rescinded", uid()))
        with pytest.raises(Fault, match="permission_withdrawn"):
            recheck(db, both, "training")
        recheck(db, [both[1]], "training")
        append(db, a, 4, replace(permission, evidence=uid(), purpose="training"))
        with pytest.raises(Fault, match="review_superseded"):
            recheck(db, both, "training")
        append(db, b, 3, Review("intake", "withdraw", "rescinded", uid()))
        with pytest.raises(Fault, match="permission_withdrawn"):
            recheck(db, [both[1]], "training")
        assert db.execute("SELECT count(*) FROM source_reviews").fetchone()[0] == 7


@pytest.mark.parametrize("expiry", [None, "2020-01-01T12:00Z", "2099-02-28", "invalid"])
def test_reject_invalid_grant(book: Catalog, expiry: str | None) -> None:
    with book.write() as db:
        with pytest.raises(Fault, match="invalid_origin"):
            register(db, "simulated", "hltv", SCOPE, 1, "until_review")
        source = register(db, "professional", "hltv", SCOPE, 1, "until_expiry")
        with pytest.raises(Fault, match="evidence_required"):
            append(db, source, 1, Review("intake", "allow", "own_recording", uid()))
        with pytest.raises(Fault, match="invalid_id"):
            append(db, source, 1, Review("intake", "allow", "written_consent", "private.txt"))
        with pytest.raises(Fault, match="expiry"):
            append(db, source, 1, Review("intake", "allow", "written_consent", uid(), expiry))
        assert describe(db, source)["revision"] == 1


def test_fixture_intake_only_and_backup_cannot_revive_a_review(book: Catalog) -> None:
    with book.write() as db:
        source = register(db, "personal", "test_fixture", SCOPE, 1, "until_review")
        review = Review("intake", "allow", "fixture_terms", uid(), reviewer="project_agent")
        append(db, source, 1, review)
        for use in ("analysis", "training", "disclosure"):
            with pytest.raises(Fault, match="intake_only"):
                append(db, source, 2, replace(review, purpose=use))
        manifest = (freeze(db, source, SCOPE, "intake"),)
    label = backup(book)
    with book.write() as db:
        append(db, source, 2, Review("intake", "withdraw", "rescinded", uid()))
    restored = restore_check(book, label)
    copy = Catalog(book.root / ".runtime/console/restores" / restored, book.profile)
    with copy.read() as db, pytest.raises(Fault, match="permission_recheck"):
        recheck(db, manifest, "intake")
    with book.read() as db, pytest.raises(Fault, match="permission_withdrawn"):
        recheck(db, manifest, "intake")
