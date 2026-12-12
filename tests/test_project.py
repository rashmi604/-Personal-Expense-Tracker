"""Automated unit, integration, cross-layer parity, SQL-equivalence, and Power BI tests."""

from __future__ import annotations

import csv
import json
import re
import sqlite3
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from data_cleaning import CATEGORY_MONTHLY_BUDGETS, clean_transactions
from expense_analysis import (
    analyze_expense_outliers,
    build_category_summary,
    build_income_summary,
    build_monthly_summary,
    compute_financial_health_score,
    forecast_next_month_expense,
    run_analysis,
)


class TestDataCleaning(unittest.TestCase):
    def test_missing_required_column_raises(self) -> None:
        df = pd.DataFrame({"date": ["2026-07-01"], "type": ["Expense"]})
        with self.assertRaises(ValueError):
            clean_transactions(df)

    def test_empty_dataframe_returns_empty_schema(self) -> None:
        df = pd.DataFrame(columns=["transaction_id", "date", "type", "category", "description", "amount"])
        cleaned, stats = clean_transactions(df)
        self.assertTrue(cleaned.empty)
        self.assertEqual(stats["raw_rows"], 0)
        self.assertEqual(stats["cleaned_rows"], 0)

    def test_mixed_dates_currency_prefixes_type_coercion_and_dedup(self) -> None:
        raw = pd.DataFrame(
            [
                {
                    "transaction_id": "TX-1",
                    "date": "18/08/2026",
                    "type": "expense",
                    "category": "  food & dining ",
                    "description": "Lunch Meal",
                    "amount": "INR 1,250.50",
                },
                {
                    "transaction_id": "TX-1",
                    "date": "2026-08-18",
                    "type": "Expense",
                    "category": "Food & Dining",
                    "description": "Lunch Meal",
                    "amount": "₹1250.50",
                },
                {
                    "transaction_id": "",
                    "date": "09-11-2026",
                    "type": "Credit",
                    "category": "",
                    "description": "Quarterly Dividend Payout",
                    "amount": "Rs. 3,500",
                },
                {
                    "transaction_id": "TX-BAD-DATE",
                    "date": "2026-13-40",
                    "type": "Expense",
                    "category": "Shopping",
                    "description": "Corrupted Date",
                    "amount": "500",
                },
                {
                    "transaction_id": "TX-NEG",
                    "date": "2026-08-03",
                    "type": "Expense",
                    "category": "Shopping",
                    "description": "Negative Row",
                    "amount": "-50",
                },
            ]
        )
        cleaned, stats = clean_transactions(raw)
        self.assertEqual(stats["dropped_invalid_date"], 1)
        self.assertEqual(stats["dropped_invalid_amount"], 1)
        self.assertEqual(stats["dropped_missing_or_invalid"], 2)
        self.assertEqual(stats["coerced_types"], 1)
        self.assertEqual(stats["duplicates_removed_by_id"], 1)
        self.assertEqual(stats["imputed_categories"], 1)
        self.assertEqual(stats["generated_ids"], 1)
        self.assertEqual(len(cleaned), 2)
        auto_row = cleaned.loc[cleaned["transaction_id"] == "TX-AUTO-0001"].iloc[0]
        self.assertEqual(auto_row["date"], "2026-11-09")
        self.assertEqual(auto_row["type"], "Income")
        self.assertEqual(auto_row["category"], "Investment")
        self.assertEqual(auto_row["amount"], 3500.0)

    def test_composite_dedup_before_auto_id_assignment(self) -> None:
        raw = pd.DataFrame(
            [
                {
                    "transaction_id": "TX-10",
                    "date": "2026-07-05",
                    "type": "Expense",
                    "category": "Shopping",
                    "description": "Running Shoes",
                    "amount": "1800",
                },
                {
                    "transaction_id": "",
                    "date": "2026-07-05",
                    "type": "Expense",
                    "category": "Shopping",
                    "description": "Running Shoes",
                    "amount": "1800.00",
                },
                {
                    "transaction_id": "",
                    "date": "2026-07-06",
                    "type": "Expense",
                    "category": "",
                    "description": "Apollo Pharmacy",
                    "amount": "650",
                },
            ]
        )
        cleaned, stats = clean_transactions(raw)
        self.assertEqual(stats["duplicates_removed_by_signature"], 1)
        self.assertEqual(stats["generated_ids"], 1)
        self.assertEqual(len(cleaned), 2)
        self.assertIn("TX-AUTO-0001", cleaned["transaction_id"].tolist())


