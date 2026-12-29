-- ============================================================================
-- File: sql/schema.sql
-- Project: Personal Expense Tracker and Budget Dashboard (FinPulse)
-- Author: Rashmi Rajput (2500320100900)
-- Description: Star-schema DDL for SQLite (with Primary Keys, Foreign Keys,
--              and CHECK constraints). Each table documents the exact syntax
--              adjustments required when executing on Oracle Database 11g-23c.
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS v_monthly_budget_summary;
DROP VIEW IF EXISTS v_category_budget_summary;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_category;
DROP TABLE IF EXISTS dim_budget;
DROP TABLE IF EXISTS dim_payment_mode;

-- ----------------------------------------------------------------------------
-- 1. Dimension: dim_date (Date Dimension for Time Intelligence & Month-End)
-- Oracle Diff: INTEGER -> NUMBER(8)/(4)/(2); TEXT -> VARCHAR2(12) / CHAR(7);
--              date column uses Oracle DATE type with TO_DATE('YYYY-MM-DD').
-- ----------------------------------------------------------------------------
CREATE TABLE dim_date (
    date_key      INTEGER PRIMARY KEY,
    date          TEXT    NOT NULL UNIQUE,
    year_month    TEXT    NOT NULL CHECK (length(year_month) = 7),
    month_name    TEXT    NOT NULL,
    year          INTEGER NOT NULL CHECK (year >= 2000),
    quarter       TEXT    NOT NULL CHECK (quarter IN ('Q1', 'Q2', 'Q3', 'Q4')),
    month_num     INTEGER NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    day_of_month  INTEGER NOT NULL CHECK (day_of_month BETWEEN 1 AND 31),
    day_name      TEXT    NOT NULL,
    is_month_end  INTEGER NOT NULL CHECK (is_month_end IN (0, 1))
);

-- ----------------------------------------------------------------------------
-- 2. Dimension: dim_category (Canonical Categories & Monthly Category Caps)
-- Oracle Diff: INTEGER -> NUMBER(10); TEXT -> VARCHAR2(50); REAL -> NUMBER(12,2).
--              Run SET DEFINE OFF; in Oracle so '&' categories do not prompt.
-- ----------------------------------------------------------------------------
CREATE TABLE dim_category (
    category_id         INTEGER PRIMARY KEY,
    category            TEXT    NOT NULL UNIQUE,
    category_type       TEXT    NOT NULL CHECK (category_type IN ('Income', 'Expense')),
    monthly_budget_cap  REAL    NOT NULL CHECK (monthly_budget_cap >= 0)
);

-- ----------------------------------------------------------------------------
-- 3. Dimension: dim_budget (Monthly Spending Ceilings)
-- Oracle Diff: year_month CHAR(7) with REGEXP_LIKE(BUDGET_MONTH, '^[0-9]{4}-(0[1-9]|1[0-2])$').
-- ----------------------------------------------------------------------------
CREATE TABLE dim_budget (
    budget_id     INTEGER PRIMARY KEY,
    year_month    TEXT    NOT NULL UNIQUE CHECK (year_month GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]'),
    month_name    TEXT    NOT NULL,
    budget_limit  REAL    NOT NULL CHECK (budget_limit > 0)
);

-- ----------------------------------------------------------------------------
-- 4. Dimension: dim_payment_mode (Payment Channel Lookup)
-- Oracle Diff: TEXT -> VARCHAR2(30).
-- ----------------------------------------------------------------------------
CREATE TABLE dim_payment_mode (
    payment_mode_id  INTEGER PRIMARY KEY,
    payment_mode     TEXT    NOT NULL UNIQUE
);

-- ----------------------------------------------------------------------------
-- 5. Fact Table: fact_transactions (Central Expense & Income Ledger)
-- Oracle Diff: VARCHAR2(20) PK, DATE for TX_DATE, NUMBER(12,2) for AMOUNT,
--              NUMBER(1) for IS_REFUND; add CREATED_AT DATE DEFAULT SYSDATE.
-- ----------------------------------------------------------------------------
CREATE TABLE fact_transactions (
    transaction_id   TEXT    PRIMARY KEY,
    date_key         INTEGER NOT NULL,
    date             TEXT    NOT NULL,
    year_month       TEXT    NOT NULL,
    month_name       TEXT    NOT NULL,
    type             TEXT    NOT NULL CHECK (type IN ('Income', 'Expense')),
    category_id      INTEGER NOT NULL,
    category         TEXT    NOT NULL,
    payment_mode_id  INTEGER NOT NULL,
    payment_mode     TEXT    NOT NULL,
    description      TEXT    NOT NULL CHECK (length(trim(description)) > 0),
    amount           REAL    NOT NULL CHECK (amount > 0),
    is_refund        INTEGER NOT NULL CHECK (is_refund IN (0, 1)),
    FOREIGN KEY (date_key)        REFERENCES dim_date (date_key),
    FOREIGN KEY (year_month)      REFERENCES dim_budget (year_month),
    FOREIGN KEY (category_id)     REFERENCES dim_category (category_id),
    FOREIGN KEY (payment_mode_id) REFERENCES dim_payment_mode (payment_mode_id)
);

CREATE INDEX idx_fact_month_type   ON fact_transactions (year_month, type);
CREATE INDEX idx_fact_category     ON fact_transactions (category_id);
CREATE INDEX idx_fact_payment_mode ON fact_transactions (payment_mode_id);
CREATE INDEX idx_fact_date_key     ON fact_transactions (date_key);

-- ----------------------------------------------------------------------------
-- Reporting View: v_monthly_budget_summary
-- Oracle Diff: Use CREATE OR REPLACE VIEW and NVL() instead of COALESCE().
-- ----------------------------------------------------------------------------
CREATE VIEW v_monthly_budget_summary AS
SELECT
    b.year_month,
    b.month_name,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE 0 END), 0), 2) AS monthly_income,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS monthly_expenses,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE -f.amount END), 0), 2) AS monthly_savings,
    b.budget_limit,
    ROUND(b.budget_limit - COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS budget_variance,
    ROUND((COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0) / NULLIF(b.budget_limit, 0)) * 100.0, 2) AS budget_utilization_pct,
    CASE
        WHEN COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0) > b.budget_limit THEN 'Exceeded'
        WHEN COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0) / NULLIF(b.budget_limit, 0) >= 0.80 THEN 'Near Limit'
        ELSE 'Within Budget'
    END AS budget_status
FROM dim_budget b
LEFT JOIN fact_transactions f ON b.year_month = f.year_month
GROUP BY b.year_month, b.month_name, b.budget_limit;
