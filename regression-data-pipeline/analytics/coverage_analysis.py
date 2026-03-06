"""Simple analytics queries against the regression DB."""

from __future__ import annotations

import argparse

from database.db_utils import connect, fetch_all


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="regression.db")
    args = ap.parse_args()

    conn = connect(args.db)

    print("\nAverage coverage by block:\n")
    rows = fetch_all(
        conn,
        """
        SELECT block, ROUND(AVG(coverage), 3) AS avg_coverage,
               SUM(failures) AS total_failures,
               COUNT(*) AS runs
        FROM runs
        GROUP BY block
        ORDER BY avg_coverage DESC;
        """,
    )
    for r in rows:
        print(f"- {r['block']:<12} avg={r['avg_coverage']:<6} runs={r['runs']:<4} total_failures={r['total_failures']}")

    print("\nTop 10 worst runs by failures:\n")
    rows = fetch_all(
        conn,
        """
        SELECT run_id, block, coverage, failures, timestamp
        FROM runs
        ORDER BY failures DESC, coverage ASC
        LIMIT 10;
        """,
    )
    for r in rows:
        print(f"- run_id={r['run_id']} block={r['block']:<12} failures={r['failures']:<3} coverage={r['coverage']:<5} ts={r['timestamp']}")


if __name__ == "__main__":
    main()
