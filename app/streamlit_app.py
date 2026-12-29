"""FinPulse — Streamlit Interactive Expense & Budget Dashboard (P11)."""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = ROOT_DIR / "data" / "clean"
FACT_PATH = CLEAN_DIR / "fact_transactions.csv"

st.set_page_config(
    page_title="FinPulse | Personal Expense Tracker",
    page_icon="₹",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_clean_data():
    """Load fact_transactions and dimension tables from data/clean/."""
    fact = pd.read_csv(FACT_PATH)
    dim_budget = pd.read_csv(CLEAN_DIR / "dim_budget.csv")
    dim_cat = pd.read_csv(CLEAN_DIR / "dim_category.csv")
    dim_date = pd.read_csv(CLEAN_DIR / "dim_date.csv")
    fact = fact.merge(dim_date[["date_key", "is_month_end", "day_name"]], on="date_key", how="left")
    return fact, dim_budget, dim_cat


def fmt_inr(val: float) -> str:
    sign = "-" if val < 0 else ""
    return f"{sign}INR {abs(val):,.2f}"


def main() -> None:
    fact, dim_budget, dim_cat = load_clean_data()

    st.title("FinPulse — Personal Expense Tracker & Budget Intelligence")
    st.markdown(
        "Interactive executive view synchronized with the audited Python ETL pipeline (`data/clean/fact_transactions.csv`)."
    )

    # Sidebar Filters (P11)
    st.sidebar.header("Dashboard Filters")
    all_months = sorted(fact["year_month"].unique().tolist())
    sel_months = st.sidebar.multiselect("Month (YYYY-MM)", options=all_months, default=all_months)

    all_types = sorted(fact["type"].unique().tolist())
    sel_types = st.sidebar.multiselect("Transaction Type", options=all_types, default=all_types)

    all_cats = sorted(fact["category"].unique().tolist())
    sel_cats = st.sidebar.multiselect("Category", options=all_cats, default=all_cats)

    all_modes = sorted(fact["payment_mode"].unique().tolist())
    sel_modes = st.sidebar.multiselect("Payment Mode", options=all_modes, default=all_modes)

    refund_opt = st.sidebar.radio("Refund Filter", ["All Records", "Refunds Only (is_refund=1)", "Exclude Refunds"], index=0)

    filtered = fact[
        fact["year_month"].isin(sel_months)
        & fact["type"].isin(sel_types)
        & fact["category"].isin(sel_cats)
        & fact["payment_mode"].isin(sel_modes)
    ].copy()

    if refund_opt == "Refunds Only (is_refund=1)":
        filtered = filtered[filtered["is_refund"] == 1]
    elif refund_opt == "Exclude Refunds":
        filtered = filtered[filtered["is_refund"] == 0]

    # 4 KPI Tiles (P11)
    total_income = float(filtered.loc[filtered["type"] == "Income", "amount"].sum())
    total_expenses = float(filtered.loc[filtered["type"] == "Expense", "amount"].sum())
    net_savings = total_income - total_expenses
    savings_rate = (net_savings / total_income * 100) if total_income > 0 else 0.0

    active_months = max(len(sel_months), 1) if sel_months else 1
    budget_map = dim_budget.set_index("year_month")["budget_limit"].to_dict()
    period_budget = sum(float(budget_map.get(m, 40000.0)) for m in sel_months) if sel_months else 0.0
    util_pct = (total_expenses / period_budget * 100) if period_budget > 0 else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Income", fmt_inr(total_income), f"{int((filtered['type'] == 'Income').sum())} inflows")
    k2.metric("Total Expenses", fmt_inr(total_expenses), f"{int((filtered['type'] == 'Expense').sum())} outflows")
    k3.metric("Net Savings", fmt_inr(net_savings), f"{savings_rate:.2f}% rate")
    k4.metric("Budget Utilization", f"{util_pct:.2f}%", f"Ceiling: INR {period_budget:,.0f}")

    if filtered.empty:
        st.warning("No transactions match the selected sidebar filters. Adjust filters to view charts.")
        st.caption(f"Data Source: `{FACT_PATH.relative_to(ROOT_DIR)}` | Rows: 0 matching (96 canonical records total)")
        return

    # 3 Charts (P11)
    col_a, col_b = st.columns(2)

    # Chart 1: Monthly Income vs Expenses with Budget Ceiling
    with col_a:
        st.subheader("1. Monthly Cashflow vs. Budget Limit")
        m_grp = (
            filtered.groupby(["year_month", "type"])["amount"]
            .sum()
            .unstack(fill_value=0.0)
            .reindex(sorted(sel_months), fill_value=0.0)
        )
        for col_name in ("Income", "Expense"):
            if col_name not in m_grp.columns:
                m_grp[col_name] = 0.0
        fig1, ax1 = plt.subplots(figsize=(6.4, 3.6))
        x = np.arange(len(m_grp))
        w = 0.36
        ax1.bar(x - w / 2, m_grp["Income"], width=w, color="#0D9488", label="Income")
        ax1.bar(x + w / 2, m_grp["Expense"], width=w, color="#4F46E5", label="Expenses")
        ax1.axhline(40000, color="#E11D48", linestyle="--", lw=1.4, label="Budget Ceiling (40k)")
        ax1.set_xticks(x)
        ax1.set_xticklabels(m_grp.index, rotation=20, fontsize=8.5)
        ax1.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
        ax1.set_ylabel("INR")
        ax1.legend(fontsize=8)
        ax1.grid(axis="y", linestyle="--", alpha=0.4)
        fig1.tight_layout()
        st.pyplot(fig1)
        plt.close(fig1)

    # Chart 2: Category Spend vs Period Cap
    with col_b:
        st.subheader("2. Expense Category Spend vs. Cap")
        exp_sub = filtered[filtered["type"] == "Expense"]
        if exp_sub.empty:
            st.info("No Expense rows in current selection.")
        else:
            caps = dim_cat[dim_cat["category_type"] == "Expense"].set_index("category")["monthly_budget_cap"].to_dict()
            c_grp = exp_sub.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=True)
            c_grp["cap"] = c_grp["category"].map(caps).fillna(0.0) * active_months
            fig2, ax2 = plt.subplots(figsize=(6.4, 3.6))
            y = np.arange(len(c_grp))
            ax2.barh(y - 0.16, c_grp["cap"], height=0.32, color="#CBD5E1", label="Allocated Cap")
            cols = ["#E11D48" if row["cap"] > 0 and row["amount"] > row["cap"] else "#0D9488" for _, row in c_grp.iterrows()]
            ax2.barh(y + 0.16, c_grp["amount"], height=0.32, color=cols, label="Actual Spend")
            ax2.set_yticks(y)
            ax2.set_yticklabels(c_grp["category"], fontsize=8.5)
            ax2.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
            ax2.set_xlabel("INR")
            ax2.legend(fontsize=8, loc="lower right")
            ax2.grid(axis="x", linestyle="--", alpha=0.4)
            fig2.tight_layout()
            st.pyplot(fig2)
            plt.close(fig2)

    # Chart 3: Payment Mode Mix
    st.subheader("3. Outflow & Transaction Share by Payment Mode")
    pm_grp = (
        filtered[filtered["type"] == "Expense"]
        .groupby("payment_mode", as_index=False)
        .agg(total_spent=("amount", "sum"), tx_count=("transaction_id", "count"))
        .sort_values("total_spent", ascending=False)
    )
    if pm_grp.empty:
        st.info("No Expense rows available for payment channel breakdown.")
    else:
        fig3, ax3 = plt.subplots(figsize=(9.5, 2.8))
        bars = ax3.bar(pm_grp["payment_mode"], pm_grp["total_spent"], color=["#4F46E5", "#0D9488", "#0284C7", "#D97706", "#64748B"][:len(pm_grp)], width=0.5)
        for b, (_, r) in zip(bars, pm_grp.iterrows()):
            ax3.text(b.get_x() + b.get_width() / 2, b.get_height() + 1200, f"INR {r['total_spent']:,.0f} ({r['tx_count']} tx)", ha="center", fontsize=8.5, fontweight="bold")
        ax3.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
        ax3.set_ylim(0, max(pm_grp["total_spent"].max() * 1.18, 10000))
        ax3.set_ylabel("INR")
        ax3.grid(axis="y", linestyle="--", alpha=0.4)
        fig3.tight_layout()
        st.pyplot(fig3)
        plt.close(fig3)

    with st.expander(f"Inspect Filtered Transaction Ledger ({len(filtered)} rows)", expanded=False):
        ledger_view = filtered[
            ["transaction_id", "date", "type", "category", "payment_mode", "is_refund", "is_month_end", "description", "amount"]
        ].sort_values(["date", "transaction_id"], ascending=[False, False])
        st.dataframe(ledger_view, width="stretch")
        st.download_button(
            label="Download Filtered Ledger CSV",
            data=ledger_view.to_csv(index=False).encode("utf-8"),
            file_name="finpulse_filtered_ledger.csv",
            mime="text/csv",
        )

    exp_only = filtered[filtered["type"] == "Expense"]
    if not exp_only.empty:
        q1 = float(exp_only["amount"].quantile(0.25))
        q3 = float(exp_only["amount"].quantile(0.75))
        iqr_fence = q3 + 1.5 * (q3 - q1)
        outliers = exp_only[exp_only["amount"] > iqr_fence].sort_values("amount", ascending=False)
        with st.expander(f"Tukey 1.5x IQR Outlier Inspector ({len(outliers)} flags > INR {iqr_fence:,.2f})", expanded=False):
            st.write(f"**Q1:** `INR {q1:,.2f}` | **Q3:** `INR {q3:,.2f}` | **Upper Fence:** `INR {iqr_fence:,.2f}`")
            st.dataframe(
                outliers[["transaction_id", "date", "category", "payment_mode", "description", "amount"]],
                width="stretch",
            )

    st.caption(
        "Data Source: data/clean/fact_transactions.csv (96 canonical clean records curated from 108 raw entries via src/clean_data.py) | Author: Rashmi Rajput (2500320100900)"
    )


if __name__ == "__main__":
    main()