class TestExpenseAnalysis(unittest.TestCase):
    def test_zero_income_savings_rate_and_single_row(self) -> None:
        df = pd.DataFrame(
            [
                {
                    "transaction_id": "TX-9001",
                    "date": "2026-07-05",
                    "year_month": "2026-07",
                    "month_name": "Jul 2026",
                    "type": "Expense",
                    "category": "Shopping",
                    "description": "Books",
                    "amount": 1000.0,
                }
            ]
        )
        monthly = build_monthly_summary(df, monthly_budget=5000.0)
        self.assertEqual(monthly.loc[0, "total_income"], 0.0)
        self.assertEqual(monthly.loc[0, "savings_rate_pct"], 0.0)
        self.assertEqual(monthly.loc[0, "budget_status"], "Within Budget")

        cat = build_category_summary(df)
        self.assertEqual(cat.loc[0, "share_pct"], 100.0)
        self.assertTrue(build_income_summary(df).empty)

    def test_three_tier_budget_status_thresholds(self) -> None:
        df = pd.DataFrame(
            [
                {"transaction_id": "T1", "date": "2026-07-01", "year_month": "2026-07", "month_name": "Jul 2026", "type": "Expense", "category": "Shopping", "description": "A", "amount": 7000.0},
                {"transaction_id": "T2", "date": "2026-08-01", "year_month": "2026-08", "month_name": "Aug 2026", "type": "Expense", "category": "Shopping", "description": "B", "amount": 8500.0},
                {"transaction_id": "T3", "date": "2026-09-01", "year_month": "2026-09", "month_name": "Sep 2026", "type": "Expense", "category": "Shopping", "description": "C", "amount": 11000.0},
            ]
        )
        monthly = build_monthly_summary(df, monthly_budget=10000.0)
        self.assertEqual(monthly["budget_status"].tolist(), ["Within Budget", "Near Limit", "Exceeded"])

    def test_outlier_audit_empty_and_no_outliers(self) -> None:
        empty_df = pd.DataFrame(columns=["transaction_id", "date", "year_month", "month_name", "type", "category", "description", "amount"])
        self.assertEqual(analyze_expense_outliers(empty_df)["outlier_count"], 0)

        uniform_df = pd.DataFrame(
            [
                {"transaction_id": f"T{i}", "date": "2026-07-01", "year_month": "2026-07", "month_name": "Jul 2026", "type": "Expense", "category": "Shopping", "description": "Item", "amount": 1000.0}
                for i in range(4)
            ]
        )
        self.assertEqual(analyze_expense_outliers(uniform_df)["outlier_count"], 0)

    def test_health_score_and_forecast_edge_cases(self) -> None:
        empty_m = pd.DataFrame()
        empty_c = pd.DataFrame()
        self.assertEqual(compute_financial_health_score(empty_m, empty_c, 0.0, 0.0)["score"], 0.0)
        self.assertEqual(forecast_next_month_expense(empty_m)["projected_expense"], 0.0)

    def test_canonical_90_row_pipeline_and_dynamic_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            report_file = tmp_path / "report.md"
            results = run_analysis(
                ROOT_DIR / "data" / "raw_transactions.csv",
                tmp_path,
                monthly_budget=40000.0,
                report_path=report_file,
            )
            stats = results["cleaning_stats"]
            self.assertEqual(stats["raw_rows"], 100)
            self.assertEqual(stats["dropped_missing_or_invalid"], 4)
            self.assertEqual(stats["coerced_types"], 1)
            self.assertEqual(stats["duplicates_removed"], 6)
            self.assertEqual(stats["imputed_categories"], 3)
            self.assertEqual(stats["generated_ids"], 2)
            self.assertEqual(stats["cleaned_rows"], 90)

            self.assertEqual(results["total_income"], 384600.0)
            self.assertEqual(results["total_expenses"], 223800.0)
            self.assertEqual(results["total_savings"], 160800.0)
            self.assertEqual(results["savings_rate_pct"], 41.81)
            self.assertEqual(results["months_over_budget"], ["2026-10", "2026-12"])
            self.assertEqual(results["months_near_limit"], ["2026-08", "2026-11"])
            self.assertEqual(results["financial_health"]["score"], 90.98)
            self.assertEqual(results["expense_forecast"]["projected_expense"], 42055.0)

            self.assertTrue(report_file.exists())
            report_text = report_file.read_text(encoding="utf-8")
            self.assertIn("Housing & Rent (6), Shopping (2)", report_text)
            self.assertTrue((tmp_path / "analysis_summary.json").exists())
            self.assertTrue((tmp_path / "income_summary.csv").exists())
            self.assertTrue((tmp_path / "category_budgets.csv").exists())

            audit = analyze_expense_outliers(pd.read_csv(tmp_path / "cleaned_transactions.csv"))
            self.assertEqual(audit["outlier_count"], 8)
            self.assertEqual(audit["categories"], {"Housing & Rent": 6, "Shopping": 2})


