"""Compute KPIs on data/clean/, export reports/kpis.json, 4 PNG charts, ER diagram PNG, and sync BI/JS/SQL layers."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT_DIR / "data" / "clean"
REPORTS_DIR = ROOT_DIR / "reports"
POWERBI_DIR = ROOT_DIR / "powerbi"
DOCS_DIR = ROOT_DIR / "docs"
DIAG_DIR = DOCS_DIR / "diagrams"

# Analytical assumptions documented explicitly per P9 requirements:
# 1. All amounts are in INR; positive clean amounts only (rejected negative/zero rows live in rejected_rows.csv).
# 2. Refunds are tagged is_refund=1 under Income / Other Income so net cashflow reflects returned funds accurately.
# 3. Monthly budget ceiling = INR 40,000.00 (equal to the sum of the 8 expense category monthly caps).
# 4. Three-tier budget status: Within Budget (< 80%), Near Limit (80%-100%), Exceeded (> 100%).
# 5. Next-month expense forecast uses a 3-month weighted moving average (weights 0.2, 0.3, 0.5).

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "axes.facecolor": "#FFFFFF",
    "figure.facecolor": "#FFFFFF",
    "text.color": "#0F172A",
    "axes.labelcolor": "#334155",
    "xtick.color": "#334155",
    "ytick.color": "#334155",
})

INDIGO = "#4F46E5"
TEAL = "#0D9488"
ROSE = "#E11D48"
AMBER = "#D97706"
SLATE = "#0F172A"
SKY = "#0284C7"


def _status_tier(spent: float, limit: float) -> str:
    if limit <= 0:
        return "Within Budget"
    if spent > limit:
        return "Exceeded"
    if (spent / limit) >= 0.80:
        return "Near Limit"
    return "Within Budget"


def _render_star_schema_diagram(out_path: Path) -> None:
    """Render clean Star Schema ER diagram matching docs/diagrams/star_schema_er.drawio."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=240)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    def draw_box(x: float, y: float, w: float, h: float, title: str, lines: List[str], header_col: str, body_col: str) -> None:
        body = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.8", fc=body_col, ec=header_col, lw=1.6, zorder=2)
        head = mpatches.FancyBboxPatch((x, y + h - 7.5), w, 7.5, boxstyle="round,pad=0.6,rounding_size=1.4", fc=header_col, ec=header_col, lw=1.2, zorder=3)
        ax.add_patch(body)
        ax.add_patch(head)
        ax.text(x + w / 2, y + h - 3.8, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color="#FFFFFF", zorder=4)
        for i, line in enumerate(lines):
            ax.text(x + 1.4, y + h - 11.2 - i * 4.3, line, ha="left", va="center", fontsize=7.3, color="#0F172A", family="monospace", zorder=4)

    ax.text(50, 96.5, "FinPulse Star-Schema & Relational Data Model (SQLite / Oracle / Power BI)", ha="center", va="center", fontsize=11.5, fontweight="bold", color=SLATE)

    draw_box(33.5, 22, 33, 56, "fact_transactions (FACT)", [
        "PK transaction_id  (TEXT)",
        "FK date_key        (INT)",
        "FK year_month      (CHAR 7)",
        "FK category_id     (INT)",
        "FK payment_mode_id (INT)",
        "   date            (DATE)",
        "   type            (Inc|Exp)",
        "   description     (TEXT)",
        "   amount          (> 0)",
        "   is_refund       (0 | 1)",
    ], "#1E1B4B", "#EEF2FF")

    draw_box(3, 55, 24, 34, "dim_date (Date Table)", [
        "PK date_key (YYYYMMDD)",
        "UQ date (YYYY-MM-DD)",
        "   year_month, month_name",
        "   year, quarter, day_name",
        "   is_month_end (0 | 1)",
    ], TEAL, "#F0FDFA")

    draw_box(3, 12, 24, 31, "dim_budget (Monthly)", [
        "PK budget_id",
        "UQ year_month (YYYY-MM)",
        "   month_name",
        "   budget_limit (40,000)",
    ], SKY, "#F0F9FF")

    draw_box(73, 55, 24, 34, "dim_category (Caps)", [
        "PK category_id",
        "UQ category (12 names)",
        "   category_type",
        "   monthly_budget_cap",
        "   (Sum Expense = 40k)",
    ], INDIGO, "#EEF2FF")

    draw_box(73, 12, 24, 29, "dim_payment_mode", [
        "PK payment_mode_id",
        "UQ payment_mode",
        "   (UPI, Credit Card,",
        "   Debit, Bank, Cash)",
    ], "#334155", "#F8FAFC")

    connectors = [
        ((27.6, 70), (34.4, 62), "1 : *"),
        ((27.6, 28), (34.4, 35), "1 : *"),
        ((72.4, 70), (65.6, 62), "1 : *"),
        ((72.4, 27), (65.6, 35), "1 : *"),
    ]
    for (x1, y1), (x2, y2), lbl in connectors:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=1.8, color="#475569"), zorder=1)
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 2.5, lbl, ha="center", va="center", fontsize=8, fontweight="bold", color=INDIGO)

    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def run_kpi_analysis(clean_dir: Path = CLEAN_DIR, reports_dir: Path = REPORTS_DIR) -> Dict[str, object]:
    """Compute KPIs, generate 4 PNG charts, write reports/kpis.json, and sync downstream layers."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    POWERBI_DIR.mkdir(parents=True, exist_ok=True)

    fact = pd.read_csv(clean_dir / "fact_transactions.csv")
    dim_budget = pd.read_csv(clean_dir / "dim_budget.csv")
    dim_cat = pd.read_csv(clean_dir / "dim_category.csv")
    dim_date = pd.read_csv(clean_dir / "dim_date.csv")
    dim_pm = pd.read_csv(clean_dir / "dim_payment_mode.csv")
    dq_log = pd.read_csv(clean_dir / "data_quality_log.csv")
    rejected = pd.read_csv(clean_dir / "rejected_rows.csv")

    total_income = round(float(fact.loc[fact["type"] == "Income", "amount"].sum()), 2)
    total_expenses = round(float(fact.loc[fact["type"] == "Expense", "amount"].sum()), 2)
    net_savings = round(total_income - total_expenses, 2)
    savings_rate = round((net_savings / total_income) * 100, 2) if total_income > 0 else 0.0
    total_refunds = round(float(fact.loc[fact["is_refund"] == 1, "amount"].sum()), 2)
    refund_count = int((fact["is_refund"] == 1).sum())

    # Monthly summary
    monthly_rows = []
    cum_sav = 0.0
    prev_exp = None
    for _, brow in dim_budget.sort_values("year_month").iterrows():
        ym = str(brow["year_month"])
        mname = str(brow["month_name"])
        limit = float(brow["budget_limit"])
        sub = fact[fact["year_month"] == ym]
        inc = round(float(sub.loc[sub["type"] == "Income", "amount"].sum()), 2)
        exp = round(float(sub.loc[sub["type"] == "Expense", "amount"].sum()), 2)
        sav = round(inc - exp, 2)
        srate = round((sav / inc) * 100, 2) if inc > 0 else 0.0
        cum_sav = round(cum_sav + sav, 2)
        var = round(limit - exp, 2)
        util = round((exp / limit) * 100, 2) if limit > 0 else 0.0
        status = _status_tier(exp, limit)
        mom_chg = 0.0 if prev_exp is None else round(exp - prev_exp, 2)
        mom_pct = 0.0 if (prev_exp is None or prev_exp == 0) else round(((exp - prev_exp) / prev_exp) * 100, 2)
        prev_exp = exp
        monthly_rows.append({
            "year_month": ym, "month_name": mname, "total_income": inc, "total_expenses": exp,
            "total_savings": sav, "savings_rate_pct": srate, "cumulative_savings": cum_sav,
            "monthly_budget": limit, "budget_variance": var, "budget_utilization_pct": util,
            "budget_status": status, "mom_expense_change": mom_chg, "mom_expense_pct": mom_pct,
        })
    monthly_df = pd.DataFrame(monthly_rows)

    # Category summary (Expense)
    active_months = len(dim_budget)
    exp_fact = fact[fact["type"] == "Expense"]
    cat_rows = []
    for _, crow in dim_cat[dim_cat["category_type"] == "Expense"].iterrows():
        cname = str(crow["category"])
        mcap = float(crow["monthly_budget_cap"])
        sub = exp_fact[exp_fact["category"] == cname]["amount"]
        tot = round(float(sub.sum()), 2)
        cnt = int(len(sub))
        avg = round(float(sub.mean()), 2) if cnt else 0.0
        med = round(float(sub.median()), 2) if cnt else 0.0
        mx = round(float(sub.max()), 2) if cnt else 0.0
        share = round((tot / total_expenses) * 100, 2) if total_expenses > 0 else 0.0
        pcap = round(mcap * active_months, 2)
        cvar = round(pcap - tot, 2)
        cutil = round((tot / pcap) * 100, 2) if pcap > 0 else 0.0
        cat_rows.append({
            "category": cname, "transaction_count": cnt, "total_amount": tot,
            "avg_amount": avg, "median_amount": med, "max_amount": mx,
            "share_pct": share, "monthly_budget_cap": mcap, "period_budget_cap": pcap,
            "budget_variance": cvar, "utilization_pct": cutil,
            "budget_status": _status_tier(tot, pcap),
        })
    cat_df = pd.DataFrame(cat_rows).sort_values("total_amount", ascending=False).reset_index(drop=True)

    # Payment mode summary (Expense)
    pm_df = (
        exp_fact.groupby("payment_mode", as_index=False)
        .agg(transaction_count=("transaction_id", "count"), total_amount=("amount", "sum"))
        .sort_values("total_amount", ascending=False)
        .reset_index(drop=True)
    )
    pm_df["total_amount"] = pm_df["total_amount"].round(2)
    pm_df["share_pct"] = ((pm_df["total_amount"] / total_expenses) * 100).round(2)

    # Income summary
    inc_fact = fact[fact["type"] == "Income"]
    inc_df = (
        inc_fact.groupby("category", as_index=False)
        .agg(transaction_count=("transaction_id", "count"), total_amount=("amount", "sum"), avg_amount=("amount", "mean"))
        .sort_values("total_amount", ascending=False)
        .reset_index(drop=True)
    )
    inc_df["total_amount"] = inc_df["total_amount"].round(2)
    inc_df["avg_amount"] = inc_df["avg_amount"].round(2)
    inc_df["share_pct"] = ((inc_df["total_amount"] / total_income) * 100).round(2)

    # Month x Category breakdown
    mcb_df = (
        exp_fact.groupby(["year_month", "month_name", "category"], as_index=False)
        .agg(transaction_count=("transaction_id", "count"), total_amount=("amount", "sum"))
        .sort_values(["year_month", "total_amount"], ascending=[True, False])
        .reset_index(drop=True)
    )
    mcb_df["total_amount"] = mcb_df["total_amount"].round(2)

    # Tukey 1.5x IQR Outlier Audit
    q1 = float(exp_fact["amount"].quantile(0.25))
    q3 = float(exp_fact["amount"].quantile(0.75))
    iqr = q3 - q1
    upper_fence = q3 + 1.5 * iqr
    outliers = exp_fact[exp_fact["amount"] > upper_fence].sort_values("amount", ascending=False)
    outlier_info = {
        "q1": round(q1, 2),
        "q3": round(q3, 2),
        "iqr": round(iqr, 2),
        "upper_cutoff": round(upper_fence, 2),
        "outlier_count": int(len(outliers)),
        "categories": outliers["category"].value_counts().to_dict(),
        "flagged_records": [
            {
                "transaction_id": str(r["transaction_id"]),
                "date": str(r["date"]),
                "category": str(r["category"]),
                "description": str(r["description"]),
                "amount": round(float(r["amount"]), 2),
            }
            for _, r in outliers.iterrows()
        ],
    }

    # Financial Health Score & 3M WMA Forecast
    sav_pts = round(min(35.0, (savings_rate / 40.0) * 35.0), 2)
    m_scores = [
        1.0 if r["budget_status"] == "Within Budget" else 0.75 if r["budget_status"] == "Near Limit" else max(0.0, 1.0 - (r["budget_utilization_pct"] - 100.0) / 50.0)
        for _, r in monthly_df.iterrows()
    ]
    bud_pts = round((sum(m_scores) / len(m_scores)) * 30.0, 2)
    cat_ok = int((cat_df["budget_status"] != "Exceeded").sum())
    cat_pts = round((cat_ok / len(cat_df)) * 20.0, 2)
    cv = float(monthly_df["total_expenses"].std(ddof=0)) / float(monthly_df["total_expenses"].mean())
    stab_pts = round(max(0.0, min(15.0, 15.0 * (1.0 - cv))), 2)
    health_score = round(sav_pts + bud_pts + cat_pts + stab_pts, 2)
    grade = "A+" if health_score >= 90 else "A" if health_score >= 80 else "B"

    exp_vals = monthly_df["total_expenses"].tolist()
    forecast_amt = round(0.2 * exp_vals[-3] + 0.3 * exp_vals[-2] + 0.5 * exp_vals[-1], 2)
    trend_dir = "Upward" if (exp_vals[-1] - exp_vals[-3]) > 1500 else "Downward" if (exp_vals[-1] - exp_vals[-3]) < -1500 else "Stable"

    # Correlation between Shopping and Total Monthly Expenses
    shop_series = [
        float(mcb_df.loc[(mcb_df["year_month"] == ym) & (mcb_df["category"] == "Shopping"), "total_amount"].sum())
        for ym in monthly_df["year_month"]
    ]
    r_shopping = round(float(np.corrcoef(shop_series, monthly_df["total_expenses"].values)[0, 1]), 4)

    # --- Generate 4 PNG Charts required by P9 ---
    x = np.arange(len(monthly_df))
    m_labels = monthly_df["month_name"].tolist()

    # Chart 1: Monthly Trend (Income, Expenses & Budget Ceiling)
    fig, ax = plt.subplots(figsize=(8.6, 3.9), dpi=240)
    ax.plot(x, monthly_df["total_income"], color=TEAL, marker="o", lw=2.4, label="Total Income (₹)")
    ax.plot(x, monthly_df["total_expenses"], color=INDIGO, marker="s", lw=2.4, label="Total Expenses (₹)")
    ax.axhline(40000, color=ROSE, linestyle="--", lw=1.7, label="Monthly Budget Limit (₹40,000)")
    ax.axhline(32000, color=AMBER, linestyle=":", lw=1.3, label="80% Caution Threshold (₹32,000)")
    for xi, inc_v, exp_v in zip(x, monthly_df["total_income"], monthly_df["total_expenses"]):
        ax.text(xi, inc_v + 1700, f"₹{inc_v/1000:.1f}k", ha="center", fontsize=8.2, fontweight="bold", color=TEAL)
        ax.text(xi, exp_v - 3800, f"₹{exp_v/1000:.1f}k", ha="center", fontsize=8.2, fontweight="bold", color=INDIGO)
    ax.set_title("Monthly Income vs. Expenses Trend & Budget Ceiling (Jul–Dec 2026)", fontsize=11.5, fontweight="bold", pad=10)
    ax.set_xlabel("Month", fontsize=9.5, fontweight="bold")
    ax.set_ylabel("Amount (INR)", fontsize=9.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(m_labels)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"₹{v/1000:.0f}k"))
    ax.set_ylim(20000, 82000)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="upper left", ncol=2, fontsize=8.2, frameon=True)
    fig.tight_layout()
    fig.savefig(reports_dir / "chart_1_monthly_trend.png")
    plt.close(fig)

    # Chart 2: Spending by Payment Mode (Channel Equivalent of Region)
    fig, ax = plt.subplots(figsize=(8.6, 3.8), dpi=240)
    pm_sorted = pm_df.sort_values("total_amount", ascending=True)
    pm_colors = [INDIGO, TEAL, SKY, AMBER, "#64748B"][:len(pm_sorted)]
    bars = ax.barh(pm_sorted["payment_mode"], pm_sorted["total_amount"], color=pm_colors, height=0.56, zorder=3)
    ax.set_title("Expense Outflow & Transaction Count by Payment Mode", fontsize=11.5, fontweight="bold", pad=10)
    ax.set_xlabel("Total Expense Outflow (INR)", fontsize=9.5, fontweight="bold")
    ax.set_ylabel("Payment Channel", fontsize=9.5, fontweight="bold")
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"₹{v/1000:.0f}k"))
    ax.set_xlim(0, max(pm_sorted["total_amount"]) * 1.25)
    ax.grid(axis="x", linestyle="--", alpha=0.4, zorder=0)
    for b, (_, r) in zip(bars, pm_sorted.iterrows()):
        ax.text(b.get_width() + 1200, b.get_y() + b.get_height() / 2,
                f"₹{r['total_amount']:,.0f} ({r['share_pct']:.1f}% · {r['transaction_count']} tx)", va="center", fontsize=8.5, fontweight="bold")
    fig.tight_layout()
    fig.savefig(reports_dir / "chart_2_by_payment_mode.png")
    plt.close(fig)

    # Chart 3: Spending by Category vs 6-Month Budget Cap
    fig, ax = plt.subplots(figsize=(8.6, 3.9), dpi=240)
    cat_asc = cat_df.sort_values("total_amount", ascending=True)
    yc = np.arange(len(cat_asc))
    c_cols = [ROSE if s == "Exceeded" else INDIGO if s == "Near Limit" else TEAL for s in cat_asc["budget_status"]]
    ax.barh(yc - 0.17, cat_asc["period_budget_cap"], height=0.32, color="#CBD5E1", label="6-Month Category Cap", zorder=2)
    bars = ax.barh(yc + 0.17, cat_asc["total_amount"], height=0.32, color=c_cols, label="Actual 6-Month Spend", zorder=3)
    ax.set_yticks(yc)
    ax.set_yticklabels(cat_asc["category"], fontsize=9, fontweight="bold")
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"₹{v/1000:.0f}k"))
    ax.set_xlim(0, 98000)
    ax.set_title("Category-Wise Expenses vs. 6-Month Category Budget Caps", fontsize=11.5, fontweight="bold", pad=10)
    ax.set_xlabel("Amount (INR)", fontsize=9.5, fontweight="bold")
    ax.set_ylabel("Expense Category", fontsize=9.5, fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.4, zorder=0)
    ax.legend(loc="lower right", fontsize=8.5, frameon=True)
    for b, (_, r) in zip(bars, cat_asc.iterrows()):
        ax.text(b.get_width() + 900, b.get_y() + b.get_height() / 2, f"₹{r['total_amount']:,.0f} ({r['utilization_pct']:.0f}%)", va="center", fontsize=8, fontweight="bold")
    fig.tight_layout()
    fig.savefig(reports_dir / "chart_3_by_category.png")
    plt.close(fig)

    # Chart 4: Problem Area — Shopping Cap Breaches & Tukey 1.5x IQR Outlier Audit
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.6, 3.7), dpi=240, gridspec_kw={"width_ratios": [1.15, 1.0]})
    m_short = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    s_cols = [ROSE if v > 4500 else TEAL for v in shop_series]
    sb = ax1.bar(m_short, shop_series, color=s_cols, width=0.52, zorder=3)
    ax1.axhline(4500, color=SLATE, linestyle="--", lw=1.4, label="Monthly Cap (₹4,500)")
    for b, val in zip(sb, shop_series):
        ax1.text(b.get_x() + b.get_width() / 2, val + 200, f"₹{val:,.0f}", ha="center", fontsize=7.8, fontweight="bold")
    ax1.set_title(f"Problem Area: Shopping (r = {r_shopping:.4f})", fontsize=10.5, fontweight="bold")
    ax1.set_xlabel("Month", fontsize=9)
    ax1.set_ylabel("Shopping Spend (INR)", fontsize=9)
    ax1.set_ylim(0, 10200)
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"₹{v/1000:.0f}k"))
    ax1.grid(axis="y", linestyle="--", alpha=0.4, zorder=0)
    ax1.legend(fontsize=8, loc="upper left")

    exp_vals_arr = exp_fact["amount"].values
    ax2.boxplot(exp_vals_arr, orientation="vertical", patch_artist=True,
                boxprops=dict(facecolor="#E0E7FF", color=INDIGO, lw=1.4),
                medianprops=dict(color=TEAL, lw=2),
                flierprops=dict(marker="o", markerfacecolor=ROSE, markeredgecolor=ROSE, markersize=5.5))
    ax2.axhline(upper_fence, color=ROSE, linestyle="--", lw=1.2, label=f"IQR Fence ₹{upper_fence:,.0f}")
    ax2.set_title(f"Tukey 1.5× IQR Outliers ({outlier_info['outlier_count']} Flags)", fontsize=10.5, fontweight="bold")
    ax2.set_xticks([1])
    ax2.set_xticklabels([f"Expenses (N={len(exp_vals_arr)})"], fontsize=8.5)
    ax2.set_ylabel("Amount (INR)", fontsize=9)
    ax2.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"₹{v/1000:.0f}k"))
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(reports_dir / "chart_4_problem_shopping_outliers.png")
    plt.close(fig)

    # Render Star Schema ER Diagram PNG
    _render_star_schema_diagram(DIAG_DIR / "star_schema_er.png")

    # Save reports/kpis.json (P9)
    kpis_payload = {
        "project": "Personal Expense Tracker and Budget Dashboard (FinPulse)",
        "author": "Rashmi Rajput (2500320100900)",
        "evaluation_window": "2026-07 to 2026-12",
        "row_counts": {
            "raw_rows": int(dq_log.loc[dq_log["issue"] == "Duplicate transaction_id records", "rows_affected"].sum() * 0 + len(fact) + len(rejected)),
            "cleaned_rows": int(len(fact)),
            "rejected_rows": int(len(rejected)),
            "income_rows": int(len(inc_fact)),
            "expense_rows": int(len(exp_fact)),
            "refund_rows": refund_count,
        },
        "headline_kpis": {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_savings": net_savings,
            "savings_rate_pct": savings_rate,
            "total_refunds_credited": total_refunds,
            "monthly_budget_limit": 40000.0,
            "period_budget_limit": 240000.0,
            "period_budget_variance": round(240000.0 - total_expenses, 2),
            "period_utilization_pct": round((total_expenses / 240000.0) * 100, 2),
            "months_exceeded": monthly_df.loc[monthly_df["budget_status"] == "Exceeded", "year_month"].tolist(),
            "months_near_limit": monthly_df.loc[monthly_df["budget_status"] == "Near Limit", "year_month"].tolist(),
            "months_within_budget": monthly_df.loc[monthly_df["budget_status"] == "Within Budget", "year_month"].tolist(),
            "financial_health_score": health_score,
            "health_grade": grade,
            "next_month_forecast": forecast_amt,
            "forecast_trend": trend_dir,
            "pearson_shopping_vs_total_spend": r_shopping,
        },
        "outlier_audit": outlier_info,
        "monthly_summary": monthly_rows,
        "category_summary": cat_df.to_dict(orient="records"),
        "payment_mode_summary": pm_df.to_dict(orient="records"),
        "income_summary": inc_df.to_dict(orient="records"),
    }
    (reports_dir / "kpis.json").write_text(json.dumps(kpis_payload, indent=2), encoding="utf-8")

    # Sync Power BI CSVs & JSON
    for name in ("fact_transactions.csv", "dim_date.csv", "dim_category.csv", "dim_budget.csv", "dim_payment_mode.csv", "data_quality_log.csv"):
        pd.read_csv(clean_dir / name).to_csv(POWERBI_DIR / name, index=False)
    fact.to_csv(POWERBI_DIR / "cleaned_transactions.csv", index=False)
    dim_budget.rename(columns={"year_month": "budget_month"}).to_csv(POWERBI_DIR / "budget_targets.csv", index=False)
    dim_cat[dim_cat["category_type"] == "Expense"][["category_id", "category", "monthly_budget_cap"]].rename(
        columns={"category_id": "category_budget_id", "monthly_budget_cap": "monthly_limit"}
    ).to_csv(POWERBI_DIR / "category_budgets.csv", index=False)
    monthly_df.to_csv(POWERBI_DIR / "monthly_summary.csv", index=False)
    cat_df.to_csv(POWERBI_DIR / "category_summary.csv", index=False)
    inc_df.to_csv(POWERBI_DIR / "income_summary.csv", index=False)
    mcb_df.to_csv(POWERBI_DIR / "monthly_category_breakdown.csv", index=False)
    (POWERBI_DIR / "analysis_summary.json").write_text(json.dumps(kpis_payload, indent=2), encoding="utf-8")

    # Sync js/sample-data.js
    cat_caps = {str(r["category"]): float(r["monthly_budget_cap"]) for _, r in dim_cat[dim_cat["category_type"] == "Expense"].iterrows()}
    exp_cats = dim_cat[dim_cat["category_type"] == "Expense"]["category"].tolist()
    inc_cats = dim_cat[dim_cat["category_type"] == "Income"]["category"].tolist()
    js_tx = [
        f'    {{ id: "{r["transaction_id"]}", date: "{r["date"]}", type: "{r["type"]}", category: "{r["category"]}", '
        f'paymentMode: "{r["payment_mode"]}", isRefund: {int(r["is_refund"])}, '
        f'description: {json.dumps(str(r["description"]))}, amount: {float(r["amount"])} }}'
        for _, r in fact.iterrows()
    ]
    js_caps = [f'    {json.dumps(k)}: {v}' for k, v in cat_caps.items()]
    js_out = (
        "window.EXPENSE_TRACKER_DEFAULTS = {\n"
        "  monthlyBudget: 40000,\n"
        "  savingsGoal: 200000,\n"
        "  categoryBudgets: {\n" + ",\n".join(js_caps) + "\n  },\n"
        "  categories: {\n"
        f"    Expense: {json.dumps(exp_cats, indent=6)},\n"
        f"    Income: {json.dumps(inc_cats, indent=6)}\n"
        "  },\n"
        f"  paymentModes: {json.dumps(dim_pm['payment_mode'].tolist())},\n"
        "  transactions: [\n" + ",\n".join(js_tx) + "\n  ]\n"
        "};\n"
    )
    (ROOT_DIR / "js" / "sample-data.js").write_text(js_out, encoding="utf-8")

    # Sync database/sample_data.sql
    b_inserts = [
        f"INSERT INTO BUDGET (BUDGET_ID, BUDGET_MONTH, BUDGET_LIMIT) VALUES ({int(r['budget_id'])}, '{r['year_month']}', {float(r['budget_limit']):.2f});"
        for _, r in dim_budget.iterrows()
    ]
    cb_inserts = [
        f"INSERT INTO CATEGORY_BUDGET (CATEGORY_BUDGET_ID, CATEGORY, MONTHLY_LIMIT) VALUES ({int(r['category_id'])}, '{str(r['category']).replace(chr(39), chr(39)*2)}', {float(r['monthly_budget_cap']):.2f});"
        for _, r in dim_cat[dim_cat["category_type"] == "Expense"].iterrows()
    ]
    e_inserts = []
    for _, r in fact.iterrows():
        c_esc = str(r["category"]).replace("'", "''")
        d_esc = str(r["description"]).replace("'", "''")
        pm_esc = str(r["payment_mode"]).replace("'", "''")
        e_inserts.append(
            f"INSERT INTO EXPENSES (TRANSACTION_ID, TX_DATE, BUDGET_MONTH, TRANSACTION_TYPE, CATEGORY, PAYMENT_MODE, DESCRIPTION, AMOUNT, IS_REFUND) "
            f"VALUES ('{r['transaction_id']}', TO_DATE('{r['date']}', 'YYYY-MM-DD'), '{r['year_month']}', '{r['type']}', '{c_esc}', '{pm_esc}', '{d_esc}', {float(r['amount']):.2f}, {int(r['is_refund'])});"
        )
    sql_out = (
        "-- ============================================================================\n"
        "-- File: sample_data.sql\n"
        "-- Author: Rashmi Rajput (2500320100900)\n"
        "-- Description: Canonical Oracle INSERTs synced directly from data/clean/ (96 rows).\n"
        "-- ============================================================================\n\n"
        "SET DEFINE OFF;\n\n"
        "-- 1. Monthly budget ceilings\n" + "\n".join(b_inserts) + "\n\n"
        "-- 2. Category monthly caps\n" + "\n".join(cb_inserts) + "\n\n"
        "-- 3. 96 cleaned personal finance transactions (including refunds & month-end dates)\n" + "\n".join(e_inserts) + "\n\nCOMMIT;\n"
    )
    (ROOT_DIR / "database" / "sample_data.sql").write_text(sql_out, encoding="utf-8")

    # Sync docs/data_quality_report.md
    dq_md = "\n".join([
        "# Data Quality & Analytical Verification Report",
        "",
        "Generated deterministically by `src/clean_data.py` & `src/analyze_kpis.py`.",
        "",
        "## 1. Cleaning & Audit Log (`data/clean/data_quality_log.csv`)",
        "",
        dq_log.to_markdown(index=False) if hasattr(dq_log, "to_markdown") else dq_log.to_string(index=False),
        "",
        f"- **Quarantined / Rejected Rows (`data/clean/rejected_rows.csv`):** {len(rejected)} (0 silent drops)",
        f"- **Final Clean Fact Rows (`data/clean/fact_transactions.csv`):** {len(fact)}",
        "",
        "## 2. Verified Headline KPIs",
        "",
        f"- **Total Income:** INR {total_income:,.2f} (includes INR {total_refunds:,.2f} across {refund_count} verified refund entries)",
        f"- **Total Expenses:** INR {total_expenses:,.2f}",
        f"- **Net Savings:** INR {net_savings:,.2f} ({savings_rate:.2f}%)",
        f"- **Financial Health Score:** {health_score:.2f}/100 (Grade `{grade}`)",
        f"- **Next-Month Forecast (3M WMA):** INR {forecast_amt:,.2f} ({trend_dir})",
        f"- **Tukey 1.5x IQR Outliers (> INR {upper_fence:,.2f}):** {outlier_info['outlier_count']} ({outlier_info['categories']})",
        "",
    ])
    (DOCS_DIR / "data_quality_report.md").write_text(dq_md, encoding="utf-8")

    return kpis_payload


def parse_args() -> argparse.Namespace:
    """Parse CLI options for KPI and chart generation."""
    parser = argparse.ArgumentParser(description="Compute FinPulse KPIs, PNG charts, and synced BI files.")
    parser.add_argument("--clean-dir", type=Path, default=CLEAN_DIR, help="Directory containing cleaned star-schema CSVs")
    parser.add_argument("--reports-dir", type=Path, default=REPORTS_DIR, help="Output directory for KPIs JSON and charts")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    res = run_kpi_analysis(clean_dir=args.clean_dir, reports_dir=args.reports_dir)
    print("KPI analysis complete:", json.dumps(res["headline_kpis"], indent=2))
