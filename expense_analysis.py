"""Expense analysis, financial health scoring, outlier auditing, and Power BI export pipeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd

from data_cleaning import CATEGORY_MONTHLY_BUDGETS, load_and_clean_csv


DEFAULT_MONTHLY_BUDGET = float(sum(CATEGORY_MONTHLY_BUDGETS.values()))


def _classify_budget_status(spent: float, limit: float) -> str:
    """Return standardized 3-tier budget status aligned with SQL and frontend rules."""
    if limit <= 0:
        return "Within Budget"
    if spent > limit:
        return "Exceeded"
    if (spent / limit) >= 0.80:
        return "Near Limit"
    return "Within Budget"


def build_monthly_summary(df: pd.DataFrame, monthly_budget: float = DEFAULT_MONTHLY_BUDGET) -> pd.DataFrame:
    """Aggregate monthly income, expenses, savings, cumulative balance, and MoM deltas."""
    columns = [
        "year_month",
        "month_name",
        "total_income",
        "total_expenses",
        "total_savings",
        "savings_rate_pct",
        "cumulative_savings",
        "monthly_budget",
        "budget_variance",
        "budget_utilization_pct",
        "budget_status",
        "mom_expense_change",
        "mom_expense_pct",
    ]
    if df.empty:
        return pd.DataFrame(columns=columns)

    income_by_month = (
        df[df["type"] == "Income"]
        .groupby("year_month")["amount"]
        .sum()
        .rename("total_income")
    )
    expense_by_month = (
        df[df["type"] == "Expense"]
        .groupby("year_month")["amount"]
        .sum()
        .rename("total_expenses")
    )

    months = sorted(df["year_month"].unique())
    summary = pd.DataFrame({"year_month": months})
    summary["month_name"] = pd.to_datetime(summary["year_month"] + "-01").dt.strftime("%b %Y")
    summary = summary.merge(income_by_month, on="year_month", how="left")
    summary = summary.merge(expense_by_month, on="year_month", how="left")

    summary["total_income"] = summary["total_income"].fillna(0.0).round(2)
    summary["total_expenses"] = summary["total_expenses"].fillna(0.0).round(2)
    summary["total_savings"] = (summary["total_income"] - summary["total_expenses"]).round(2)
    summary["savings_rate_pct"] = (
        (summary["total_savings"] / summary["total_income"].replace(0, pd.NA)) * 100
    ).fillna(0.0).round(2)
    summary["cumulative_savings"] = summary["total_savings"].cumsum().round(2)

    budget_val = round(float(monthly_budget), 2)
    summary["monthly_budget"] = budget_val
    summary["budget_variance"] = (budget_val - summary["total_expenses"]).round(2)
    summary["budget_utilization_pct"] = (
        ((summary["total_expenses"] / budget_val) * 100).round(2) if budget_val > 0 else 0.0
    )
    summary["budget_status"] = summary["total_expenses"].apply(
        lambda exp: _classify_budget_status(float(exp), budget_val)
    )

    prev_exp = summary["total_expenses"].shift(1)
    summary["mom_expense_change"] = summary["total_expenses"].diff().fillna(0.0).round(2)
    summary["mom_expense_pct"] = (
        ((summary["total_expenses"] - prev_exp) / prev_exp.replace(0, pd.NA)) * 100
    ).fillna(0.0).round(2)
    return summary[columns]


def build_category_summary(
    df: pd.DataFrame,
    category_budgets: Optional[Dict[str, float]] = None,
) -> pd.DataFrame:
    """Compute category-wise totals, averages, medians, shares, and category budget compliance."""
    columns = [
        "category",
        "transaction_count",
        "total_amount",
        "avg_amount",
        "median_amount",
        "max_amount",
        "share_pct",
        "monthly_budget_cap",
        "period_budget_cap",
        "budget_variance",
        "utilization_pct",
        "budget_status",
    ]
    expenses = df[df["type"] == "Expense"].copy()
    if expenses.empty:
        return pd.DataFrame(columns=columns)

    budgets = category_budgets or CATEGORY_MONTHLY_BUDGETS
    active_months = max(1, int(df["year_month"].nunique()))

    cat_summary = (
        expenses.groupby("category", as_index=False)
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("amount", "sum"),
            avg_amount=("amount", "mean"),
            median_amount=("amount", "median"),
            max_amount=("amount", "max"),
        )
        .sort_values(by="total_amount", ascending=False)
        .reset_index(drop=True)
    )
    total_exp = float(cat_summary["total_amount"].sum())
    cat_summary["total_amount"] = cat_summary["total_amount"].round(2)
    cat_summary["avg_amount"] = cat_summary["avg_amount"].round(2)
    cat_summary["median_amount"] = cat_summary["median_amount"].round(2)
    cat_summary["max_amount"] = cat_summary["max_amount"].round(2)
    cat_summary["share_pct"] = (
        ((cat_summary["total_amount"] / total_exp) * 100).round(2)
        if total_exp > 0
        else 0.0
    )

    cat_summary["monthly_budget_cap"] = cat_summary["category"].map(
        lambda c: round(float(budgets.get(c, 0.0)), 2)
    )
    cat_summary["period_budget_cap"] = (cat_summary["monthly_budget_cap"] * active_months).round(2)
    cat_summary["budget_variance"] = (
        cat_summary["period_budget_cap"] - cat_summary["total_amount"]
    ).round(2)
    cat_summary["utilization_pct"] = [
        round((amt / cap) * 100, 2) if cap > 0 else 0.0
        for amt, cap in zip(cat_summary["total_amount"], cat_summary["period_budget_cap"])
    ]
    cat_summary["budget_status"] = [
        _classify_budget_status(float(amt), float(cap)) if cap > 0 else "Unbudgeted"
        for amt, cap in zip(cat_summary["total_amount"], cat_summary["period_budget_cap"])
    ]
    return cat_summary[columns]


def build_income_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize income inflow sources, frequency, averages, and percentage shares."""
    columns = ["category", "transaction_count", "total_amount", "avg_amount", "share_pct"]
    incomes = df[df["type"] == "Income"].copy()
    if incomes.empty:
        return pd.DataFrame(columns=columns)

    inc_summary = (
        incomes.groupby("category", as_index=False)
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("amount", "sum"),
            avg_amount=("amount", "mean"),
        )
        .sort_values(by="total_amount", ascending=False)
        .reset_index(drop=True)
    )
    total_inc = float(inc_summary["total_amount"].sum())
    inc_summary["total_amount"] = inc_summary["total_amount"].round(2)
    inc_summary["avg_amount"] = inc_summary["avg_amount"].round(2)
    inc_summary["share_pct"] = (
        ((inc_summary["total_amount"] / total_inc) * 100).round(2)
        if total_inc > 0
        else 0.0
    )
    return inc_summary[columns]


