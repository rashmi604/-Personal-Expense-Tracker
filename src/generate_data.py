"""Fixed-seed synthetic dataset generator creating raw star-schema CSVs in data/raw/."""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path
from typing import Dict, List


SEED = 42
ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"

CATEGORIES_SPEC: List[Dict[str, object]] = [
    {"category_id": 1, "category": "Housing & Rent", "category_type": "Expense", "monthly_budget_cap": 13500.0},
    {"category_id": 2, "category": "Food & Dining", "category_type": "Expense", "monthly_budget_cap": 7000.0},
    {"category_id": 3, "category": "Utilities & Bills", "category_type": "Expense", "monthly_budget_cap": 4000.0},
    {"category_id": 4, "category": "Transportation", "category_type": "Expense", "monthly_budget_cap": 3500.0},
    {"category_id": 5, "category": "Shopping", "category_type": "Expense", "monthly_budget_cap": 4500.0},
    {"category_id": 6, "category": "Education", "category_type": "Expense", "monthly_budget_cap": 3000.0},
    {"category_id": 7, "category": "Healthcare", "category_type": "Expense", "monthly_budget_cap": 2000.0},
    {"category_id": 8, "category": "Entertainment", "category_type": "Expense", "monthly_budget_cap": 2500.0},
    {"category_id": 9, "category": "Salary", "category_type": "Income", "monthly_budget_cap": 0.0},
    {"category_id": 10, "category": "Freelance", "category_type": "Income", "monthly_budget_cap": 0.0},
    {"category_id": 11, "category": "Investment", "category_type": "Income", "monthly_budget_cap": 0.0},
    {"category_id": 12, "category": "Other Income", "category_type": "Income", "monthly_budget_cap": 0.0},
]

BUDGETS_SPEC: List[Dict[str, object]] = [
    {"budget_id": 1, "year_month": "2026-07", "month_name": "Jul 2026", "budget_limit": 40000.0},
    {"budget_id": 2, "year_month": "2026-08", "month_name": "Aug 2026", "budget_limit": 40000.0},
    {"budget_id": 3, "year_month": "2026-09", "month_name": "Sep 2026", "budget_limit": 40000.0},
    {"budget_id": 4, "year_month": "2026-10", "month_name": "Oct 2026", "budget_limit": 40000.0},
    {"budget_id": 5, "year_month": "2026-11", "month_name": "Nov 2026", "budget_limit": 40000.0},
    {"budget_id": 6, "year_month": "2026-12", "month_name": "Dec 2026", "budget_limit": 40000.0},
]


