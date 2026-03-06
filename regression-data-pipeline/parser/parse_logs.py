"""Parse regression logs and load them into SQLite."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, Iterator

from database.db_utils import connect, init_db, insert_runs_batch


def parse_line(line: str) -> Dict[str, object]:
    """Parse one log line into a structured record (dict)."""
    # Example:
    # RUN_ID=1001 BLOCK=soc_ring_pll COVERAGE=98.32 PATTERNS=12034 FAILURES=0 TIMESTAMP=2026-03-05T14:22:10Z
    parts = line.strip().split()
    kv = {}
    for p in parts:
        k, v = p.split("=", 1)
        kv[k] = v

    return {
        "run_id": int(kv["RUN_ID"]),
        "block": str(kv["BLOCK"]),
        "coverage": float(kv["COVERAGE"]),
        "patterns": int(kv["PATTERNS"]),
        "failures": int(kv["FAILURES"]),
        "timestamp": str(kv["TIMESTAMP"]),
    }


def iter_runs(log_path: Path) -> Iterator[Dict[str, object]]:
    with log_path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            yield parse_line(line)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default="data/regression_logs.txt")
    ap.add_argument("--db", default="regression.db")
    ap.add_argument("--schema", default="database/schema.sql")
    ap.add_argument("--batch-size", type=int, default=500)
    args = ap.parse_args()

    log_path = Path(args.log)
    if not log_path.exists():
        raise SystemExit(
            f"Log file not found: {log_path}. Generate one with: python -m parser.generate_logs"
        )

    conn = connect(args.db)
    init_db(conn, args.schema)

    n = insert_runs_batch(conn, iter_runs(log_path), batch_size=args.batch_size)
    print(f"Loaded {n} runs into {args.db}")


if __name__ == "__main__":
    main()
