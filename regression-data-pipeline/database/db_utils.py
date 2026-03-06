"""SQLite utilities for the regression pipeline.

Design goals:
- Simple, readable code
- Clear separation between parsing and persistence
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, Iterable, Optional, Sequence, Tuple


RunRecord = Dict[str, Any]


def connect(db_path: str | Path) -> sqlite3.Connection:
    """Create a SQLite connection with sensible defaults."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    # Make writes a bit safer in small scripts
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    return conn


def init_db(conn: sqlite3.Connection, schema_path: str | Path) -> None:
    """Initialize tables/indexes."""
    schema_sql = Path(schema_path).read_text(encoding="utf-8")
    conn.executescript(schema_sql)
    conn.commit()


def insert_run(conn: sqlite3.Connection, run: RunRecord) -> None:
    """Insert a single run record."""
    conn.execute(
        """
        INSERT OR REPLACE INTO runs (run_id, block, coverage, patterns, failures, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            int(run["run_id"]),
            str(run["block"]),
            float(run["coverage"]),
            int(run["patterns"]),
            int(run["failures"]),
            str(run["timestamp"]),
        ),
    )


def insert_runs_batch(conn: sqlite3.Connection, runs: Iterable[RunRecord], batch_size: int = 500) -> int:
    """Insert many records efficiently (batching).

    Returns number of inserted records.
    """
    count = 0
    buffer: list[Tuple[int, str, float, int, int, str]] = []

    for run in runs:
        buffer.append(
            (
                int(run["run_id"]),
                str(run["block"]),
                float(run["coverage"]),
                int(run["patterns"]),
                int(run["failures"]),
                str(run["timestamp"]),
            )
        )
        count += 1

        if len(buffer) >= batch_size:
            conn.executemany(
                """
                INSERT OR REPLACE INTO runs (run_id, block, coverage, patterns, failures, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                buffer,
            )
            conn.commit()
            buffer.clear()

    if buffer:
        conn.executemany(
            """
            INSERT OR REPLACE INTO runs (run_id, block, coverage, patterns, failures, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            buffer,
        )
        conn.commit()

    return count


def fetch_all(conn: sqlite3.Connection, sql: str, params: Sequence[Any] = ()) -> list[sqlite3.Row]:
    cur = conn.execute(sql, params)
    return list(cur.fetchall())
