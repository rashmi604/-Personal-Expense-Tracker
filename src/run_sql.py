"""Create SQLite database from sql/schema.sql, load cleaned CSVs, and export query CSVs to reports/."""

from __future__ import annotations

import argparse
import re
import sqlite3
from pathlib import Path
from typing import Dict, List, Tuple
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT_DIR / "data" / "clean"
SQL_DIR = ROOT_DIR / "sql"
DB_PATH = ROOT_DIR / "data" / "expense_tracker.db"
REPORTS_DIR = ROOT_DIR / "reports"

QUERY_OUTPUT_NAMES: List[str] = [
    "sql_q1_monthly_budget_status.csv",
    "sql_q2_category_budget_compliance.csv",
    "sql_q3_mom_lag_trend.csv",
    "sql_q4_payment_mode_breakdown.csv",
    "sql_q5_income_sources.csv",
    "sql_q6_refund_and_month_end_audit.csv",
    "sql_q7_running_cashflow_balance.csv",
]


def _split_sql_statements(sql_text: str) -> List[str]:
    """Split SQL file into individual statements while stripping comment-only lines."""
    lines = [line for line in sql_text.splitlines() if not line.strip().startswith("--")]
    cleaned = "\n".join(lines)
    return [stmt.strip() for stmt in cleaned.split(";") if stmt.strip()]


def build_and_run_sql(
    clean_dir: Path = CLEAN_DIR,
    schema_path: Path = SQL_DIR / "schema.sql",
    queries_path: Path = SQL_DIR / "queries.sql",
    db_path: Path = DB_PATH,
    reports_dir: Path = REPORTS_DIR,
) -> Dict[str, int]:
    """Build SQLite star-schema DB, load cleaned CSVs, run all 7 queries, and save CSV outputs."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(schema_path.read_text(encoding="utf-8"))

        table_files: List[Tuple[str, str]] = [
            ("dim_date", "dim_date.csv"),
            ("dim_category", "dim_category.csv"),
            ("dim_budget", "dim_budget.csv"),
            ("dim_payment_mode", "dim_payment_mode.csv"),
            ("fact_transactions", "fact_transactions.csv"),
        ]
        loaded_counts: Dict[str, int] = {}
        for table_name, filename in table_files:
            df = pd.read_csv(clean_dir / filename)
            df.to_sql(table_name, conn, if_exists="append", index=False)
            loaded_counts[table_name] = int(len(df))

        queries = _split_sql_statements(queries_path.read_text(encoding="utf-8"))
        if len(queries) != len(QUERY_OUTPUT_NAMES):
            raise ValueError(f"Expected {len(QUERY_OUTPUT_NAMES)} SQL queries, found {len(queries)}")

        for query_sql, out_name in zip(queries, QUERY_OUTPUT_NAMES):
            res_df = pd.read_sql_query(query_sql, conn)
            res_df.to_csv(reports_dir / out_name, index=False)
            loaded_counts[out_name] = int(len(res_df))

        fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if fk_violations:
            raise RuntimeError(f"SQLite foreign key integrity violations detected: {fk_violations}")

        conn.commit()
        return loaded_counts
    finally:
        conn.close()


def parse_args() -> argparse.Namespace:
    """Parse CLI options for SQLite build and query CSV export."""
    parser = argparse.ArgumentParser(description="Build SQLite star schema DB and export query CSVs.")
    parser.add_argument("--clean-dir", type=Path, default=CLEAN_DIR, help="Directory containing cleaned star-schema CSVs")
    parser.add_argument("--db-path", type=Path, default=DB_PATH, help="Output SQLite database file path")
    parser.add_argument("--reports-dir", type=Path, default=REPORTS_DIR, help="Directory for SQL query CSV exports")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    summary = build_and_run_sql(
        clean_dir=args.clean_dir,
        schema_path=SQL_DIR / "schema.sql",
        queries_path=SQL_DIR / "queries.sql",
        db_path=args.db_path,
        reports_dir=args.reports_dir,
    )
    print("SQLite build & 7 query CSV exports completed:", summary)