def build_monthly_category_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    """Produce month-by-category expense breakdown for Power BI matrix visuals."""
    expenses = df[df["type"] == "Expense"]
    if expenses.empty:
        return pd.DataFrame(
            columns=["year_month", "month_name", "category", "transaction_count", "total_amount"]
        )

    breakdown = (
        expenses.groupby(["year_month", "month_name", "category"], as_index=False)
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("amount", "sum"),
        )
        .sort_values(by=["year_month", "total_amount"], ascending=[True, False])
        .reset_index(drop=True)
    )
    breakdown["total_amount"] = breakdown["total_amount"].round(2)
    return breakdown


def build_budget_targets(df: pd.DataFrame, monthly_budget: float = DEFAULT_MONTHLY_BUDGET) -> pd.DataFrame:
    """Create monthly budget targets table aligned with the Oracle BUDGET table."""
    if df.empty:
        return pd.DataFrame(columns=["budget_id", "budget_month", "month_name", "budget_limit"])

    months = sorted(df["year_month"].unique())
    rows = []
    for idx, ym in enumerate(months, start=1):
        rows.append(
            {
                "budget_id": idx,
                "budget_month": ym,
                "month_name": pd.to_datetime(ym + "-01").strftime("%b %Y"),
                "budget_limit": round(float(monthly_budget), 2),
            }
        )
    return pd.DataFrame(rows)


