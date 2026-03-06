"""Generate simple plots from the regression DB."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from database.db_utils import connect, fetch_all


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="regression.db")
    ap.add_argument("--out", default="dashboard/coverage_trend.png")
    ap.add_argument("--block", default=None, help="Optional: filter to a specific block")
    args = ap.parse_args()

    conn = connect(args.db)

    if args.block:
        rows = fetch_all(
            conn,
            """
            SELECT run_id, coverage
            FROM runs
            WHERE block = ?
            ORDER BY run_id;
            """,
            (args.block,),
        )
        title = f"Coverage Trend — {args.block}"
    else:
        rows = fetch_all(
            conn,
            """
            SELECT run_id, AVG(coverage) AS coverage
            FROM runs
            GROUP BY run_id
            ORDER BY run_id;
            """,
        )
        title = "Coverage Trend — Average Across Blocks"

    if not rows:
        raise SystemExit("No data found. Did you load the DB?")

    x = [r["run_id"] for r in rows]
    y = [r["coverage"] for r in rows]

    plt.figure()
    plt.plot(x, y)
    plt.xlabel("run_id")
    plt.ylabel("coverage")
    plt.title(title)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=160, bbox_inches="tight")

    print(f"Wrote plot: {out_path}")


if __name__ == "__main__":
    main()