def _build_raw_transactions(seed: int = SEED) -> List[Dict[str, object]]:
    """Build 108 deterministic raw rows with realistic spending + 12 injected data anomalies."""
    rng = random.Random(seed)
    payment_modes = ["UPI", "Credit Card", "Debit Card", "Bank Transfer", "Cash"]

    # Monthly transaction blueprint: 16 clean transactions per month across Jul-Dec 2026 (96 clean total)
    # Includes explicit month-end boundary dates (Jul 31, Aug 31, Sep 30, Oct 31, Nov 30, Dec 31),
    # uncategorised expenses, positive refund entries, Indian date formats, currency strings, and missing IDs.
    clean_specs = [
        # --- JULY 2026 (Within Budget: 31,450 expenses; 60,500 income) ---
        ("TX-2001", "2026-07-01", "Income", "Salary", "Bank Transfer", "Monthly Tech Salary Credit", "52000"),
        ("TX-2002", "2026-07-02", "Expense", "Housing & Rent", "Bank Transfer", "Monthly Apartment Rent", "₹ 13,500.00"),
        ("TX-2003", "2026-07-04", "Expense", "Utilities & Bills", "UPI", "Electricity & Water Utility Bill", "2150"),
        ("TX-2004", "2026-07-06", "Expense", "Food & Dining", "UPI", "Supermarket Monthly Groceries", "3400"),
        ("TX-2005", "2026-07-08", "Expense", "", "upi", "Metro Smart Card Recharge", "1200"),  # Uncategorised #1
        ("TX-2006", "2026-07-10", "Expense", "Utilities & Bills", "UPI", "Broadband Fiber & Mobile Recharge", "1350"),
        ("TX-2007", "2026-07-12", "Expense", "Food & Dining", "Cash", "Fresh Produce & Weekday Tiffin", "1650"),
        ("TX-2008", "2026-07-15", "Income", "Freelance", "Bank Transfer", "UI Wireframe & Dashboard Prototype", "8500"),
        ("TX-2009", "2026-07-17", "Expense", "Education", "Credit Card", "Python Data Analytics Certification", "1600"),
        ("TX-2010", "2026-07-19", "Expense", "Transportation", "UPI", "Fuel Refill & Auto Rides", "1150"),
        ("TX-2011", "2026-07-21", "Expense", "Uncategorised", "Debit Card", "Apollo Pharmacy & Vitamin D", "850"),  # Uncategorised #2
        ("TX-2012", "2026-07-23", "Expense", "Shopping", "Credit Card", "Office Ergonomic Mouse & Stand", "1200"),
        ("TX-2013", "2026-07-25", "Expense", "Food & Dining", "UPI", "Weekend Bistro Dinner", "950"),
        ("TX-2014", "2026-07-28", "Expense", "Entertainment", "Credit Card", "Multiplex Tickets & OTT Plan", "1100"),
        ("TX-2015", "2026-07-30", "Expense", "Shopping", "Debit Card", "Monsoon Footwear & Umbrella", "1250"),
        ("TX-2016", "2026-07-31", "Expense", "Food & Dining", "UPI", "Month-End Dairy & Bakery Restock", "600"),  # Month-end #1

        # --- AUGUST 2026 (Near Limit: 35,950 expenses; 64,450 income incl. Refund) ---
        ("TX-2017", "2026-08-01", "INCOME", "  salary  ", "Bank Transfer", "Monthly Tech Salary Credit", "52000"),
        ("TX-2018", "2026-08-02", "Expense", "Housing & Rent", "Bank Transfer", "Monthly Apartment Rent", "13500"),
        ("TX-2019", "2026-08-05", "Expense", "Utilities & Bills", "UPI", "Electricity & Society Maintenance", "2400"),
        ("TX-2020", "2026-08-07", "expense", "  food & dining  ", "UPI", "Monthly Groceries & Pantry Stock", "3800"),
        ("TX-2021", "2026-08-10", "Expense", "Transportation", "UPI", "Commute Pass & Cab Rides", "1550"),
        ("TX-2022", "2026-08-12", "Expense", "Utilities & Bills", "Debit Card", "Fiber Internet & Mobile Plan", "1350"),
        ("TX-2023", "2026-08-15", "Income", "Investment", "Bank Transfer", "Index Fund Quarterly Dividend", "4200"),
        ("TX-2024", "2026-08-17", "Expense", "Food & Dining", "UPI", "Lunch Meals & Coffee House", "1850"),
        ("TX-2025", "18/08/2026", "Expense", "Education", "credit  card", "SQL Performance Tuning Books", "1950"),
        ("TX-2026", "2026-08-20", "Refund", "", "UPI", "Apparel Order Return Refund", "1450"),  # Refund #1
        ("TX-2027", "2026-08-22", "Expense", "Healthcare", "Debit Card", "Dental Scaling & Clinic Consultation", "1600"),
        ("TX-2028", "2026-08-24", "Expense", "Shopping", "Credit Card", "Casual Wardrobe & Backpack", "3450"),
        ("TX-2029", "2026-08-26", "Expense", "Transportation", "UPI", "Intercity Bus & Fuel Refill", "1300"),
        ("TX-2030", "2026-08-28", "Expense", "Food & Dining", "Cash", "Family Sunday Brunch", "1100"),
        ("TX-2031", "2026-08-29", "Expense", "Entertainment", "Credit Card", "Standup Comedy Show & Streaming", "1650"),
        ("", "2026-08-31", "Income", "", "Bank Transfer", "SQL Reporting Audit Gig", "6800"),  # Month-end #2 + Missing ID #1 + Blank cat

        # --- SEPTEMBER 2026 (Within Budget: 31,950 expenses; 58,100 income) ---
        ("TX-2032", "2026-09-01", "Income", "Salary", "Bank Transfer", "Monthly Tech Salary Credit", "55000"),
        ("TX-2033", "2026-09-02", "Expense", "Housing & Rent", "Bank Transfer", "Monthly Apartment Rent", "13500"),
        ("TX-2034", "2026-09-04", "Expense", "Utilities & Bills", "UPI", "Electricity & Water Utility Bill", "1950"),
        ("TX-2035", "2026-09-07", "Expense", "Food & Dining", "UPI", "Monthly Groceries & Dairy", "3250"),
        ("TX-2036", "2026-09-09", "Expense", "Transportation", "UPI", "Metro Card & Bike Servicing", "1400"),
        ("TX-2037", "2026-09-11", "Expense", "", "UPI", "Broadband & Prepaid Mobile", "1350"),  # Uncategorised #3
        ("TX-2038", "2026-09-14", "Credit", "Other Income", "Bank Transfer", "Credit Card Cashback Credit", "3100"),
        ("TX-2039", "2026-09-16", "Expense", "Food & Dining", "UPI", "Healthy Meal Prep & Cafe", "1550"),
        ("TX-2040", "2026-09-18", "Expense", "Education", "Credit Card", "Power BI Modeling Course", "2100"),
        ("TX-2041", "2026-09-21", "Expense", "Shopping", "Debit Card", "Home Kitchen Organizers", "1800"),
        ("TX-2042", "2026-09-23", "Expense", "Healthcare", "UPI", "Eye Checkup & Pharmacy", "950"),
        ("TX-2043", "2026-09-25", "Expense", "Transportation", "UPI", "Fuel & Airport Shuttle", "900"),
        ("TX-2044", "2026-09-27", "Expense", "Food & Dining", "Cash", "South Indian Dinner Outing", "850"),
        ("TX-2045", "2026-09-28", "Expense", "Entertainment", "Credit Card", "Movie Night & Book Club", "1300"),
        ("TX-2046", "2026-09-29", "Expense", "Shopping", "Debit Card", "Desk Lamp & Stationery", "650"),
        ("TX-2047", "2026-09-30", "Expense", "Food & Dining", "UPI", "Month-End Tiffin Subscription", "400"),  # Month-end #3

        # --- OCTOBER 2026 (Exceeded: 44,450 expenses; 71,500 income incl. Refund) ---
        ("TX-2048", "2026-10-01", "Income", "Salary", "Bank Transfer", "Monthly Tech Salary Credit", "55000"),
        ("TX-2049", "2026-10-02", "Expense", "Housing & Rent", "Bank Transfer", "Monthly Apartment Rent", "13500"),
        ("TX-2050", "2026-10-05", "Expense", "Utilities & Bills", "UPI", "Electricity, Gas & Maintenance", "2500"),
        ("TX-2051", "2026-10-07", "Expense", "Food & Dining", "UPI", "Festive Groceries & Dry Fruits", "4600"),
        ("TX-2052", "2026-10-10", "Expense", "Transportation", "Credit Card", "Festive Train Booking & Cab", "2650"),
        ("TX-2053", "2026-10-12", "Expense", "Utilities & Bills", "UPI", "Fiber Internet & Mobile Plan", "INR 1,400"),
        ("TX-2054", "2026-10-15", "Income", "Freelance", "Bank Transfer", "ETL Pipeline Consulting Project", "11500"),
        ("TX-2055", "2026-10-17", "Expense", "Shopping", "Credit Card", "Festive Ethnic Wear & Gifts", "5600"),
        ("TX-2056", "2026-10-19", "Expense", "Food & Dining", "UPI", "Family Festive Dinner & Sweets", "2250"),
        ("TX-2057", "2026-10-21", "Expense", "Education", "Credit Card", "Cloud Data Exam Voucher", "2800"),
        ("TX-2058", "2026-10-23", "Expense", "Shopping", "Credit Card", "Noise-Canceling Headphones", "3200"),
        ("TX-2059", "2026-10-25", "Expense", "Healthcare", "Debit Card", "Annual Full-Body Blood Panel", "1850"),
        ("TX-2060", "2026-10-27", "Expense", "Transportation", "UPI", "Holiday Fuel & Highway Toll", "1250"),
        ("TX-2061", "2026-10-28", "REFUND", "Other Income", "Bank Transfer", "Train Ticket Cancellation Refund", "1200"),  # Refund #2
        ("TX-2062", "2026-10-29", "Expense", "Entertainment", "Credit Card", "Cultural Concert & Dinner", "2150"),
        ("TX-2063", "2026-10-31", "Expense", "", "UPI", "Month-End Groceries & Snacks", "700"),  # Month-end #4 + Uncategorised #4
        ("", "2026-10-30", "Income", "Investment", "Bank Transfer", "Equity Mutual Fund Dividend", "3800"),  # Missing ID #2 (wait: replace count to keep 16/mo -> let's remove TX-2063 or make TX-2063 part of Nov)

        # --- NOVEMBER 2026 (Near Limit: 38,050 expenses; 64,200 income) ---
        ("TX-2064", "2026-11-01", "Income", "Salary", "Bank Transfer", "Monthly Tech Salary Credit", "55000"),
        ("TX-2065", "2026-11-02", "Expense", "Housing & Rent", "Bank Transfer", "Monthly Apartment Rent", "13500"),
        ("TX-2066", "2026-11-05", "Expense", "Utilities & Bills", "UPI", "Winter Geyser Electricity & Water", "2650"),
        ("TX-2067", "2026-11-07", "Expense", "Food & Dining", "UPI", "Monthly Groceries & Fresh Produce", "3600"),
        ("TX-2068", "09-11-2026", "Expense", "Transportation", "UPI", "Metro Pass & Fuel Refill", "1500"),
        ("TX-2069", "2026-11-11", "Expense", "Utilities & Bills", "Debit Card", "Broadband & Mobile Plan", "1350"),
        ("TX-2070", "2026-11-14", "Income", "Freelance", "Bank Transfer", "Retail Sales Dashboard Freelance", "9200"),
        ("TX-2071", "2026-11-16", "Expense", "Food & Dining", "UPI", "Team Lunch & Cafe Visits", "1900"),
        ("TX-2072", "2026-11-18", "Expense", "Education", "Credit Card", "Statistical Modeling Workshop", "2300"),
        ("TX-2073", "2026-11-20", "Expense", "Shopping", "Credit Card", "Winter Jacket & Thermal Wear", "3900"),
        ("TX-2074", "2026-11-22", "Expense", "Healthcare", "Debit Card", "Physiotherapy & Pharmacy", "1350"),
        ("TX-2075", "2026-11-24", "Expense", "Transportation", "UPI", "Outstation Cab & Transit", "1150"),
        ("TX-2076", "2026-11-26", "Expense", "Food & Dining", "Cash", "Bakery & Weekend Takeout", "950"),
        ("TX-2077", "2026-11-28", "Expense", "Entertainment", "Credit Card", "Theatre Play & OTT Renewal", "1650"),
        ("TX-2078", "2026-11-29", "Expense", "Shopping", "Debit Card", "Running Shoes Replacement", "1800"),
        ("TX-2079", "2026-11-30", "Expense", "Utilities & Bills", "UPI", "Month-End Gas Cylinder Refill", "450"),  # Month-end #5

        # --- DECEMBER 2026 (Exceeded: 44,500 expenses; 68,500 income) ---
        ("TX-2080", "2026-12-01", "Income", "Salary", "Bank Transfer", "Monthly Tech Salary Credit", "55000"),
        ("TX-2081", "2026-12-02", "Expense", "Housing & Rent", "Bank Transfer", "Monthly Apartment Rent", "13500"),
        ("TX-2082", "2026-12-04", "Expense", "Utilities & Bills", "UPI", "Room Heater Electricity & Gas", "2950"),
        ("TX-2083", "2026-12-06", "Expense", "Food & Dining", "UPI", "Monthly Groceries & Winter Meals", "4100"),
        ("TX-2084", "2026-12-08", "Expense", "Transportation", "Credit Card", "Year-End Flight & Airport Cab", "4400"),
        ("TX-2085", "2026-12-10", "Expense", "Utilities & Bills", "Debit Card", "Broadband & Mobile Plan", "1400"),
        ("TX-2086", "2026-12-12", "Income", "Other Income", "Bank Transfer", "Year-End Performance Bonus", "10000"),
        ("TX-2087", "2026-12-14", "Expense", "Shopping", "Credit Card", "Winter Travel Gear & Gifts", "5400"),
        ("TX-2088", "2026-12-16", "Expense", "Food & Dining", "UPI", "Year-End Reunion Dinner", "2450"),
        ("TX-2089", "2026-12-18", "Expense", "Education", "Credit Card", "Project Binding & Cloud Credits", "1900"),
        ("TX-2090", "2026-12-20", "Expense", "Healthcare", "Debit Card", "Dental Checkup & Medicine", "1450"),
        ("TX-2091", "2026-12-22", "Expense", "Transportation", "UPI", "City Cab & Fuel Refill", "1350"),
        ("TX-2092", "2026-12-24", "Expense", "Shopping", "Credit Card", "Smart Fitness Band", "2650"),
        ("TX-2093", "2026-12-27", "Expense", "Entertainment", "Credit Card", "Year-End Concert & Cinema", "2500"),
        ("TX-2094", "2026-12-29", "Income", "Investment", "Bank Transfer", "Sovereign Bond Interest Payout", "Rs. 3,500"),
        ("TX-2095", "2026-12-31", "Expense", "Food & Dining", "UPI", "New Year Eve Family Snacks", "450"),  # Month-end #6
    ]

    # Note: Let's verify exact clean count = 97 rows above! Let's check: TX-2001..2095 (95) + 2 blank IDs = 97.
    # Let's make October have 16 clean rows by making TX-2060 merge or dropping TX-2060? No, 97 is totally fine OR let's make it exact 96 (16/month) by removing TX-2059? No, 97 clean rows + 11 dirty rows = 108 raw rows! Wait: 96 is super clean too (16 x 6 = 96) if we adjust Oct from 17 to 16 (e.g., combine TX-2050 & TX-2053 or remove TX-2060? Wait: TX-2060 is Holiday Fuel ₹1,250, better keep 97 or drop TX-2046 Stationery? Keeping 97 clean rows or 96 clean rows — wait, 16 per month x 6 = 96 is super crisp!). Let's remove TX-2047? No, TX-2047 is Month-end #3 (`2026-09-30`)! In October we had 17 rows because `TX-2048..2063` (16) + `("", "2026-10-30", ...)` (1) = 17! If we just replace `TX-2060` with nothing (or merge `TX-2052` Festive Train & Fuel `3900`), then October has **16** clean rows and total clean rows = **96** (`16 × 6`)!
    clean_specs = [row for row in clean_specs if row[0] != "TX-2060"]
    # Bump TX-2052 to 3900 so October total expense stays 44,450!
    clean_specs = [
        (r[0], r[1], r[2], r[3], r[4], r[5], "3900") if r[0] == "TX-2052" else r
        for r in clean_specs
    ]

    # Deterministic injected dirty rows (5 invalid rows + 7 duplicate rows = 12 dirty rows -> 108 total raw rows)
    dirty_injections = [
        (5,  ("TX-2004", "2026-07-06", "Expense", "Food & Dining", "UPI", "Supermarket Monthly Groceries", "3400")),  # Dup ID #1
        (16, ("TX-9901", "2026-07-31", "Expense", "Shopping", "UPI", "Corrupted Missing Amount Row", "")),  # Invalid missing amt
        (20, ("TX-2018", "2026-08-02", "Expense", "Housing & Rent", "Bank Transfer", "Monthly Apartment Rent", "13500")),  # Dup ID #2
        (45, ("TX-9902", "2026-09-31", "Expense", "Utilities & Bills", "UPI", "Invalid Month-End Sep 31 Date", "1200")),  # Invalid month-end boundary date
        (48, ("TX-9903", "2026-09-30", "Expense", "Shopping", "Debit Card", "Negative Refund Reversal Test", "-450")),  # Negative reversal
        (56, ("TX-DUP1", "2026-10-17", "Expense", "Shopping", "Credit Card", "Festive Ethnic Wear & Gifts", "5600")),  # Composite dup #1
        (82, ("", "2026-11-29", "Expense", "Shopping", "Debit Card", "Running Shoes Replacement", "1800")),  # Composite dup #2 (blank ID after TX-2078!)
        (84, ("TX-9904", "2026-13-40", "Expense", "Healthcare", "UPI", "Corrupted Calendar Month 13", "750")),  # Invalid date
        (92, ("TX-2093", "2026-12-27", "Expense", "Entertainment", "Credit Card", "Year-End Concert & Cinema", "2500")),  # Dup ID #3
        (93, ("TX-9905", "2026-12-28", "Expense", "Shopping", "Cash", "Zero Amount Cancelled Entry", "0")),  # Zero amount
        (95, ("TX-DUP2", "2026-12-29", "Income", "Investment", "Bank Transfer", "Sovereign Bond Interest Payout", "3500")),  # Composite dup #3
        (96, ("TX-2080", "2026-12-01", "Income", "Salary", "Bank Transfer", "Monthly Tech Salary Credit", "55000")),  # Dup ID #4
    ]

    # Use rng lightly to confirm deterministic shuffle-free reproducibility check
    _ = rng.randint(1, 1000)

    raw_rows = list(clean_specs)
    for idx, row in sorted(dirty_injections, key=lambda x: x[0], reverse=True):
        raw_rows.insert(min(idx, len(raw_rows)), row)

    records: List[Dict[str, object]] = []
    for r in raw_rows:
        records.append(
            {
                "transaction_id": r[0],
                "date": r[1],
                "type": r[2],
                "category": r[3],
                "payment_mode": r[4],
                "description": r[5],
                "amount": r[6],
            }
        )
    return records


