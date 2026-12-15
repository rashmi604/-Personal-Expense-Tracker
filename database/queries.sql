-- ============================================================================
-- File: queries.sql
-- Author: Rashmi Rajput (@rashmi604)
-- Project: Personal Expense Tracker and Budget Dashboard
-- Description: Ten analytical Oracle SQL queries for KPI reporting, income
--              mix, category ranking, category budget caps, monthly status,
--              LAG() MoM trends, payment channels, refunds/month-end, and cashflow.
-- ============================================================================

SET DEFINE OFF;

-- ----------------------------------------------------------------------------
-- 1. Total Income & Source Breakdown
-- Calculates total income and percentage contribution by income stream.
-- ----------------------------------------------------------------------------
SELECT
    CATEGORY AS INCOME_SOURCE,
    COUNT(*) AS INCOME_TRANSACTIONS,
    SUM(AMOUNT) AS TOTAL_INCOME,
    ROUND(AVG(AMOUNT), 2) AS AVG_INCOME,
    ROUND((SUM(AMOUNT) / NULLIF(SUM(SUM(AMOUNT)) OVER (), 0)) * 100, 2) AS SHARE_PCT
FROM EXPENSES
WHERE TRANSACTION_TYPE = 'Income'
GROUP BY CATEGORY
ORDER BY TOTAL_INCOME DESC;

-- ----------------------------------------------------------------------------
-- 2. Total Expenses Summary
-- Calculates cumulative spending and average ticket size across all expenses.
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*) AS EXPENSE_TRANSACTIONS,
    NVL(SUM(AMOUNT), 0) AS TOTAL_EXPENSES,
    ROUND(NVL(AVG(AMOUNT), 0), 2) AS AVG_EXPENSE_TICKET
FROM EXPENSES
WHERE TRANSACTION_TYPE = 'Expense';

-- ----------------------------------------------------------------------------
-- 3. Net Savings & Savings Rate %
-- Computes cumulative net savings and savings rate percentage.
-- ----------------------------------------------------------------------------
SELECT
    NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE 0 END), 0) AS TOTAL_INCOME,
    NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Expense' THEN AMOUNT ELSE 0 END), 0) AS TOTAL_EXPENSES,
    NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE -AMOUNT END), 0) AS TOTAL_SAVINGS,
    ROUND(
        CASE
            WHEN NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE 0 END), 0) = 0 THEN 0
            ELSE (
                NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE -AMOUNT END), 0)
                / SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE 0 END)
            ) * 100
        END,
        2
    ) AS SAVINGS_RATE_PCT
FROM EXPENSES;

-- ----------------------------------------------------------------------------
-- 4. Category-Wise Expenses with Share % and DENSE_RANK()
-- Ranks spending categories using Oracle analytic window functions.
-- ----------------------------------------------------------------------------
SELECT
    DENSE_RANK() OVER (ORDER BY SUM(AMOUNT) DESC) AS SPEND_RANK,
    CATEGORY,
    COUNT(*) AS TRANSACTION_COUNT,
    SUM(AMOUNT) AS TOTAL_EXPENSE,
    ROUND(AVG(AMOUNT), 2) AS AVG_EXPENSE,
    ROUND((SUM(AMOUNT) / NULLIF(SUM(SUM(AMOUNT)) OVER (), 0)) * 100, 2) AS SHARE_PCT
FROM EXPENSES
WHERE TRANSACTION_TYPE = 'Expense'
GROUP BY CATEGORY
ORDER BY TOTAL_EXPENSE DESC;

-- ----------------------------------------------------------------------------
-- 5. Category-Wise Spend vs. Category Budget Caps
-- Identifies discretionary categories exceeding cumulative period caps.
-- ----------------------------------------------------------------------------
SELECT
    CATEGORY,
    TRANSACTION_COUNT,
    TOTAL_EXPENSES,
    PERIOD_CAP,
    BUDGET_VARIANCE,
    UTILIZATION_PCT,
    BUDGET_STATUS
FROM V_CATEGORY_BUDGET_SUMMARY
ORDER BY UTILIZATION_PCT DESC;

-- ----------------------------------------------------------------------------
-- 6. Monthly Income, Expenses, Savings, and 3-Tier Budget Status
-- Evaluates every month against BUDGET_LIMIT (Within Budget / Near Limit / Exceeded).
-- ----------------------------------------------------------------------------
SELECT
    BUDGET_MONTH,
    MONTHLY_INCOME,
    MONTHLY_EXPENSES,
    MONTHLY_SAVINGS,
    SAVINGS_RATE_PCT,
    BUDGET_LIMIT,
    BUDGET_VARIANCE,
    BUDGET_UTILIZATION_PCT,
    BUDGET_STATUS
