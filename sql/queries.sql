-- ============================================================================
-- File: sql/queries.sql
-- Project: Personal Expense Tracker and Budget Dashboard (FinPulse)
-- Author: Rashmi Rajput (2500320100900)
-- Description: Seven analytical SQLite queries answering all business questions
--              using JOIN, GROUP BY, CASE, and LAG() window functions.
--              Oracle differences are documented directly in each query header.
-- Execution:   Run automatically by src/run_sql.py (exports reports/sql_q1..q7_*.csv).
-- ============================================================================

-- Q1: Monthly Cashflow, Savings Rate & 3-Tier Budget Compliance (JOIN + GROUP BY + CASE)
-- Oracle Diff: Replace COALESCE with NVL; Oracle supports identical CASE & NULLIF syntax.
SELECT
    b.year_month,
    b.month_name,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE 0 END), 0), 2) AS total_income,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS total_expenses,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE -f.amount END), 0), 2) AS net_savings,
    ROUND(
        CASE
            WHEN COALESCE(SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE 0 END), 0) = 0 THEN 0
            ELSE (
                COALESCE(SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE -f.amount END), 0)
                / SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE 0 END)
            ) * 100.0
        END,
        2
    ) AS savings_rate_pct,
    b.budget_limit,
    ROUND(b.budget_limit - COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS budget_variance,
    ROUND((COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0) / NULLIF(b.budget_limit, 0)) * 100.0, 2) AS utilization_pct,
    CASE
        WHEN COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0) > b.budget_limit THEN 'Exceeded'
        WHEN COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0) / NULLIF(b.budget_limit, 0) >= 0.80 THEN 'Near Limit'
        ELSE 'Within Budget'
    END AS budget_status
FROM dim_budget b
LEFT JOIN fact_transactions f ON b.year_month = f.year_month
GROUP BY b.year_month, b.month_name, b.budget_limit
ORDER BY b.year_month;

-- Q2: Category-Wise Spending vs. Category Caps & Share % (JOIN + GROUP BY + Window OVER + CASE)
-- Oracle Diff: Oracle uses NVL() and SET DEFINE OFF; for '&' in category strings.
SELECT
    c.category,
    COUNT(f.transaction_id) AS transaction_count,
    ROUND(COALESCE(SUM(f.amount), 0), 2) AS total_spent,
    ROUND(COALESCE(AVG(f.amount), 0), 2) AS avg_ticket,
    ROUND((COALESCE(SUM(f.amount), 0) / NULLIF(SUM(COALESCE(SUM(f.amount), 0)) OVER (), 0)) * 100.0, 2) AS share_pct,
    ROUND(c.monthly_budget_cap * (SELECT COUNT(*) FROM dim_budget), 2) AS period_budget_cap,
    ROUND(c.monthly_budget_cap * (SELECT COUNT(*) FROM dim_budget) - COALESCE(SUM(f.amount), 0), 2) AS cap_variance,
    CASE
        WHEN COALESCE(SUM(f.amount), 0) > c.monthly_budget_cap * (SELECT COUNT(*) FROM dim_budget) THEN 'Exceeded'
        WHEN COALESCE(SUM(f.amount), 0) / NULLIF(c.monthly_budget_cap * (SELECT COUNT(*) FROM dim_budget), 0) >= 0.80 THEN 'Near Limit'
        ELSE 'Within Budget'
    END AS cap_status
FROM dim_category c
LEFT JOIN fact_transactions f ON c.category_id = f.category_id AND f.type = 'Expense'
WHERE c.category_type = 'Expense'
GROUP BY c.category_id, c.category, c.monthly_budget_cap
ORDER BY total_spent DESC;

