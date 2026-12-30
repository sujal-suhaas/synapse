"""Check one specific verified origin inside the caller's catalog transaction."""

import sqlite3

from synapse.acquisition.rights.ledger import Grant, freeze
from synapse.core.jobs.domain import Fault


def authorize(db: sqlite3.Connection, demo: str, source: str, prior: Grant | None = None) -> Grant:
    row = db.execute(
        """SELECT s.scope, o.review FROM demos d
           JOIN demo_sources o ON o.demo=d.id JOIN sources s ON s.id=o.source
           WHERE d.id=? AND o.source=? AND d.availability='verified'""",
        (demo, source),
    ).fetchone()
    if not row:
        raise Fault("unverified_origin", 403)
    grant = freeze(db, source, row["scope"], "analysis")
    if grant.intake != row["review"] or (prior is not None and grant != prior):
        raise Fault("review_superseded", 403)
    return grant