FROM V_MONTHLY_BUDGET_SUMMARY
ORDER BY BUDGET_MONTH;

-- ----------------------------------------------------------------------------
-- 7. Month-over-Month Expense Trend Using LAG()
-- Computes absolute and percentage MoM spending changes across the period.
-- ----------------------------------------------------------------------------
SELECT
    BUDGET_MONTH,
    MONTHLY_EXPENSES,
    NVL(LAG(MONTHLY_EXPENSES) OVER (ORDER BY BUDGET_MONTH), MONTHLY_EXPENSES) AS PREV_MONTH_EXPENSES,
    MONTHLY_EXPENSES - NVL(LAG(MONTHLY_EXPENSES) OVER (ORDER BY BUDGET_MONTH), MONTHLY_EXPENSES) AS MOM_EXPENSE_CHANGE,
    ROUND(
        CASE
            WHEN LAG(MONTHLY_EXPENSES) OVER (ORDER BY BUDGET_MONTH) IS NULL THEN 0
            ELSE (
                (MONTHLY_EXPENSES - LAG(MONTHLY_EXPENSES) OVER (ORDER BY BUDGET_MONTH))
                / NULLIF(LAG(MONTHLY_EXPENSES) OVER (ORDER BY BUDGET_MONTH), 0)
            ) * 100
        END,
        2
    ) AS MOM_CHANGE_PCT,
    BUDGET_STATUS
FROM V_MONTHLY_BUDGET_SUMMARY
ORDER BY BUDGET_MONTH;

-- ----------------------------------------------------------------------------
-- 8. Running Cumulative Cashflow Ledger
-- Tracks progressive net balance after every chronological transaction.
-- ----------------------------------------------------------------------------
SELECT
    TX_DATE,
    TRANSACTION_ID,
    TRANSACTION_TYPE,
    CATEGORY,
    PAYMENT_MODE,
    IS_REFUND,
    AMOUNT,
    SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE -AMOUNT END)
        OVER (ORDER BY TX_DATE, TRANSACTION_ID ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
        AS RUNNING_NET_BALANCE
FROM EXPENSES
ORDER BY TX_DATE, TRANSACTION_ID;

-- ----------------------------------------------------------------------------
-- 9. Payment Mode Spend & Share Breakdown
-- Analyzes outflow and inflow volume across UPI, Credit Card, Debit Card, Bank Transfer, and Cash.
-- ----------------------------------------------------------------------------
SELECT
    PAYMENT_MODE,
    COUNT(*) AS TX_COUNT,
    NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Expense' THEN AMOUNT ELSE 0 END), 0) AS TOTAL_EXPENSE_OUTFLOW,
    NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE 0 END), 0) AS TOTAL_INFLOW,
    ROUND(
        (NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Expense' THEN AMOUNT ELSE 0 END), 0)
        / NULLIF(SUM(NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Expense' THEN AMOUNT ELSE 0 END), 0)) OVER (), 0)) * 100,
        2
    ) AS EXPENSE_SHARE_PCT
FROM EXPENSES
GROUP BY PAYMENT_MODE
ORDER BY TOTAL_EXPENSE_OUTFLOW DESC;

-- ----------------------------------------------------------------------------
-- 10. Refund Entries & Month-End Boundary Audit (Row 10 Edge-Case Check)
-- Uses Oracle LAST_DAY(TX_DATE) = TX_DATE to isolate valid 30/31 boundary rows alongside IS_REFUND = 1.
-- ----------------------------------------------------------------------------
SELECT
    TRANSACTION_ID,
    TX_DATE,
    BUDGET_MONTH,
    TRANSACTION_TYPE,
    CATEGORY,
    PAYMENT_MODE,
    DESCRIPTION,
    AMOUNT,
    IS_REFUND,
    CASE
        WHEN IS_REFUND = 1 THEN 'Refund Entry'
        ELSE 'Month-End Boundary'
    END AS AUDIT_TAG
FROM EXPENSES
WHERE IS_REFUND = 1
   OR TX_DATE = LAST_DAY(TX_DATE)
ORDER BY TX_DATE, TRANSACTION_ID;
