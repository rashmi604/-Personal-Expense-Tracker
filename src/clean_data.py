"""Auditable ETL cleaning script: reads data/raw/* and outputs data/clean/* + data_quality_log.csv."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, List, Tuple
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
CLEAN_DIR = ROOT_DIR / "data" / "clean"

CANONICAL_CATEGORIES: Dict[str, str] = {
    "housing & rent": "Housing & Rent",
    "food & dining": "Food & Dining",
    "utilities & bills": "Utilities & Bills",
    "transportation": "Transportation",
    "shopping": "Shopping",
    "education": "Education",
    "healthcare": "Healthcare",
    "entertainment": "Entertainment",
    "salary": "Salary",
    "freelance": "Freelance",
    "investment": "Investment",
    "other income": "Other Income",
}

INCOME_CATEGORIES = {"Salary", "Freelance", "Investment", "Other Income"}

CANONICAL_PAYMENT_MODES: Dict[str, str] = {
    "upi": "UPI",
    "credit card": "Credit Card",
    "debit card": "Debit Card",
    "bank transfer": "Bank Transfer",
    "cash": "Cash",
}

KEYWORD_CATEGORY_RULES: Tuple[Tuple[str, str], ...] = (
    ("rent", "Housing & Rent"),
    ("apartment", "Housing & Rent"),
    ("grocer", "Food & Dining"),
    ("dairy", "Food & Dining"),
    ("bakery", "Food & Dining"),
    ("tiffin", "Food & Dining"),
    ("bistro", "Food & Dining"),
    ("meal", "Food & Dining"),
    ("dinner", "Food & Dining"),
    ("brunch", "Food & Dining"),
    ("lunch", "Food & Dining"),
    ("snack", "Food & Dining"),
    ("metro", "Transportation"),
    ("fuel", "Transportation"),
    ("cab", "Transportation"),
    ("train", "Transportation"),
    ("flight", "Transportation"),
    ("shuttle", "Transportation"),
    ("bus", "Transportation"),
    ("electricity", "Utilities & Bills"),
    ("internet", "Utilities & Bills"),
    ("broadband", "Utilities & Bills"),
    ("water", "Utilities & Bills"),
    ("mobile", "Utilities & Bills"),
    ("gas", "Utilities & Bills"),
    ("pharmacy", "Healthcare"),
    ("apollo", "Healthcare"),
    ("dental", "Healthcare"),
    ("clinic", "Healthcare"),
    ("physiotherapy", "Healthcare"),
    ("medicine", "Healthcare"),
    ("blood", "Healthcare"),
    ("course", "Education"),
    ("book", "Education"),
    ("workshop", "Education"),
    ("certification", "Education"),
    ("exam", "Education"),
    ("cinema", "Entertainment"),
    ("multiplex", "Entertainment"),
    ("movie", "Entertainment"),
    ("concert", "Entertainment"),
    ("standup", "Entertainment"),
    ("theatre", "Entertainment"),
    ("salary", "Salary"),
    ("freelance", "Freelance"),
    ("audit", "Freelance"),
    ("consulting", "Freelance"),
    ("prototype", "Freelance"),
    ("dividend", "Investment"),
    ("interest", "Investment"),
    ("refund", "Other Income"),
    ("cashback", "Other Income"),
    ("bonus", "Other Income"),
)


def _parse_dates(series: pd.Series) -> pd.Series:
    """Parse ISO YYYY-MM-DD and Indian DD/MM/YYYY or DD-MM-YYYY without silent coercion errors."""
    text = series.astype("string").str.strip()
    parsed = pd.to_datetime(text, format="%Y-%m-%d", errors="coerce")
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):
        mask = parsed.isna() & text.notna() & (text != "")
        if not mask.any():
            break
        parsed.loc[mask] = pd.to_datetime(text.loc[mask], format=fmt, errors="coerce")
    return parsed


def _parse_amounts(series: pd.Series) -> pd.Series:
    """Strip INR, Rs., currency symbols, and commas before numeric conversion."""
    cleaned = (
        series.astype("string")
        .str.replace(r"(?i)\b(?:INR|RS)\b\.?", "", regex=True)
        .str.replace(r"[₹$,\s]", "", regex=True)
        .replace("", pd.NA)
    )
    return pd.to_numeric(cleaned, errors="coerce")


def _infer_category(description: str, tx_type: str) -> str:
    low = str(description).lower()
    for kw, cat in KEYWORD_CATEGORY_RULES:
        if kw in low:
            return cat
    return "Other Income" if tx_type == "Income" else "Shopping"


def _normalize_category(raw_cat: object, description: str, tx_type: str) -> Tuple[str, bool]:
    text = " ".join(str("" if pd.isna(raw_cat) else raw_cat).strip().split())
    low = text.lower()
    if low in ("", "uncategorised", "uncategorized", "none", "na", "null"):
        return _infer_category(description, tx_type), True
    if low in CANONICAL_CATEGORIES:
        return CANONICAL_CATEGORIES[low], (text != CANONICAL_CATEGORIES[low])
    return text.title(), True


def _normalize_payment_mode(raw_mode: object) -> Tuple[str, bool]:
    text = " ".join(str("" if pd.isna(raw_mode) else raw_mode).strip().split())
    low = text.lower()
    if not low:
        return "UPI", True
    if low in CANONICAL_PAYMENT_MODES:
        canon = CANONICAL_PAYMENT_MODES[low]
        return canon, (text != canon)
    return text.title(), True


def _validate_raw_inputs(raw_dir: Path) -> None:
    """Verify all three expected raw CSV files exist before cleaning starts."""
    required_files = ("raw_transactions.csv", "raw_categories.csv", "raw_budgets.csv")
    missing = [name for name in required_files if not (raw_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing required raw CSV inputs in {raw_dir}: {missing}")


def clean_all_data(raw_dir: Path = RAW_DIR, clean_dir: Path = CLEAN_DIR) -> Dict[str, object]:
    """Read raw CSVs, fix every anomaly, log rule counts, quarantine rejects, and write star tables."""
    _validate_raw_inputs(raw_dir)
    clean_dir.mkdir(parents=True, exist_ok=True)
    raw_tx = pd.read_csv(raw_dir / "raw_transactions.csv", dtype=str, keep_default_na=False)
    raw_cats = pd.read_csv(raw_dir / "raw_categories.csv")
    raw_budgets = pd.read_csv(raw_dir / "raw_budgets.csv")

    rejected_records: List[Dict[str, object]] = []
    quality_log: List[Dict[str, object]] = []

    df = raw_tx.copy()
    raw_count = len(df)
    df["raw_date_str"] = df["date"].astype(str).str.strip()
    df["raw_amt_str"] = df["amount"].astype(str).str.strip()

    # 1. Mixed date parsing & invalid calendar/month-end dates (e.g. 2026-09-31, 2026-13-40)
    non_iso_mask = ~df["raw_date_str"].str.match(r"^\d{4}-\d{2}-\d{2}$")
    df["parsed_date"] = _parse_dates(df["date"])
    bad_date_mask = df["parsed_date"].isna()
    repaired_date_count = int((non_iso_mask & ~bad_date_mask).sum())

    # 2. Currency string parsing & invalid/non-positive amount check
    currency_mask = df["raw_amt_str"].str.contains(r"(?i)(?:INR|RS|₹|\$|,)", regex=True)
    df["parsed_amount"] = _parse_amounts(df["amount"])
    bad_amt_mask = df["parsed_amount"].isna() | (df["parsed_amount"] <= 0)
    repaired_amt_count = int((currency_mask & ~bad_amt_mask).sum())

    for idx, row in df.loc[bad_date_mask | bad_amt_mask].iterrows():
        reasons = []
        if bad_date_mask.loc[idx]:
            reasons.append(f"Invalid calendar/month-end date ({row['raw_date_str']})")
        if bad_amt_mask.loc[idx]:
            reasons.append(f"Missing or non-positive amount ({row['raw_amt_str'] or 'BLANK'})")
        rejected_records.append(
            {
                "transaction_id": row["transaction_id"],
                "date": row["raw_date_str"],
                "type": row["type"],
                "category": row["category"],
                "payment_mode": row["payment_mode"],
                "description": row["description"],
                "amount": row["raw_amt_str"],
                "rejection_reason": "; ".join(reasons),
            }
        )

    valid_df = df.loc[~(bad_date_mask | bad_amt_mask)].copy()
    valid_df["amount"] = valid_df["parsed_amount"].round(2)

    # 3. Refund & type normalization
    refund_count = 0
    coerced_type_count = 0
    norm_types: List[str] = []
    refund_flags: List[int] = []
    for _, row in valid_df.iterrows():
        raw_t = str(row["type"]).strip().lower()
        desc_low = str(row["description"]).lower()
        if raw_t == "refund" or "refund" in desc_low:
            norm_types.append("Income")
            refund_flags.append(1)
            refund_count += 1
        elif raw_t == "income":
            norm_types.append("Income")
            refund_flags.append(0)
        elif raw_t == "expense":
            norm_types.append("Expense")
            refund_flags.append(0)
        else:
            coerced_type_count += 1
            guess = _infer_category(row["description"], "Expense")
            norm_types.append("Income" if guess in INCOME_CATEGORIES else "Expense")
            refund_flags.append(0)
        if str(row["type"]).strip() not in ("Income", "Expense") and raw_t != "refund":
            if raw_t in ("income", "expense"):
                coerced_type_count += 1

    valid_df["type"] = norm_types
    valid_df["is_refund"] = refund_flags

    # 4. Uncategorised expense imputation & text casing cleanup
    imputed_cat_count = 0
    cased_cat_count = 0
    resolved_cats: List[str] = []
    for raw_c, desc, tx_t in zip(valid_df["category"], valid_df["description"], valid_df["type"]):
        raw_c_low = str(raw_c).strip().lower()
        cat, changed = _normalize_category(raw_c, desc, tx_t)
        if raw_c_low in ("", "uncategorised", "uncategorized"):
            imputed_cat_count += 1
        elif changed:
            cased_cat_count += 1
        resolved_cats.append(cat)
    valid_df["category"] = resolved_cats

    # 5. Payment mode normalization
    pm_fixed_count = 0
    resolved_pms: List[str] = []
    for pm in valid_df["payment_mode"]:
        canon_pm, changed = _normalize_payment_mode(pm)
        if changed:
            pm_fixed_count += 1
        resolved_pms.append(canon_pm)
    valid_df["payment_mode"] = resolved_pms
    valid_df["description"] = valid_df["description"].astype(str).str.strip().replace("", "Miscellaneous Transaction")

    # 6. Deduplication (ID duplicates first, then composite signature) — log rejected duplicates too
    valid_df["clean_id"] = valid_df["transaction_id"].astype(str).str.strip()
    valid_df["date_iso"] = valid_df["parsed_date"].dt.strftime("%Y-%m-%d")

    non_empty_id = valid_df["clean_id"] != ""
    dup_id_mask = non_empty_id & valid_df.duplicated(subset=["clean_id"], keep="first")
    for _, row in valid_df.loc[dup_id_mask].iterrows():
        rejected_records.append(
            {
                "transaction_id": row["clean_id"],
                "date": row["date_iso"],
                "type": row["type"],
                "category": row["category"],
                "payment_mode": row["payment_mode"],
                "description": row["description"],
                "amount": row["amount"],
                "rejection_reason": f"Duplicate transaction_id ({row['clean_id']})",
            }
        )
    after_id = valid_df.loc[~dup_id_mask].copy()

    dup_sig_mask = after_id.duplicated(
        subset=["date_iso", "type", "category", "description", "amount"],
        keep="first",
    )
    for _, row in after_id.loc[dup_sig_mask].iterrows():
        rejected_records.append(
            {
                "transaction_id": row["clean_id"] or "(BLANK)",
                "date": row["date_iso"],
                "type": row["type"],
                "category": row["category"],
                "payment_mode": row["payment_mode"],
                "description": row["description"],
                "amount": row["amount"],
                "rejection_reason": "Duplicate composite transaction signature",
            }
        )
    clean_df = after_id.loc[~dup_sig_mask].copy()

    # 7. Deterministic fallback IDs for unique blank-ID rows
    existing_ids = set(clean_df.loc[clean_df["clean_id"] != "", "clean_id"].tolist())
    auto_counter = 1
    generated_id_count = 0
    final_ids: List[str] = []
    for cid in clean_df["clean_id"]:
        if cid:
            final_ids.append(cid)
        else:
            generated_id_count += 1
            while f"TX-AUTO-{auto_counter:04d}" in existing_ids:
                auto_counter += 1
            new_id = f"TX-AUTO-{auto_counter:04d}"
            existing_ids.add(new_id)
            final_ids.append(new_id)
            auto_counter += 1
    clean_df["transaction_id"] = final_ids

    # 8. Star-schema surrogate foreign keys & date features
    clean_df["date"] = clean_df["parsed_date"].dt.strftime("%Y-%m-%d")
    clean_df["date_key"] = clean_df["parsed_date"].dt.strftime("%Y%m%d").astype(int)
    clean_df["year_month"] = clean_df["parsed_date"].dt.strftime("%Y-%m")
    clean_df["month_name"] = clean_df["parsed_date"].dt.strftime("%b %Y")

    cat_map = {str(r["category"]): int(r["category_id"]) for _, r in raw_cats.iterrows()}
    pm_list = ["UPI", "Credit Card", "Debit Card", "Bank Transfer", "Cash"]
    dim_payment_mode = pd.DataFrame(
        [{"payment_mode_id": idx, "payment_mode": pm} for idx, pm in enumerate(pm_list, start=1)]
    )
    pm_map = {pm: idx for idx, pm in enumerate(pm_list, start=1)}

    clean_df["category_id"] = clean_df["category"].map(cat_map).astype(int)
    clean_df["payment_mode_id"] = clean_df["payment_mode"].map(pm_map).astype(int)

    fact_cols = [
        "transaction_id",
        "date_key",
        "date",
        "year_month",
        "month_name",
        "type",
        "category_id",
        "category",
        "payment_mode_id",
        "payment_mode",
        "description",
        "amount",
        "is_refund",
    ]
    fact_df = clean_df[fact_cols].sort_values(by=["date", "transaction_id"]).reset_index(drop=True)

    # Build dim_date covering 2026-07-01 through 2026-12-31 (for Power BI Mark as Date Table)
    cal = pd.date_range("2026-07-01", "2026-12-31", freq="D")
    dim_date = pd.DataFrame(
        {
            "date_key": cal.strftime("%Y%m%d").astype(int),
            "date": cal.strftime("%Y-%m-%d"),
            "year_month": cal.strftime("%Y-%m"),
            "month_name": cal.strftime("%b %Y"),
            "year": cal.year,
            "quarter": ["Q" + str(q) for q in cal.quarter],
            "month_num": cal.month,
            "day_of_month": cal.day,
            "day_name": cal.strftime("%A"),
            "is_month_end": cal.is_month_end.astype(int),
        }
    )

    month_end_fact_count = int(
        fact_df["date_key"].isin(dim_date.loc[dim_date["is_month_end"] == 1, "date_key"]).sum()
    )

    # Audit log table (P6 exact columns: issue, rule_applied, rows_affected)
    quality_log = [
        {
            "issue": "Invalid calendar or month-end boundary date",
            "rule_applied": "Parse ISO/Indian dates strictly; quarantine unparseable dates like 2026-09-31 to rejected_rows.csv",
            "rows_affected": int(bad_date_mask.sum()),
        },
        {
            "issue": "Missing or non-positive amount",
            "rule_applied": "Quarantine blank, zero, or negative expense reversal amounts to rejected_rows.csv (enforce amount > 0)",
            "rows_affected": int(bad_amt_mask.sum()),
        },
        {
            "issue": "Non-ISO Indian date format (DD/MM/YYYY, DD-MM-YYYY)",
            "rule_applied": "Normalize day-first date formats to canonical YYYY-MM-DD",
            "rows_affected": repaired_date_count,
        },
        {
            "issue": "Embedded currency prefixes and commas",
            "rule_applied": "Strip INR, Rs., currency symbols, and commas before 2-decimal rounding",
            "rows_affected": repaired_amt_count,
        },
        {
            "issue": "Refund entries in ledger",
            "rule_applied": "Coerce Refund type to Income/Other Income and tag is_refund=1 for net cashflow audit",
            "rows_affected": refund_count,
        },
        {
            "issue": "Non-standard type casing or variant label",
            "rule_applied": "Standardize INCOME/expense/Credit labels to canonical Income or Expense",
            "rows_affected": coerced_type_count,
        },
        {
            "issue": "Uncategorised or blank category label",
            "rule_applied": "Impute blank/Uncategorised labels via description keyword rules",
            "rows_affected": imputed_cat_count,
        },
        {
            "issue": "Inconsistent category text spacing or casing",
            "rule_applied": "Trim whitespace and map to canonical 12-category dimension",
            "rows_affected": cased_cat_count,
        },
        {
            "issue": "Inconsistent payment mode casing or spacing",
            "rule_applied": "Collapse whitespace and map payment channels to canonical 5 modes",
            "rows_affected": pm_fixed_count,
        },
        {
            "issue": "Duplicate transaction_id records",
            "rule_applied": "Retain first row per non-empty transaction_id and log duplicates to rejected_rows.csv",
            "rows_affected": int(dup_id_mask.sum()),
        },
        {
            "issue": "Composite signature duplicates (incl. blank ID)",
            "rule_applied": "Deduplicate on (date, type, category, description, amount) before auto-ID generation",
            "rows_affected": int(dup_sig_mask.sum()),
        },
        {
            "issue": "Missing transaction_id on unique valid rows",
            "rule_applied": "Assign deterministic sequential fallback IDs (TX-AUTO-0001..)",
            "rows_affected": generated_id_count,
        },
        {
            "issue": "Valid month-end boundary dates verified",
            "rule_applied": "Map 30/31 boundary dates cleanly to dim_date with is_month_end=1",
            "rows_affected": month_end_fact_count,
        },
    ]

    fact_df.to_csv(clean_dir / "fact_transactions.csv", index=False)
    dim_date.to_csv(clean_dir / "dim_date.csv", index=False)
    raw_cats.to_csv(clean_dir / "dim_category.csv", index=False)
    raw_budgets.to_csv(clean_dir / "dim_budget.csv", index=False)
    dim_payment_mode.to_csv(clean_dir / "dim_payment_mode.csv", index=False)
    pd.DataFrame(quality_log).to_csv(clean_dir / "data_quality_log.csv", index=False)
    pd.DataFrame(rejected_records).to_csv(clean_dir / "rejected_rows.csv", index=False)

    return {
        "raw_rows": raw_count,
        "cleaned_rows": len(fact_df),
        "rejected_rows": len(rejected_records),
        "quality_log_entries": len(quality_log),
    }


def parse_args() -> argparse.Namespace:
    """Parse CLI options for raw input directory and cleaned star-schema output directory."""
    parser = argparse.ArgumentParser(description="Clean raw FinPulse CSVs into star-schema tables.")
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR, help="Directory with raw CSV inputs")
    parser.add_argument("--clean-dir", type=Path, default=CLEAN_DIR, help="Output directory for clean CSVs")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    summary = clean_all_data(raw_dir=args.raw_dir, clean_dir=args.clean_dir)
    print("Cleaning completed with zero silent drops:", summary)