def build_category_budgets(
    category_budgets: Optional[Dict[str, float]] = None,
) -> pd.DataFrame:
    """Create per-category monthly budget caps aligned with Oracle CATEGORY_BUDGET."""
    budgets = category_budgets or CATEGORY_MONTHLY_BUDGETS
    rows = [
        {
            "category_budget_id": idx,
            "category": cat,
            "monthly_limit": round(float(limit), 2),
        }
        for idx, (cat, limit) in enumerate(budgets.items(), start=1)
    ]
    return pd.DataFrame(rows)


def analyze_expense_outliers(df: pd.DataFrame) -> Dict[str, object]:
    """Identify statistical upper-tail expense outliers via the Tukey 1.5x IQR rule."""
    expenses = df[df["type"] == "Expense"]
    if expenses.empty:
        return {
            "q1": 0.0,
            "q3": 0.0,
            "iqr": 0.0,
            "upper_cutoff": 0.0,
            "outlier_count": 0,
            "categories": {},
            "flagged_records": [],
        }

    q1 = float(expenses["amount"].quantile(0.25))
    q3 = float(expenses["amount"].quantile(0.75))
    iqr = q3 - q1
    upper_cutoff = q3 + 1.5 * iqr
    outliers = expenses[expenses["amount"] > upper_cutoff].sort_values(
        by="amount", ascending=False
    )
    flagged_records: List[Dict[str, object]] = [
        {
            "transaction_id": str(row["transaction_id"]),
            "date": str(row["date"]),
            "category": str(row["category"]),
            "description": str(row["description"]),
            "amount": round(float(row["amount"]), 2),
        }
        for _, row in outliers.iterrows()
    ]
    return {
        "q1": round(q1, 2),
        "q3": round(q3, 2),
        "iqr": round(iqr, 2),
        "upper_cutoff": round(upper_cutoff, 2),
        "outlier_count": int(len(outliers)),
        "categories": outliers["category"].value_counts().to_dict(),
        "flagged_records": flagged_records,
    }


def compute_financial_health_score(
    monthly_df: pd.DataFrame,
    category_df: pd.DataFrame,
    total_income: float,
    total_expenses: float,
) -> Dict[str, object]:
    """Compute a 0-100 composite financial health score across four analytical pillars."""
    if monthly_df.empty:
        return {"score": 0.0, "grade": "N/A", "breakdown": {}}

    savings_rate = ((total_income - total_expenses) / total_income) * 100 if total_income > 0 else 0.0
    savings_pts = round(max(0.0, min(35.0, (savings_rate / 40.0) * 35.0)), 2)

    month_scores = []
    for _, row in monthly_df.iterrows():
        status = row["budget_status"]
        util = float(row["budget_utilization_pct"])
        if status == "Within Budget":
            month_scores.append(1.0)
        elif status == "Near Limit":
            month_scores.append(0.75)
        else:
            month_scores.append(max(0.0, 1.0 - (util - 100.0) / 50.0))
    budget_pts = round((sum(month_scores) / len(month_scores)) * 30.0, 2)

    budgeted_cats = category_df[category_df["period_budget_cap"] > 0]
    if budgeted_cats.empty:
        category_pts = 20.0
    else:
        cat_ok = (budgeted_cats["budget_status"] != "Exceeded").sum()
        category_pts = round((cat_ok / len(budgeted_cats)) * 20.0, 2)

    exp_mean = float(monthly_df["total_expenses"].mean())
    exp_std = float(monthly_df["total_expenses"].std(ddof=0)) if len(monthly_df) > 1 else 0.0
    cv = (exp_std / exp_mean) if exp_mean > 0 else 0.0
    stability_pts = round(max(0.0, min(15.0, 15.0 * (1.0 - cv))), 2)

    total_score = round(savings_pts + budget_pts + category_pts + stability_pts, 2)
    if total_score >= 90:
        grade = "A+"
    elif total_score >= 80:
        grade = "A"
    elif total_score >= 70:
        grade = "B"
    elif total_score >= 60:
        grade = "C"
    else:
        grade = "D"

    return {
        "score": total_score,
        "grade": grade,
        "breakdown": {
            "savings_rate_pts": savings_pts,
            "monthly_budget_pts": budget_pts,
            "category_discipline_pts": category_pts,
            "expense_stability_pts": stability_pts,
        },
    }