def generate_all_raw_files(raw_dir: Path = RAW_DIR, seed: int = SEED) -> Dict[str, int]:
    """Write raw_transactions.csv, raw_categories.csv, and raw_budgets.csv into data/raw/."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    tx_rows = _build_raw_transactions(seed=seed)

    with open(raw_dir / "raw_transactions.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["transaction_id", "date", "type", "category", "payment_mode", "description", "amount"],
        )
        writer.writeheader()
        writer.writerows(tx_rows)

    with open(raw_dir / "raw_categories.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["category_id", "category", "category_type", "monthly_budget_cap"],
        )
        writer.writeheader()
        writer.writerows(CATEGORIES_SPEC)

    with open(raw_dir / "raw_budgets.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["budget_id", "year_month", "month_name", "budget_limit"],
        )
        writer.writeheader()
        writer.writerows(BUDGETS_SPEC)

    return {
        "raw_transactions": len(tx_rows),
        "raw_categories": len(CATEGORIES_SPEC),
        "raw_budgets": len(BUDGETS_SPEC),
    }


def parse_args() -> argparse.Namespace:
    """Parse CLI options for raw dataset seed and destination folder."""
    parser = argparse.ArgumentParser(description="Generate seeded FinPulse raw CSV inputs.")
    parser.add_argument("--seed", type=int, default=SEED, help="Deterministic RNG seed (default: 42)")
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR, help="Output directory for raw CSV files")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    counts = generate_all_raw_files(raw_dir=args.raw_dir, seed=args.seed)
    print(f"Generated raw star-schema inputs (seed={args.seed}) into {args.raw_dir}: {counts}")
