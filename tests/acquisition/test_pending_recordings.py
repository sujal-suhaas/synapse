"""Exercise the recording metadata check against a temporary intake catalog."""

import pytest

from synapse.acquisition import scheduler
from synapse.acquisition.rights.ledger import append, register
from synapse.acquisition.rights.policy import Review
from synapse.core.jobs.domain import stamp, uid
from synapse.evaluation.qualification import unseen
from tests.acquisition.test_queue import run, submit


def test_pending_review_respects_source_and_spent_hashes(book):
    submit(book)
    job = scheduler.claim(book)
    assert job
    run(book, job)
    scheduler.finish(book, job, None)
    inputs = [dict(match=i, sha256=str(i), group=i) for i in range(5)]

    def pending():
        groups = [
            dict(group=i, members=[dict(match=i, digest=row["sha256"], group=i)])
            for i, row in enumerate(inputs)
        ]
        return unseen(book, groups, inputs)

    assert pending() == 0
    with book.write() as db:
        demo, digest = db.execute("SELECT id,sha256 FROM demos").fetchone()
        db.execute("UPDATE demos SET map_name='de_mirage'")
        scope = db.execute("SELECT scope FROM sources").fetchone()[0]
        source = register(db, "professional", "hltv", scope, 1, "until_review")
        intake = append(db, source, 1, Review("intake", "allow", "written_consent", uid()))
        db.execute("INSERT INTO demo_sources VALUES(?,?,?,?)", (demo, source, intake, stamp()))
    assert pending() == 0
    with book.write() as db:
        append(db, source, 2, Review("analysis", "allow", "written_consent", uid()))
    assert pending() == 1
    inputs[0]["sha256"] = digest
    assert pending() == 0
    inputs[0]["sha256"] = "0"
    with book.write() as db:
        append(db, source, 3, Review("analysis", "withdraw", "rescinded", uid()))
    assert pending() == 0
    inputs[1]["sha256"] = "0"
    with pytest.raises(ValueError, match="overlapping"):
        pending()
