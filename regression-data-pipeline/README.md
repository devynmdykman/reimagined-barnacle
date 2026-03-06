# Regression Data Pipeline (DFT-style)

This repo emulates a lightweight regression data pipeline like you’d see in a Design-for-Test / verification environment:

**Regression logs → Python parser → SQLite → SQL analytics → plots**

It’s intentionally small, but structured like a real project.

## What it does
- Generates (or accepts) regression log lines
- Parses each log line into a structured “run record”
- Inserts records into a SQLite database
- Runs a few analytics queries
- Produces a coverage trend plot

## Project layout
```
regression-data-pipeline/
├── data/
│   └── regression_logs.txt
├── parser/
│   ├── generate_logs.py
│   └── parse_logs.py
├── database/
│   ├── db_utils.py
│   └── schema.sql
├── analytics/
│   └── coverage_analysis.py
├── dashboard/
│   └── visualize.py
└── requirements.txt
```

## Quickstart

### 1) Create a virtual environment + install deps
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Generate sample logs (optional)
```bash
python -m parser.generate_logs --out data/regression_logs.txt --runs 200
```

### 3) Parse logs into SQLite
```bash
python -m parser.parse_logs --log data/regression_logs.txt --db regression.db
```

### 4) Run analytics
```bash
python -m analytics.coverage_analysis --db regression.db
```

### 5) Create a plot
```bash
python -m dashboard.visualize --db regression.db --out dashboard/coverage_trend.png
```

## Log format
Each line is a single regression run:

```
RUN_ID=1001 BLOCK=soc_ring_pll COVERAGE=98.32 PATTERNS=12034 FAILURES=0 TIMESTAMP=2026-03-05T14:22:10Z
```

## Notes
- Uses SQLite for simplicity (mirrors the “small-scale local DB” version of a warehouse).
- If you want to scale this project later, natural next steps are: batching inserts, adding indexes, storing Parquet, or swapping SQLite for Postgres / DuckDB.
