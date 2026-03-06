-- SQLite schema for regression runs

CREATE TABLE IF NOT EXISTS runs (
  run_id     INTEGER NOT NULL,
  block      TEXT    NOT NULL,
  coverage   REAL    NOT NULL,
  patterns   INTEGER NOT NULL,
  failures   INTEGER NOT NULL,
  timestamp  TEXT    NOT NULL,
  PRIMARY KEY (run_id, block)
);

-- Helpful indexes for common queries
CREATE INDEX IF NOT EXISTS idx_runs_block ON runs(block);
CREATE INDEX IF NOT EXISTS idx_runs_timestamp ON runs(timestamp);