class TestCrossLayerAndArtifacts(unittest.TestCase):
    def test_90_row_cross_layer_parity_js_csv_sql(self) -> None:
        with open(ROOT_DIR / "powerbi" / "cleaned_transactions.csv", encoding="utf-8") as f:
            csv_rows = list(csv.DictReader(f))
        csv_set = {
            (r["transaction_id"], r["date"], r["type"], r["category"], r["description"], float(r["amount"]))
            for r in csv_rows
        }
        self.assertEqual(len(csv_set), 90)

        js_text = (ROOT_DIR / "js" / "sample-data.js").read_text(encoding="utf-8")
        js_matches = re.findall(
            r'\{\s*id:\s*"([^"]+)",\s*date:\s*"([^"]+)",\s*type:\s*"([^"]+)",\s*category:\s*"([^"]+)",\s*description:\s*"([^"]+)",\s*amount:\s*([0-9.]+)\s*\}',
            js_text,
        )
        js_set = {(m[0], m[1], m[2], m[3], m[4], float(m[5])) for m in js_matches}
        self.assertEqual(len(js_set), 90)
        self.assertEqual(csv_set, js_set)

        sample_sql = (ROOT_DIR / "database" / "sample_data.sql").read_text(encoding="utf-8")
        exp_rows = re.findall(
            r"INSERT INTO EXPENSES.*?VALUES\s*\(\s*'([^']+)'\s*,\s*TO_DATE\('([^']+)',\s*'YYYY-MM-DD'\)\s*,\s*'([^']+)'\s*,\s*'([^']+)'\s*,\s*'([^']+)'\s*,\s*'([^']+)'\s*,\s*([0-9.]+)\s*\)",
            sample_sql,
            re.S,
        )
        self.assertEqual(len(exp_rows), 90)
        sql_set = {(e[0], e[1], e[3], e[4], e[5], float(e[6])) for e in exp_rows}
        self.assertEqual(csv_set, sql_set)

    def test_category_budgets_and_monthly_budgets_parity(self) -> None:
        with open(ROOT_DIR / "powerbi" / "category_budgets.csv", encoding="utf-8") as f:
            cb_rows = list(csv.DictReader(f))
        csv_caps = {r["category"]: float(r["monthly_limit"]) for r in cb_rows}
        self.assertEqual(csv_caps, CATEGORY_MONTHLY_BUDGETS)

        sample_sql = (ROOT_DIR / "database" / "sample_data.sql").read_text(encoding="utf-8")
        sql_caps = re.findall(
            r"INSERT INTO CATEGORY_BUDGET.*?VALUES\s*\(\s*\d+\s*,\s*'([^']+)'\s*,\s*([0-9.]+)\s*\)",
            sample_sql,
            re.S,
        )
        self.assertEqual({c[0]: float(c[1]) for c in sql_caps}, CATEGORY_MONTHLY_BUDGETS)

    def test_sqlite_equivalence_for_all_analytical_queries(self) -> None:
        sample_sql = (ROOT_DIR / "database" / "sample_data.sql").read_text(encoding="utf-8")
        budget_rows = re.findall(
            r"INSERT INTO BUDGET.*?VALUES\s*\(\s*(\d+)\s*,\s*'([^']+)'\s*,\s*([0-9.]+)\s*\)",
            sample_sql,
            re.S,
        )
        cat_budget_rows = re.findall(
            r"INSERT INTO CATEGORY_BUDGET.*?VALUES\s*\(\s*(\d+)\s*,\s*'([^']+)'\s*,\s*([0-9.]+)\s*\)",
            sample_sql,
            re.S,
        )
        exp_rows = re.findall(
            r"INSERT INTO EXPENSES.*?VALUES\s*\(\s*'([^']+)'\s*,\s*TO_DATE\('([^']+)',\s*'YYYY-MM-DD'\)\s*,\s*'([^']+)'\s*,\s*'([^']+)'\s*,\s*'([^']+)'\s*,\s*'([^']+)'\s*,\s*([0-9.]+)\s*\)",
            sample_sql,
            re.S,
        )

        conn = sqlite3.connect(":memory:")
        try:
            conn.execute("CREATE TABLE BUDGET (BUDGET_ID INT PRIMARY KEY, BUDGET_MONTH TEXT UNIQUE, BUDGET_LIMIT REAL)")
            conn.execute("CREATE TABLE CATEGORY_BUDGET (CATEGORY_BUDGET_ID INT PRIMARY KEY, CATEGORY TEXT UNIQUE, MONTHLY_LIMIT REAL)")
            conn.execute(
                "CREATE TABLE EXPENSES (TRANSACTION_ID TEXT PRIMARY KEY, TX_DATE TEXT, BUDGET_MONTH TEXT, TRANSACTION_TYPE TEXT, CATEGORY TEXT, DESCRIPTION TEXT, AMOUNT REAL)"
            )
            conn.executemany("INSERT INTO BUDGET VALUES (?, ?, ?)", [(int(b[0]), b[1], float(b[2])) for b in budget_rows])
            conn.executemany("INSERT INTO CATEGORY_BUDGET VALUES (?, ?, ?)", [(int(c[0]), c[1], float(c[2])) for c in cat_budget_rows])
            conn.executemany("INSERT INTO EXPENSES VALUES (?, ?, ?, ?, ?, ?, ?)", [(e[0], e[1], e[2], e[3], e[4], e[5], float(e[6])) for e in exp_rows])

            income, expenses, savings = conn.execute(
                """
                SELECT
                    COALESCE(SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE 0 END), 0),
                    COALESCE(SUM(CASE WHEN TRANSACTION_TYPE = 'Expense' THEN AMOUNT ELSE 0 END), 0),
                    COALESCE(SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE -AMOUNT END), 0)
                FROM EXPENSES
                """
            ).fetchone()
            self.assertEqual((income, expenses, savings), (384600.0, 223800.0, 160800.0))

            monthly_sql = conn.execute(
                """
                WITH m AS (
                    SELECT
                        b.BUDGET_MONTH,
                        COALESCE(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Expense' THEN e.AMOUNT ELSE 0 END), 0) AS EXP,
                        b.BUDGET_LIMIT,
                        CASE
                            WHEN COALESCE(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Expense' THEN e.AMOUNT ELSE 0 END), 0) > b.BUDGET_LIMIT THEN 'EXCEEDED'
                            WHEN COALESCE(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Expense' THEN e.AMOUNT ELSE 0 END), 0) / b.BUDGET_LIMIT >= 0.80 THEN 'NEAR LIMIT'
                            ELSE 'WITHIN BUDGET'
                        END AS STATUS
                    FROM BUDGET b
                    LEFT JOIN EXPENSES e ON b.BUDGET_MONTH = e.BUDGET_MONTH
                    GROUP BY b.BUDGET_MONTH, b.BUDGET_LIMIT
                )
                SELECT
                    BUDGET_MONTH,
                    EXP,
                    EXP - COALESCE(LAG(EXP) OVER (ORDER BY BUDGET_MONTH), EXP) AS MOM_CHANGE,
                    STATUS
                FROM m
                ORDER BY BUDGET_MONTH
                """
            ).fetchall()
            self.assertEqual([r[0] for r in monthly_sql if r[3] == "EXCEEDED"], ["2026-10", "2026-12"])
            self.assertEqual([r[0] for r in monthly_sql if r[3] == "NEAR LIMIT"], ["2026-08", "2026-11"])
            self.assertEqual(monthly_sql[1][2], 4150.0)

            cat_over = conn.execute(
                """
                SELECT cb.CATEGORY
                FROM CATEGORY_BUDGET cb
                LEFT JOIN EXPENSES e ON cb.CATEGORY = e.CATEGORY AND e.TRANSACTION_TYPE = 'Expense'
                GROUP BY cb.CATEGORY, cb.MONTHLY_LIMIT
                HAVING COALESCE(SUM(e.AMOUNT), 0) > cb.MONTHLY_LIMIT * (SELECT COUNT(*) FROM BUDGET)
                """
            ).fetchall()
            self.assertEqual([r[0] for r in cat_over], ["Shopping"])

            final_running = conn.execute(
                """
                SELECT SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE -AMOUNT END)
                    OVER (ORDER BY TX_DATE, TRANSACTION_ID ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
                FROM EXPENSES
                ORDER BY TX_DATE DESC, TRANSACTION_ID DESC
                LIMIT 1
                """
            ).fetchone()[0]
            self.assertEqual(final_running, 160800.0)
        finally:
            conn.close()

    def test_oracle_sql_defensive_standards(self) -> None:
        for sql_name in ("schema.sql", "sample_data.sql", "queries.sql", "budget_check.sql", "run_all.sql"):
            sql_text = (ROOT_DIR / "database" / sql_name).read_text(encoding="utf-8")
            self.assertIn("SET DEFINE OFF;", sql_text.upper(), f"Missing SET DEFINE OFF in {sql_name}")

        schema_sql = (ROOT_DIR / "database" / "schema.sql").read_text(encoding="utf-8")
        for obj in ("CATEGORY_BUDGET", "BUDGET_ALERTS_LOG", "V_CATEGORY_BUDGET_SUMMARY", "TRG_AUDIT_EXPENSE_MUTATION"):
            self.assertIn(obj, schema_sql)

    def test_powerbi_artifacts_and_optional_pbix(self) -> None:
        theme = json.loads((ROOT_DIR / "powerbi" / "theme.json").read_text(encoding="utf-8"))
        self.assertIn("FinPulse", theme["name"])

        dax_text = (ROOT_DIR / "powerbi" / "dax_measures.dax").read_text(encoding="utf-8")
        for measure in ("Total Income =", "Total Expenses =", "Cumulative Net Savings =", "Category Budget Cap =", "MoM Expense Growth % ="):
            self.assertIn(measure, dax_text)

        self.assertTrue((ROOT_DIR / "powerbi" / "power_query_setup.m").exists())

        pbix = ROOT_DIR / "powerbi" / "Personal_Expense_Tracker.pbix"
        if pbix.exists():
            self.assertTrue(zipfile.is_zipfile(pbix))
            with zipfile.ZipFile(pbix) as z:
                self.assertIn("DataModel", z.namelist())


if __name__ == "__main__":
    unittest.main()
