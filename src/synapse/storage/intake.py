"""Private selection fingerprints, jobs, immutable attempts and content associations."""

INTAKE_TABLES = (
    "source_inputs",
    "imports",
    "import_items",
    "import_attempts",
    "intake_slot",
    "demos",
    "demo_sources",
)
INTAKE_SCHEMA = (
    """CREATE TABLE source_inputs(
        source TEXT NOT NULL REFERENCES sources(id), identity TEXT NOT NULL,
        PRIMARY KEY(source,identity))""",
    """CREATE TABLE imports(
        id TEXT PRIMARY KEY NOT NULL, source TEXT NOT NULL REFERENCES sources(id),
        review TEXT NOT NULL REFERENCES source_reviews(id),
        scope TEXT NOT NULL, created TEXT NOT NULL, preview TEXT NOT NULL UNIQUE)""",
    """CREATE TABLE import_items(
        id TEXT PRIMARY KEY NOT NULL, batch TEXT NOT NULL REFERENCES imports(id),
        ordinal INTEGER NOT NULL, identity TEXT NOT NULL, member INTEGER NOT NULL,
        size INTEGER NOT NULL CHECK(size>=0), sha256 TEXT, header TEXT,
        state TEXT NOT NULL CHECK(state IN ('queued','copying','cancelling','cancelled',
            'interrupted','failed','quarantined','imported','duplicate')),
        progress INTEGER NOT NULL CHECK(progress BETWEEN 0 AND size), reason TEXT,
        revision INTEGER NOT NULL CHECK(revision>0), generation INTEGER NOT NULL,
        updated TEXT NOT NULL, demo TEXT REFERENCES demos(id), UNIQUE(batch,ordinal))""",
    "CREATE INDEX intake_queue ON import_items(state,updated,batch,ordinal)",
    """CREATE TABLE import_attempts(
        id TEXT PRIMARY KEY NOT NULL, item TEXT NOT NULL REFERENCES import_items(id),
        generation INTEGER NOT NULL, started TEXT NOT NULL, ended TEXT,
        status TEXT NOT NULL CHECK(status IN ('staging','verified','reused','quarantined')),
        reason TEXT, UNIQUE(item,generation))""",
    """CREATE TABLE intake_slot(
        cpu INTEGER PRIMARY KEY CHECK(cpu=1),
        attempt TEXT NOT NULL UNIQUE REFERENCES import_attempts(id),
        token TEXT NOT NULL UNIQUE REFERENCES holds(token))""",
    """CREATE TABLE demos(
        id TEXT PRIMARY KEY NOT NULL, sha256 TEXT UNIQUE NOT NULL,
        size INTEGER NOT NULL CHECK(size>0), object_id TEXT UNIQUE NOT NULL REFERENCES import_attempts(id),
        imported TEXT NOT NULL, map_name TEXT, build INTEGER, protocol INTEGER,
        profile TEXT NOT NULL, availability TEXT NOT NULL CHECK(availability IN ('verified','recheck','damaged')))""",
    """CREATE TABLE demo_sources(
        demo TEXT NOT NULL REFERENCES demos(id), source TEXT NOT NULL REFERENCES sources(id),
        review TEXT NOT NULL REFERENCES source_reviews(id), imported TEXT NOT NULL,
        PRIMARY KEY(demo,source,review))""",
    "CREATE INDEX source_demos ON demo_sources(source,review)",
    "CREATE INDEX demo_map ON demos(map_name,build)",
)
