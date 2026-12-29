"""P15 & Row-10 Automated Data Pipeline Validation Suite.

Checks duplicate keys, missing fields, valid ranges, row conservation (no silent drops),
Python == SQLite totals, star-schema referential integrity, Web/Oracle parity, and
Project No. 9 test cases (uncategorised expenses, refund entries, month-end boundaries).
Prints PASS/FAIL per test case and writes reports/test_results.csv.
"""

from __future__ import annotations

from contextlib import closing
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path
from typing import Callable, Dict, List, Tuple
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
CLEAN_DIR = ROOT_DIR / "data" / "clean"
REPORTS_DIR = ROOT_DIR / "reports"
DB_PATH = ROOT_DIR / "data" / "expense_tracker.db"
TEST_RESULTS_CSV = REPORTS_DIR / "test_results.csv"


def run_all_tests() -> Tuple[bool, List[Dict[str, str]]]:
    raw_tx = pd.read_csv(RAW_DIR / "raw_transactions.csv", dtype=str, keep_default_na=False)
    fact = pd.read_csv(CLEAN_DIR / "fact_transactions.csv")
    dim_date = pd.read_csv(CLEAN_DIR / "dim_date.csv")
    dim_cat = pd.read_csv(CLEAN_DIR / "dim_category.csv")
    dim_budget = pd.read_csv(CLEAN_DIR / "dim_budget.csv")
    dim_pm = pd.read_csv(CLEAN_DIR / "dim_payment_mode.csv")
    dq_log = pd.read_csv(CLEAN_DIR / "data_quality_log.csv")
    rejected = pd.read_csv(CLEAN_DIR / "rejected_rows.csv")
    kpis = json.loads((REPORTS_DIR / "kpis.json").read_text(encoding="utf-8"))

    results: List[Dict[str, str]] = []

    def check(test_id: str, name: str, category: str, fn: Callable[[], Tuple[bool, str, str, str]]) -> None:
        try:
            ok, expected, actual, details = fn()
            status = "PASS" if ok else "FAIL"
        except Exception as exc:
            status = "FAIL"
            expected = "No exception"
            actual = type(exc).__name__
            details = str(exc)
        results.append({
            "test_id": test_id,
            "test_name": name,
            "category": category,
            "status": status,
            "expected": expected,
            "actual": actual,
            "details": details,
        })
        print(f"[{status}] {test_id} | {name} -> {details}")

    # T01: No duplicate primary keys across fact and dimension tables
    def t_no_duplicates():
        dup_fact = int(fact["transaction_id"].duplicated().sum())
        dup_date = int(dim_date["date_key"].duplicated().sum())
        dup_cat = int(dim_cat["category_id"].duplicated().sum())
        dup_bud = int(dim_budget["budget_id"].duplicated().sum())
        dup_pm = int(dim_pm["payment_mode_id"].duplicated().sum())
        tot_dups = dup_fact + dup_date + dup_cat + dup_bud + dup_pm
        return tot_dups == 0, "0 duplicates", f"{tot_dups} duplicates", f"Unique PKs verified across fact({len(fact)}) & 4 dims"

    # T02: No missing required fields in clean fact table
    def t_no_missing_required():
        req_cols = [
            "transaction_id", "date_key", "date", "year_month", "month_name",
            "type", "category_id", "category", "payment_mode_id", "payment_mode",
            "description", "amount", "is_refund",
        ]
        nulls = int(fact[req_cols].isna().sum().sum())
        blanks = sum(int((fact[c].astype(str).str.strip() == "").sum()) for c in req_cols)
        tot = nulls + blanks
        return tot == 0, "0 nulls/blanks", f"{tot} missing", f"All {len(req_cols)} required columns populated across {len(fact)} rows"

    # T03: Valid value ranges, ISO dates, and domain enums
    def t_valid_ranges():
        bad_amt = int((fact["amount"] <= 0).sum())
        bad_type = int((~fact["type"].isin(["Income", "Expense"])).sum())
        bad_ref = int((~fact["is_refund"].isin([0, 1])).sum())
        bad_date = int((~fact["date"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$")).sum())
        bad_bud = int((dim_budget["budget_limit"] <= 0).sum())
        bad_cap = int((dim_cat["monthly_budget_cap"] < 0).sum())
        tot = bad_amt + bad_type + bad_ref + bad_date + bad_bud + bad_cap
        return tot == 0, "0 range violations", f"{tot} violations", "All amounts > 0, valid types, flags (0/1), and ISO dates"

    # T04: Row conservation & auditable data_quality_log.csv (No silent drops)
    def t_row_conservation():
        ok_cols = list(dq_log.columns) == ["issue", "rule_applied", "rows_affected"]
        sum_match = len(fact) + len(rejected) == len(raw_tx)
        ok = ok_cols and sum_match and len(dq_log) >= 10
        return ok, f"{len(raw_tx)} raw ({len(fact)}+{len(rejected)})", f"{len(fact)} clean + {len(rejected)} rejected", f"dq_log={len(dq_log)} rules, schema={list(dq_log.columns)}"

    # T05: Referential integrity — every fact row matches all 4 dimensions + SQLite FK check
    def t_referential_integrity():
        m_date = int((~fact["date_key"].isin(dim_date["date_key"])).sum())
        m_cat = int((~fact["category_id"].isin(dim_cat["category_id"])).sum())
        m_bud = int((~fact["year_month"].isin(dim_budget["year_month"])).sum())
        m_pm = int((~fact["payment_mode_id"].isin(dim_pm["payment_mode_id"])).sum())
        with closing(sqlite3.connect(DB_PATH)) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            fk_issues = len(conn.execute("PRAGMA foreign_key_check;").fetchall())
        tot = m_date + m_cat + m_bud + m_pm + fk_issues
        return tot == 0, "0 orphan FKs", f"{tot} orphan FKs", "100% of fact rows match dim_date, dim_category, dim_budget, dim_payment_mode"

    # T06: Python total equals SQLite total (Income, Expenses, Net Savings, Refunds)
    def t_python_equals_sql():
        py_inc = round(float(fact.loc[fact["type"] == "Income", "amount"].sum()), 2)
        py_exp = round(float(fact.loc[fact["type"] == "Expense", "amount"].sum()), 2)
        py_ref = round(float(fact.loc[fact["is_refund"] == 1, "amount"].sum()), 2)
        with closing(sqlite3.connect(DB_PATH)) as conn:
            row = conn.execute(
                """
                SELECT
                    ROUND(SUM(CASE WHEN type = 'Income' THEN amount ELSE 0 END), 2),
                    ROUND(SUM(CASE WHEN type = 'Expense' THEN amount ELSE 0 END), 2),
                    ROUND(SUM(CASE WHEN is_refund = 1 THEN amount ELSE 0 END), 2)
                FROM fact_transactions;
                """
            ).fetchone()
        sql_inc, sql_exp, sql_ref = float(row[0]), float(row[1]), float(row[2])
        q1_df = pd.read_csv(REPORTS_DIR / "sql_q1_monthly_budget_status.csv")
        q1_exp = round(float(q1_df["total_expenses"].sum()), 2)
        ok = (py_inc == sql_inc) and (py_exp == sql_exp == q1_exp) and (py_ref == sql_ref)
        return ok, f"Inc={py_inc}, Exp={py_exp}, Ref={py_ref}", f"SQL Inc={sql_inc}, Exp={sql_exp}, Ref={sql_ref}", "Exact decimal parity between Pandas, SQLite DB, and SQL Q1 CSV"

    # T07: Row 10 Edge Case 1 — Uncategorised / blank expenses properly imputed
    def t_uncategorised_imputed():
        raw_uncat = int(raw_tx["category"].str.strip().isin(["", "Uncategorised", "uncategorized"]).sum())
        clean_uncat = int(fact["category"].astype(str).str.lower().isin(["", "uncategorised", "uncategorized"]).sum())
        ok = raw_uncat >= 4 and clean_uncat == 0
        return ok, f"Raw uncat>={4}, Clean uncat=0", f"Raw={raw_uncat}, Clean={clean_uncat}", "All raw blank/Uncategorised labels mapped to canonical dim_category"

    # T08: Row 10 Edge Case 2 — Positive refund entries credited (is_refund=1) & negative reversal quarantined
    def t_refund_entries():
        ref_rows = fact[fact["is_refund"] == 1]
        ref_total = round(float(ref_rows["amount"].sum()), 2)
        ref_ok = (len(ref_rows) == 2) and (set(ref_rows["type"]) == {"Income"}) and (set(ref_rows["category"]) == {"Other Income"})
        neg_quarantined = "TX-9903" in set(rejected["transaction_id"].astype(str))
        ok = ref_ok and ref_total == 2650.0 and neg_quarantined
        return ok, "2 refunds (INR 2,650) + TX-9903 rejected", f"{len(ref_rows)} refunds (INR {ref_total}), neg_rej={neg_quarantined}", "Positive refunds tagged is_refund=1; negative reversal TX-9903 quarantined"

    # T09: Row 10 Edge Case 3 — Month-end boundary dates (30/31 valid vs impossible 2026-09-31)
    def t_month_end_boundaries():
        merged = fact.merge(dim_date[["date_key", "is_month_end"]], on="date_key", how="left")
        me_dates = sorted(merged.loc[merged["is_month_end"] == 1, "date"].unique().tolist())
        expected_me = ["2026-07-31", "2026-08-31", "2026-09-30", "2026-10-31", "2026-11-30", "2026-12-31"]
        bad_sep31 = "TX-9902" in set(rejected["transaction_id"].astype(str))
        bad_m13 = "TX-9904" in set(rejected["transaction_id"].astype(str))
        ok = (me_dates == expected_me) and bad_sep31 and bad_m13
        return ok, f"6 valid month-ends + Sep-31 rejected", f"{len(me_dates)} valid ({me_dates[0]}..{me_dates[-1]}), Sep-31 rej={bad_sep31}", "All 6 calendar month-ends mapped cleanly; impossible dates quarantined"

    # T10: Cross-layer Web JSON / Oracle SQL / kpis.json synchronization
    def t_cross_layer_sync():
        hl = kpis["headline_kpis"]
        js_txt = (ROOT_DIR / "js" / "sample-data.js").read_text(encoding="utf-8")
        js_ids = len(re.findall(r'id:\s*"TX-', js_txt))
        sql_txt = (ROOT_DIR / "database" / "sample_data.sql").read_text(encoding="utf-8")
        oracle_rows = len(re.findall(r"INSERT INTO EXPENSES\b", sql_txt))
        define_off = "SET DEFINE OFF;" in sql_txt
        ok = (
            hl["total_income"] == 387250.0
            and hl["total_expenses"] == 226400.0
            and js_ids == len(fact)
            and oracle_rows == len(fact)
            and define_off
        )
        return ok, f"JSON=96, JS=96, Oracle=96", f"JSON={kpis['row_counts']['cleaned_rows']}, JS={js_ids}, Oracle={oracle_rows}", "reports/kpis.json, js/sample-data.js, and database/sample_data.sql in sync"

    check("T01", "No Duplicate Primary Keys", "Integrity", t_no_duplicates)
    check("T02", "No Missing Required Fields", "Completeness", t_no_missing_required)
    check("T03", "Valid Value Ranges & ISO Dates", "Validity", t_valid_ranges)
    check("T04", "Row Conservation (Zero Silent Drops)", "Auditability", t_row_conservation)
    check("T05", "Star-Schema FK Referential Integrity", "Schema", t_referential_integrity)
    check("T06", "Python Totals == SQLite SQL Totals", "Parity", t_python_equals_sql)
    check("T07", "Row 10: Uncategorised Expense Imputation", "Edge Case", t_uncategorised_imputed)
    check("T08", "Row 10: Refund Handling & Negative Quarantine", "Edge Case", t_refund_entries)
    check("T09", "Row 10: Month-End Boundary Dates Verification", "Edge Case", t_month_end_boundaries)
    check("T10", "Web JS, Oracle SQL & KPI JSON Parity", "Sync", t_cross_layer_sync)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(TEST_RESULTS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["test_id", "test_name", "category", "status", "expected", "actual", "details"])
        writer.writeheader()
        writer.writerows(results)

    passed = sum(1 for r in results if r["status"] == "PASS")
    print(f"\nPipeline Verification Summary: {passed}/{len(results)} PASSED -> Saved {TEST_RESULTS_CSV}")
    return passed == len(results), results


if __name__ == "__main__":
    ok, _ = run_all_tests()
    sys.exit(0 if ok else 1)
