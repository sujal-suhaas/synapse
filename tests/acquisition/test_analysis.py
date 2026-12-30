import pytest

from synapse.acquisition import scheduler
from synapse.acquisition.rights.ledger import append
from synapse.acquisition.rights.policy import Review
from synapse.core.jobs.domain import Fault, uid
from synapse.parsing.access import authorize
from synapse.storage.catalog import Catalog
from tests.acquisition.test_queue import run, submit


def test_analysis_requires_exact_origin_and_current_reviews(book: Catalog) -> None:
    source, _ = submit(book)
    job = scheduler.claim(book)
    assert job
    run(book, job)
    scheduler.finish(book, job, None)
    with book.write() as db:
        demo = db.execute("SELECT id FROM demos").fetchone()[0]
        with pytest.raises(Fault, match="permission_unknown"):
            authorize(db, demo, source)
        append(db, source, 2, Review("analysis", "allow", "original", uid()))
        grant = authorize(db, demo, source)
        assert authorize(db, demo, source, grant) == grant
        with pytest.raises(Fault, match="unverified_origin"):
            authorize(db, demo, uid())
        db.execute("UPDATE demos SET availability='damaged'")
        with pytest.raises(Fault, match="unverified_origin"):
            authorize(db, demo, source, grant)
        db.execute("UPDATE demos SET availability='verified'")
        append(db, source, 3, Review("analysis", "allow", "original", uid()))
        with pytest.raises(Fault, match="review_superseded"):
            authorize(db, demo, source, grant)
        append(db, source, 4, Review("intake", "allow", "original", uid()))
        with pytest.raises(Fault, match="review_superseded"):
            authorize(db, demo, source)
        append(db, source, 5, Review("analysis", "withdraw", "rescinded", uid()))
        with pytest.raises(Fault, match="permission_withdrawn"):
            authorize(db, demo, source, grant)
