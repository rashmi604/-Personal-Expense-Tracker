"""Automated unit, integration, SQL-parity, analytics, and Streamlit test suite."""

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


if __name__ == "__main__":
    unittest.main()
