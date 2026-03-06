"""Generate synthetic regression logs.

This is purely for a portfolio demo, but it mimics typical regression output:
- Many runs
- Multiple blocks
- Coverage fluctuates
- Failures occasionally spike
"""

from __future__ import annotations

import argparse
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


BLOCKS = [
    "soc_ring_pll",
    "cpu_core",
    "ddr_ctrl",
    "pcie_phy",
    "gpu_cluster",
    "serdes_lane",
]


def iso_z(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/regression_logs.txt")
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    random.seed(args.seed)

    start = datetime(2026, 3, 1, 8, 0, 0, tzinfo=timezone.utc)

    lines: list[str] = []
    run_id = 1000

    for i in range(args.runs):
        run_id += 1
        block = random.choice(BLOCKS)

        # Base coverage depends a bit on block
        base = {
            "soc_ring_pll": 98.0,
            "cpu_core": 99.0,
            "ddr_ctrl": 97.5,
            "pcie_phy": 96.8,
            "gpu_cluster": 97.2,
            "serdes_lane": 95.9,
        }[block]

        # Fluctuate coverage; sometimes dip
        noise = random.uniform(-0.8, 0.6)
        dip = -random.uniform(0.8, 2.5) if random.random() < 0.06 else 0.0
        coverage = max(85.0, min(99.9, base + noise + dip))

        patterns = random.randint(8000, 25000)

        # Failures correlated with dips
        if dip < -1.2 and random.random() < 0.7:
            failures = random.randint(1, 15)
        else:
            failures = 0 if random.random() < 0.86 else random.randint(1, 3)

        ts = start + timedelta(minutes=30 * i)

        line = (
            f"RUN_ID={run_id} "
            f"BLOCK={block} "
            f"COVERAGE={coverage:.2f} "
            f"PATTERNS={patterns} "
            f"FAILURES={failures} "
            f"TIMESTAMP={iso_z(ts)}"
        )
        lines.append(line)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Wrote {len(lines)} lines to {out_path}")


if __name__ == "__main__":
    main()
