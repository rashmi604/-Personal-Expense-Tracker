"""Root facade orchestrating the complete FinPulse ETL + SQL + KPI pipeline."""

from src.generate_data import generate_all_raw_files
from src.clean_data import clean_all_data
from src.run_sql import build_and_run_sql, ROOT_DIR
from src.analyze_kpis import run_kpi_analysis


def main() -> None:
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
    print(" -> KPI Headline:", summary["headline_kpis"])


if __name__ == "__main__":
    main()