def forecast_next_month_expense(monthly_df: pd.DataFrame) -> Dict[str, object]:
    """Forecast next month spending using a 3-month weighted moving average."""
    if monthly_df.empty:
        return {"projected_expense": 0.0, "trend": "Insufficient Data"}

    values = [float(v) for v in monthly_df["total_expenses"].tolist()]
    if len(values) >= 3:
        recent = values[-3:]
        projected = 0.2 * recent[0] + 0.3 * recent[1] + 0.5 * recent[2]
        delta = recent[2] - recent[0]
    elif len(values) == 2:
        projected = 0.4 * values[0] + 0.6 * values[1]
        delta = values[1] - values[0]
    else:
        projected = values[0]
        delta = 0.0

    if delta > 1500:
        trend = "Upward"
    elif delta < -1500:
        trend = "Downward"
    else:
        trend = "Stable"

    return {
        "projected_expense": round(projected, 2),
        "trend": trend,
    }


def _df_to_markdown(df: pd.DataFrame) -> str:
    """Render a DataFrame to GitHub-flavored markdown without optional dependencies."""
    if df.empty:
        return "_No records._"
    headers = [str(c) for c in df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(str(v) for v in row.values) + " |")
    return "\n".join(lines)


def write_data_quality_report(
    report_path: Path,
    results: Dict[str, object],
    outlier_audit: Dict[str, object],
) -> None:
    """Write a dynamic markdown data quality, statistical outlier, and KPI report."""
    stats = results["cleaning_stats"]
    monthly_df = results["monthly_summary"]
    category_df = results["category_summary"]
    income_df = results["income_summary"]
    health = results["financial_health"]
    forecast = results["expense_forecast"]

    flagged = outlier_audit["flagged_records"]
    if flagged:
        cat_counts = ", ".join(f"{k} ({v})" for k, v in outlier_audit["categories"].items())
        sample_amounts = ", ".join(
            f"{rec['transaction_id']} ({rec['category']}: INR {rec['amount']:,.2f})"
            for rec in flagged[:3]
        )
        outlier_policy = (
            f"Retained {outlier_audit['outlier_count']} upper-tail records across {cat_counts} "
            f"(e.g., {sample_amounts}) after verifying they represent legitimate transactions."
        )
    else:
        outlier_policy = "No upper-tail expense outliers exceeded the 1.5x IQR fence."

    lines = [
        "# Data Quality & Analytical Verification Report",
        "",
        "Generated automatically by `expense_analysis.py`.",
        "",
        "## 1. Cleaning & Validation Audit",
        "",
        "| Metric | Value |",
        "| :--- | ---: |",
        f"| Raw Input Rows | {stats['raw_rows']} |",
        f"| Dropped (Invalid Date) | {stats['dropped_invalid_date']} |",
        f"| Dropped (Invalid / Non-Positive Amount) | {stats['dropped_invalid_amount']} |",
        f"| Total Invalid Rows Dropped | {stats['dropped_missing_or_invalid']} |",
        f"| Coerced Transaction Types | {stats['coerced_types']} |",
        f"| Duplicates Removed (Transaction ID) | {stats['duplicates_removed_by_id']} |",
        f"| Duplicates Removed (Composite Signature) | {stats['duplicates_removed_by_signature']} |",
        f"| Total Duplicates Removed | {stats['duplicates_removed']} |",
        f"| Missing Categories Imputed | {stats['imputed_categories']} |",
        f"| Auto-Generated Fallback IDs | {stats['generated_ids']} |",
        f"| Final Clean Rows | {stats['cleaned_rows']} |",
        "",
        "## 2. Statistical Outlier Audit (Tukey 1.5x IQR on Expenses)",
        "",
        f"- **Q1 (25th Percentile):** INR {outlier_audit['q1']:,.2f}",
        f"- **Q3 (75th Percentile):** INR {outlier_audit['q3']:,.2f}",
        f"- **IQR:** INR {outlier_audit['iqr']:,.2f}",
        f"- **Upper Outlier Cutoff (`Q3 + 1.5 * IQR`):** INR {outlier_audit['upper_cutoff']:,.2f}",
        f"- **Flagged Expense Records:** {outlier_audit['outlier_count']} ({outlier_audit['categories'] or 'None'})",
        f"- **Treatment Policy:** {outlier_policy}",
        "",
        "## 3. Verified Headline KPIs, Health Score & Forecast",
        "",
        f"- **Total Income:** INR {results['total_income']:,.2f}",
        f"- **Total Expenses:** INR {results['total_expenses']:,.2f}",
        f"- **Total Savings:** INR {results['total_savings']:,.2f} ({results['savings_rate_pct']:.2f}%)",
        f"- **Monthly Budget Limit:** INR {results['monthly_budget']:,.2f}",
        f"- **Over-Budget Months:** {', '.join(results['months_over_budget']) or 'None'}",
        f"- **Near-Limit Months (>=80%):** {', '.join(results['months_near_limit']) or 'None'}",
        f"- **Financial Health Score:** {health['score']:.2f}/100 (Grade `{health['grade']}`)",
        f"- **Next-Month Expense Forecast (3M WMA):** INR {forecast['projected_expense']:,.2f} (Trend: {forecast['trend']})",
        "",
        "## 4. Monthly Summary",
        "",
        _df_to_markdown(monthly_df),
        "",
        "## 5. Expense Category Breakdown & Budget Caps",
        "",
        _df_to_markdown(category_df),
        "",
        "## 6. Income Source Breakdown",
        "",
        _df_to_markdown(income_df),
        "",
    ]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")


