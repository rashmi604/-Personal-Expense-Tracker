"""Root facade orchestrating the complete FinPulse ETL + SQL + KPI pipeline."""

from __future__ import annotations

import argparse
import time

from src.generate_data import generate_all_raw_files
from src.clean_data import clean_all_data
from src.run_sql import build_and_run_sql, ROOT_DIR
from src.analyze_kpis import run_kpi_analysis


def parse_args() -> argparse.Namespace:
    """Parse CLI options for running the FinPulse analytics pipeline."""
    parser = argparse.ArgumentParser(description="Run full FinPulse ETL, SQLite star-schema, and KPI workflow.")
    parser.add_argument(
        "--skip-generate",
        action="store_true",
        help="Reuse existing data/raw/*.csv files instead of regenerating them.",
    )
    return parser.parse_args()


def main(skip_generate: bool = False) -> None:
    """Execute end-to-end data generation, cleaning, SQL loading, and KPI export."""
    started = time.perf_counter()

    if skip_generate:
        print("[1/4] Reusing existing data/raw/*.csv inputs (--skip-generate)...")
    else:
        print("[1/4] Generating raw synthetic dataset (seed=42)...")
        raw_stats = generate_all_raw_files()
        print(" ->", raw_stats)

    print("[2/4] Cleaning raw CSVs into star-schema data/clean/ (zero silent drops)...")
    clean_stats = clean_all_data()
    print(" ->", clean_stats)

    print("[3/4] Building SQLite star schema & exporting 7 SQL query CSVs...")
    sql_stats = build_and_run_sql(
        ROOT_DIR / "data" / "clean",
        ROOT_DIR / "sql" / "schema.sql",
        ROOT_DIR / "sql" / "queries.sql",
        ROOT_DIR / "data" / "expense_tracker.db",
        ROOT_DIR / "reports",
    )
    print(" ->", sql_stats)

    print("[4/4] Computing KPIs, charts, ER diagram & syncing BI/JS/Oracle assets...")
    summary = run_kpi_analysis()
    elapsed = time.perf_counter() - started
    print(f" -> KPI Headline ({elapsed:.2f}s):", summary["headline_kpis"])


if __name__ == "__main__":
    cli_args = parse_args()
    main(skip_generate=cli_args.skip_generate)