-- Q3: Month-over-Month Expense Trend Using LAG() Window Function (JOIN + GROUP BY + LAG)
-- Oracle Diff: Replace COALESCE with NVL around LAG(); identical analytic OVER (ORDER BY ...) syntax.
WITH monthly_exp AS (
    SELECT
        b.year_month,
        b.month_name,
        ROUND(COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS monthly_expenses,
        b.budget_limit
    FROM dim_budget b
    LEFT JOIN fact_transactions f ON b.year_month = f.year_month
    GROUP BY b.year_month, b.month_name, b.budget_limit
)
SELECT
    year_month,
    month_name,
    monthly_expenses,
    COALESCE(LAG(monthly_expenses) OVER (ORDER BY year_month), monthly_expenses) AS prev_month_expenses,
    ROUND(monthly_expenses - COALESCE(LAG(monthly_expenses) OVER (ORDER BY year_month), monthly_expenses), 2) AS mom_expense_change,
    ROUND(
        CASE
            WHEN LAG(monthly_expenses) OVER (ORDER BY year_month) IS NULL THEN 0
            ELSE ((monthly_expenses - LAG(monthly_expenses) OVER (ORDER BY year_month)) / NULLIF(LAG(monthly_expenses) OVER (ORDER BY year_month), 0)) * 100.0
        END,
        2
    ) AS mom_change_pct
FROM monthly_exp
ORDER BY year_month;

-- Q4: Payment Mode Spend Breakdown (JOIN + GROUP BY + OVER)
-- Oracle Diff: Replace COALESCE with NVL; identical DENSE_RANK/SUM() OVER ().
SELECT
    pm.payment_mode,
    COUNT(f.transaction_id) AS tx_count,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS total_expense_outflow,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE 0 END), 0), 2) AS total_inflow,
    ROUND(
        (COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0)
         / NULLIF(SUM(COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0)) OVER (), 0)) * 100.0,
        2
    ) AS expense_share_pct
FROM dim_payment_mode pm
LEFT JOIN fact_transactions f ON pm.payment_mode_id = f.payment_mode_id
GROUP BY pm.payment_mode_id, pm.payment_mode
ORDER BY total_expense_outflow DESC;

-- Q5: Income Source Contribution Breakdown (JOIN + GROUP BY + OVER)
-- Oracle Diff: Identical GROUP BY and window share formula in Oracle 11g-23c.
SELECT
    c.category AS income_source,
    COUNT(f.transaction_id) AS income_entries,
    ROUND(SUM(f.amount), 2) AS total_income,
    ROUND(AVG(f.amount), 2) AS avg_income_entry,
    ROUND((SUM(f.amount) / NULLIF(SUM(SUM(f.amount)) OVER (), 0)) * 100.0, 2) AS share_pct
FROM fact_transactions f
JOIN dim_category c ON f.category_id = c.category_id
WHERE f.type = 'Income'
GROUP BY c.category
ORDER BY total_income DESC;

-- Q6: Refund Entries & Month-End Boundary Date Audit (JOIN + CASE)
-- Oracle Diff: Replace CASE integer check or TO_CHAR(TX_DATE, 'YYYY-MM-DD') formatting.
SELECT
    f.transaction_id,
    f.date,
    d.day_name,
    d.is_month_end,
    f.type,
    f.category,
    f.payment_mode,
    f.description,
    ROUND(f.amount, 2) AS amount,
    f.is_refund,
    CASE
        WHEN f.is_refund = 1 AND d.is_month_end = 1 THEN 'Refund + Month-End'
        WHEN f.is_refund = 1 THEN 'Refund Entry'
        WHEN d.is_month_end = 1 THEN 'Month-End Boundary'
        ELSE 'Standard'
    END AS audit_tag
FROM fact_transactions f
JOIN dim_date d ON f.date_key = d.date_key
WHERE f.is_refund = 1 OR d.is_month_end = 1
ORDER BY f.date, f.transaction_id;

-- Q7: Cumulative Running Net Balance Ledger (JOIN + SUM Window Function)
-- Oracle Diff: Replace TX_DATE ordering directly over DATE type; identical ROWS BETWEEN clause.
SELECT
    f.date,
    f.transaction_id,
    f.type,
    c.category,
    f.amount,
    ROUND(
        SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE -f.amount END)
        OVER (ORDER BY f.date, f.transaction_id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),
        2
    ) AS running_net_balance
FROM fact_transactions f
JOIN dim_category c ON f.category_id = c.category_id
ORDER BY f.date, f.transaction_id;