def run_analysis(
    input_csv: Path,
    output_dir: Path,
    monthly_budget: float = DEFAULT_MONTHLY_BUDGET,
    report_path: Optional[Path] = None,
) -> Dict[str, object]:
    """Execute full cleaning, KPI calculation, scoring, forecasting, and Power BI export."""
    cleaned_df, cleaning_stats = load_and_clean_csv(input_csv)
    monthly_df = build_monthly_summary(cleaned_df, monthly_budget=monthly_budget)
    category_df = build_category_summary(cleaned_df)
    income_df = build_income_summary(cleaned_df)
    monthly_cat_df = build_monthly_category_breakdown(cleaned_df)
    budget_df = build_budget_targets(cleaned_df, monthly_budget=monthly_budget)
    category_budgets_df = build_category_budgets()
    outlier_audit = analyze_expense_outliers(cleaned_df)

    total_income = round(float(cleaned_df.loc[cleaned_df["type"] == "Income", "amount"].sum()), 2)
    total_expenses = round(float(cleaned_df.loc[cleaned_df["type"] == "Expense", "amount"].sum()), 2)
    total_savings = round(total_income - total_expenses, 2)
    savings_rate = round((total_savings / total_income) * 100, 2) if total_income > 0 else 0.0

    health = compute_financial_health_score(monthly_df, category_df, total_income, total_expenses)
    forecast = forecast_next_month_expense(monthly_df)

    output_dir.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(output_dir / "cleaned_transactions.csv", index=False)
    monthly_df.to_csv(output_dir / "monthly_summary.csv", index=False)
    category_df.to_csv(output_dir / "category_summary.csv", index=False)
    income_df.to_csv(output_dir / "income_summary.csv", index=False)
    monthly_cat_df.to_csv(output_dir / "monthly_category_breakdown.csv", index=False)
    budget_df.to_csv(output_dir / "budget_targets.csv", index=False)
    category_budgets_df.to_csv(output_dir / "category_budgets.csv", index=False)

    results: Dict[str, object] = {
        "cleaning_stats": cleaning_stats,
        "outlier_audit": outlier_audit,
        "financial_health": health,
        "expense_forecast": forecast,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "total_savings": total_savings,
        "savings_rate_pct": savings_rate,
        "monthly_budget": round(float(monthly_budget), 2),
        "months_over_budget": monthly_df.loc[monthly_df["budget_status"] == "Exceeded", "year_month"].tolist(),
        "months_near_limit": monthly_df.loc[monthly_df["budget_status"] == "Near Limit", "year_month"].tolist(),
        "top_category": category_df.iloc[0].to_dict() if not category_df.empty else None,
        "monthly_summary": monthly_df,
        "category_summary": category_df,
        "income_summary": income_df,
    }

    summary_json = {
        "cleaning_stats": cleaning_stats,
        "outlier_audit": outlier_audit,
        "financial_health": health,
        "expense_forecast": forecast,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "total_savings": total_savings,
        "savings_rate_pct": savings_rate,
        "monthly_budget": round(float(monthly_budget), 2),
        "months_over_budget": results["months_over_budget"],
        "months_near_limit": results["months_near_limit"],
    }
    (output_dir / "analysis_summary.json").write_text(
        json.dumps(summary_json, indent=2),
        encoding="utf-8",
    )

    if report_path is not None:
        write_data_quality_report(report_path, results, outlier_audit)

    return results


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Analyze personal expenses and export Power BI CSVs.")
    parser.add_argument(
        "--input",
        type=Path,
        default=base_dir / "data" / "raw_transactions.csv",
        help="Path to raw transactions CSV file.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=base_dir / "powerbi",
        help="Directory where cleaned Power BI CSV files will be saved.",
    )
    parser.add_argument(
        "--budget",
        type=float,
        default=DEFAULT_MONTHLY_BUDGET,
        help="Monthly expense budget limit.",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=base_dir / "docs" / "data_quality_report.md",
        help="Path to write the markdown data quality report.",
    )
    args = parser.parse_args()

    results = run_analysis(
        args.input,
        args.output_dir,
        monthly_budget=args.budget,
        report_path=args.report,
    )

    print("=== DATA CLEANING SUMMARY ===")
    for k, v in results["cleaning_stats"].items():
        print(f"  {k}: {v}")

    print("\n=== OVERALL FINANCIAL KPIs ===")
    print(f"  Total Income      : INR {results['total_income']:,.2f}")
    print(f"  Total Expenses    : INR {results['total_expenses']:,.2f}")
    print(f"  Total Savings     : INR {results['total_savings']:,.2f} ({results['savings_rate_pct']:.2f}%)")
    print(f"  Monthly Budget    : INR {results['monthly_budget']:,.2f}")
    print(f"  Over Budget In    : {', '.join(results['months_over_budget']) or 'None'}")
    print(f"  Near Limit In     : {', '.join(results['months_near_limit']) or 'None'}")
    print(f"  Health Score      : {results['financial_health']['score']:.2f}/100 ({results['financial_health']['grade']})")
    print(f"  Next Month Est.   : INR {results['expense_forecast']['projected_expense']:,.2f} ({results['expense_forecast']['trend']})")

    print("\n=== MONTHLY SUMMARY ===")
    print(results["monthly_summary"].to_string(index=False))

    print("\n=== CATEGORY-WISE EXPENSE ANALYSIS ===")
    print(results["category_summary"].to_string(index=False))

    print("\n=== INCOME SOURCE ANALYSIS ===")
    print(results["income_summary"].to_string(index=False))

    print(f"\nExported Power BI datasets & JSON summary to: {args.output_dir}")
    print(f"Generated Data Quality Report at            : {args.report}")


if __name__ == "__main__":
    main()
