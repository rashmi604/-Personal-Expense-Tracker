"""Automated unit, integration, SQL-parity, analytics, and Streamlit test suite."""

from contextlib import closing
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
import pandas as pd

from src.clean_data import (
    _infer_category,
    _normalize_category,
    _normalize_payment_mode,
    _parse_amounts,
    _parse_dates,
    clean_all_data,
)
from tests.test_pipeline import DB_PATH, REPORTS_DIR, ROOT_DIR, run_all_tests


class TestFinPulsePipeline(unittest.TestCase):
    def test_full_pipeline_assertions(self) -> None:
        all_passed, results = run_all_tests()
        failed = [r for r in results if r["status"] != "PASS"]
        self.assertTrue(all_passed, f"Failed pipeline assertions: {failed}")


class TestFinPulseUnits(unittest.TestCase):
    def test_date_parsing_and_currency_cleaning(self) -> None:
        dates = _parse_dates(pd.Series(["2026-07-01", "18/08/2026", "20-11-2026", "2026-09-31"]))
        self.assertEqual(dates.iloc[0].strftime("%Y-%m-%d"), "2026-07-01")
        self.assertEqual(dates.iloc[1].strftime("%Y-%m-%d"), "2026-08-18")
        self.assertEqual(dates.iloc[2].strftime("%Y-%m-%d"), "2026-11-20")
        self.assertTrue(pd.isna(dates.iloc[3]))

        amts = _parse_amounts(pd.Series(["INR 1,250.50", "Rs. 3,400", "₹ 13,500.00", "-450", ""]))
        self.assertEqual(float(amts.iloc[0]), 1250.50)
        self.assertEqual(float(amts.iloc[1]), 3400.0)
        self.assertEqual(float(amts.iloc[2]), 13500.0)
        self.assertEqual(float(amts.iloc[3]), -450.0)
        self.assertTrue(pd.isna(amts.iloc[4]))

    def test_category_imputation_and_payment_mode_normalization(self) -> None:
        cat_med, changed_med = _normalize_category("Uncategorised", "Apollo Pharmacy & Vitamin D", "Expense")
        self.assertEqual(cat_med, "Healthcare")
        self.assertTrue(changed_med)

        cat_trim, changed_trim = _normalize_category("  food & dining  ", "Groceries", "Expense")
        self.assertEqual(cat_trim, "Food & Dining")
        self.assertTrue(changed_trim)

        self.assertEqual(_infer_category("Unknown Merchant", "Income"), "Other Income")
        pm_mode, pm_changed = _normalize_payment_mode(" credit  card ")
        self.assertEqual(pm_mode, "Credit Card")
        self.assertTrue(pm_changed)

    def test_missing_raw_inputs_raises_and_quarantine_audited(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                clean_all_data(raw_dir=Path(tmp) / "missing_raw", clean_dir=Path(tmp) / "out_clean")

        rej_df = pd.read_csv(ROOT_DIR / "data" / "clean" / "rejected_rows.csv", dtype=str, keep_default_na=False)
        self.assertEqual(len(rej_df), 12)
        self.assertTrue((rej_df["rejection_reason"].str.strip() != "").all())
        self.assertIn("Invalid calendar/month-end date (2026-09-31)", set(rej_df["rejection_reason"]))

    def test_sqlite_views_indexes_and_lag_trend(self) -> None:
        with closing(sqlite3.connect(DB_PATH)) as conn:
            indexes = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='index';").fetchall()}
            self.assertIn("idx_fact_payment_mode", indexes)
            view_rows = conn.execute("SELECT year_month, budget_status FROM v_monthly_budget_summary ORDER BY year_month;").fetchall()
        self.assertEqual(len(view_rows), 6)
        status_map = dict(view_rows)
        self.assertEqual(status_map["2026-10"], "Exceeded")
        self.assertEqual(status_map["2026-12"], "Exceeded")

        lag_df = pd.read_csv(REPORTS_DIR / "sql_q3_mom_lag_trend.csv")
        oct_row = lag_df.loc[lag_df["year_month"] == "2026-10"].iloc[0]
        self.assertEqual(float(oct_row["mom_expense_change"]), 12500.0)

    def test_kpi_json_iqr_and_wma_forecast_math(self) -> None:
        kpis = json.loads((REPORTS_DIR / "kpis.json").read_text(encoding="utf-8"))
        hl = kpis["headline_kpis"]
        iqr = kpis["outlier_audit"]

        self.assertAlmostEqual(iqr["upper_cutoff"], iqr["q3"] + 1.5 * iqr["iqr"], places=2)
        self.assertEqual(iqr["outlier_count"], 8)
        self.assertEqual(hl["health_grade"], "A+")

        oct_dec = [m["total_expenses"] for m in kpis["monthly_summary"][-3:]]
        expected_wma = round(0.2 * oct_dec[0] + 0.3 * oct_dec[1] + 0.5 * oct_dec[2], 2)
        self.assertAlmostEqual(hl["next_month_forecast"], expected_wma, places=2)

    def test_streamlit_sidebar_filter_reactivity(self) -> None:
        from streamlit.testing.v1 import AppTest

        at = AppTest.from_file(str(ROOT_DIR / "app" / "streamlit_app.py")).run()
        self.assertFalse(at.exception)
        self.assertEqual([m.value for m in at.metric], ["INR 387,250.00", "INR 226,400.00", "INR 160,850.00", "94.33%"])

        at.sidebar.radio[0].set_value("Refunds Only (is_refund=1)").run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[0].value, "INR 2,650.00")


if __name__ == "__main__":
    unittest.main()
