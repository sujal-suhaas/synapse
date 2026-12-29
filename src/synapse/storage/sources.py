"""Additive catalog migration for a private, purpose-specific review history."""

SOURCE_TABLES = ("sources", "source_reviews")
SOURCE_SCHEMA = (
    """CREATE TABLE sources(
        id TEXT PRIMARY KEY NOT NULL, category TEXT NOT NULL, provider TEXT NOT NULL,
        scope TEXT NOT NULL CHECK(length(scope)=64), file_count INTEGER NOT NULL CHECK(file_count>0),
        retention TEXT NOT NULL, created TEXT NOT NULL, revision INTEGER NOT NULL CHECK(revision>0))""",
    """CREATE TABLE source_reviews(
        id TEXT PRIMARY KEY NOT NULL, source TEXT NOT NULL REFERENCES sources(id),
        purpose TEXT NOT NULL CHECK(purpose IN ('intake','analysis','training','disclosure')),
        revision INTEGER NOT NULL CHECK(revision>1),
        decision TEXT NOT NULL CHECK(decision IN ('allow','deny','withdraw')),
        basis TEXT NOT NULL, evidence TEXT NOT NULL, reviewer TEXT NOT NULL,
        epoch TEXT NOT NULL, reviewed TEXT NOT NULL, expires TEXT, UNIQUE(source,revision))""",
    "CREATE INDEX latest_review ON source_reviews(source,purpose,revision DESC)",
)
