-- The atlas database: one row per document, at the same paths as the claude.ai map's artifact database, under
-- atlas/ (atlas/notes/<id>, atlas/runs/<id>, ...). src/store.js reads and writes it; ../../atlas-rules.js decides.
CREATE TABLE IF NOT EXISTS docs (
  path       TEXT PRIMARY KEY,
  parent     TEXT NOT NULL,
  owner      TEXT,
  data       TEXT NOT NULL,
  updated_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS docs_parent ON docs (parent);
CREATE INDEX IF NOT EXISTS docs_owner ON docs (owner);
