-- ============================================================================
-- File: schema.sql
-- Author: Rashmi Rajput (@rashmi604)
-- Project: Personal Expense Tracker and Budget Dashboard
-- Description: Oracle Database schema defining BUDGET, CATEGORY_BUDGET,
--              EXPENSES, BUDGET_ALERTS_LOG, reporting views, sequence,
--              analytical indexes, and statement-level budget alert trigger.
-- Compatible with: Oracle Database 11g / 12c / 19c / 21c / 23c & Live SQL
-- ============================================================================

SET DEFINE OFF;

-- Safely drop views, tables, and sequence if re-running setup
BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW V_CATEGORY_BUDGET_SUMMARY';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP VIEW V_MONTHLY_BUDGET_SUMMARY';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE BUDGET_ALERTS_LOG CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE EXPENSES CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE CATEGORY_BUDGET CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP TABLE BUDGET CASCADE CONSTRAINTS';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -942 THEN
            RAISE;
        END IF;
END;
/

BEGIN
    EXECUTE IMMEDIATE 'DROP SEQUENCE SEQ_BUDGET_ALERT_ID';
EXCEPTION
    WHEN OTHERS THEN
        IF SQLCODE != -2289 THEN
            RAISE;
        END IF;
END;
/

-- ----------------------------------------------------------------------------
-- Table: BUDGET
-- Stores monthly spending limits (YYYY-MM format) to enforce budget checks.
-- ----------------------------------------------------------------------------
CREATE TABLE BUDGET (
    BUDGET_ID     NUMBER(10)     NOT NULL,
    BUDGET_MONTH  CHAR(7)        NOT NULL,
    BUDGET_LIMIT  NUMBER(12, 2)  NOT NULL,
    CREATED_AT    DATE           DEFAULT SYSDATE NOT NULL,
    CONSTRAINT PK_BUDGET PRIMARY KEY (BUDGET_ID),
    CONSTRAINT UQ_BUDGET_MONTH UNIQUE (BUDGET_MONTH),
    CONSTRAINT CHK_BUDGET_MONTH_FMT CHECK (REGEXP_LIKE(BUDGET_MONTH, '^[0-9]{4}-(0[1-9]|1[0-2])$')),
    CONSTRAINT CHK_BUDGET_LIMIT_POS CHECK (BUDGET_LIMIT > 0)
);

-- ----------------------------------------------------------------------------
-- Table: CATEGORY_BUDGET
-- Stores monthly expense budget caps for each canonical spending category.
-- ----------------------------------------------------------------------------
CREATE TABLE CATEGORY_BUDGET (
    CATEGORY_BUDGET_ID  NUMBER(10)     NOT NULL,
    CATEGORY            VARCHAR2(50)   NOT NULL,
    MONTHLY_LIMIT       NUMBER(12, 2)  NOT NULL,
    CREATED_AT          DATE           DEFAULT SYSDATE NOT NULL,
    CONSTRAINT PK_CATEGORY_BUDGET PRIMARY KEY (CATEGORY_BUDGET_ID),
    CONSTRAINT UQ_CAT_BUDGET_NAME UNIQUE (CATEGORY),
    CONSTRAINT CHK_CAT_BUDGET_POS CHECK (MONTHLY_LIMIT > 0)
);

-- ----------------------------------------------------------------------------
-- Table: EXPENSES
-- Stores all personal financial transactions (Income and Expense entries).
-- ----------------------------------------------------------------------------
CREATE TABLE EXPENSES (
    TRANSACTION_ID    VARCHAR2(20)   NOT NULL,
    TX_DATE           DATE           NOT NULL,
    BUDGET_MONTH      CHAR(7)        NOT NULL,
    TRANSACTION_TYPE  VARCHAR2(10)   NOT NULL,
    CATEGORY          VARCHAR2(50)   NOT NULL,
    PAYMENT_MODE      VARCHAR2(30)   NOT NULL,
    DESCRIPTION       VARCHAR2(200)  NOT NULL,
    AMOUNT            NUMBER(12, 2)  NOT NULL,
    IS_REFUND         NUMBER(1)      DEFAULT 0 NOT NULL,
    CREATED_AT        DATE           DEFAULT SYSDATE NOT NULL,
    CONSTRAINT PK_EXPENSES PRIMARY KEY (TRANSACTION_ID),
    CONSTRAINT FK_EXPENSES_BUDGET FOREIGN KEY (BUDGET_MONTH) REFERENCES BUDGET (BUDGET_MONTH),
    CONSTRAINT CHK_TX_TYPE CHECK (TRANSACTION_TYPE IN ('Income', 'Expense')),
    CONSTRAINT CHK_PAYMENT_MODE CHECK (PAYMENT_MODE IN ('UPI', 'Credit Card', 'Debit Card', 'Bank Transfer', 'Cash')),
    CONSTRAINT CHK_DESC_NONEMPTY CHECK (LENGTH(TRIM(DESCRIPTION)) > 0),
    CONSTRAINT CHK_AMOUNT_POS CHECK (AMOUNT > 0),
    CONSTRAINT CHK_IS_REFUND CHECK (IS_REFUND IN (0, 1))
);

-- ----------------------------------------------------------------------------
-- Table & Sequence: BUDGET_ALERTS_LOG
-- Persists automated audit alerts whenever a month reaches >= 80% or > 100%.
-- ----------------------------------------------------------------------------
CREATE SEQUENCE SEQ_BUDGET_ALERT_ID START WITH 1 INCREMENT BY 1;

CREATE TABLE BUDGET_ALERTS_LOG (
    ALERT_ID         NUMBER(10)     NOT NULL,
    BUDGET_MONTH     CHAR(7)        NOT NULL,
    ALERT_LEVEL      VARCHAR2(20)   NOT NULL,
    ACTUAL_EXPENSES  NUMBER(12, 2)  NOT NULL,
    BUDGET_LIMIT     NUMBER(12, 2)  NOT NULL,
    UTILIZATION_PCT  NUMBER(6, 2)   NOT NULL,
    ALERT_MESSAGE    VARCHAR2(300)  NOT NULL,
    LOGGED_AT        DATE           DEFAULT SYSDATE NOT NULL,
    CONSTRAINT PK_BUDGET_ALERTS PRIMARY KEY (ALERT_ID),
    CONSTRAINT UQ_ALERT_MONTH_LVL UNIQUE (BUDGET_MONTH, ALERT_LEVEL)
);

-- Performance indexes for monthly, category, and running-balance queries
CREATE INDEX IDX_EXPENSES_MONTH_TYPE ON EXPENSES (BUDGET_MONTH, TRANSACTION_TYPE);
CREATE INDEX IDX_EXPENSES_CATEGORY ON EXPENSES (CATEGORY);
CREATE INDEX IDX_EXPENSES_PAYMENT_MODE ON EXPENSES (PAYMENT_MODE);
CREATE INDEX IDX_EXPENSES_TX_DATE ON EXPENSES (TX_DATE);

-- ----------------------------------------------------------------------------
-- View: V_MONTHLY_BUDGET_SUMMARY
-- Unified monthly financial summary joining BUDGET and EXPENSES.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW V_MONTHLY_BUDGET_SUMMARY AS
SELECT
    b.BUDGET_MONTH,
    NVL(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Income' THEN e.AMOUNT ELSE 0 END), 0) AS MONTHLY_INCOME,
    NVL(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Expense' THEN e.AMOUNT ELSE 0 END), 0) AS MONTHLY_EXPENSES,
    NVL(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Income' THEN e.AMOUNT ELSE -e.AMOUNT END), 0) AS MONTHLY_SAVINGS,
    ROUND(
        CASE
            WHEN NVL(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Income' THEN e.AMOUNT ELSE 0 END), 0) = 0 THEN 0
            ELSE (
                NVL(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Income' THEN e.AMOUNT ELSE -e.AMOUNT END), 0)
                / SUM(CASE WHEN e.TRANSACTION_TYPE = 'Income' THEN e.AMOUNT ELSE 0 END)
            ) * 100
        END,
        2
    ) AS SAVINGS_RATE_PCT,
    b.BUDGET_LIMIT,
    (b.BUDGET_LIMIT - NVL(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Expense' THEN e.AMOUNT ELSE 0 END), 0)) AS BUDGET_VARIANCE,
    ROUND(
        (NVL(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Expense' THEN e.AMOUNT ELSE 0 END), 0) / NULLIF(b.BUDGET_LIMIT, 0)) * 100,
        2
    ) AS BUDGET_UTILIZATION_PCT,
    CASE
        WHEN NVL(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Expense' THEN e.AMOUNT ELSE 0 END), 0) > b.BUDGET_LIMIT
            THEN 'EXCEEDED'
        WHEN (NVL(SUM(CASE WHEN e.TRANSACTION_TYPE = 'Expense' THEN e.AMOUNT ELSE 0 END), 0) / NULLIF(b.BUDGET_LIMIT, 0)) >= 0.80
            THEN 'NEAR LIMIT'
        ELSE 'WITHIN BUDGET'
    END AS BUDGET_STATUS
FROM BUDGET b
LEFT JOIN EXPENSES e
    ON b.BUDGET_MONTH = e.BUDGET_MONTH
GROUP BY b.BUDGET_MONTH, b.BUDGET_LIMIT;

-- ----------------------------------------------------------------------------
-- View: V_CATEGORY_BUDGET_SUMMARY
-- Compares multi-month actual category spend against cumulative category caps.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW V_CATEGORY_BUDGET_SUMMARY AS
SELECT
    cb.CATEGORY,
    COUNT(e.TRANSACTION_ID) AS TRANSACTION_COUNT,
    NVL(SUM(e.AMOUNT), 0) AS TOTAL_EXPENSES,
    ROUND(NVL(AVG(e.AMOUNT), 0), 2) AS AVG_EXPENSE,
    ROUND((NVL(SUM(e.AMOUNT), 0) / NULLIF(SUM(NVL(SUM(e.AMOUNT), 0)) OVER (), 0)) * 100, 2) AS SHARE_PCT,
    cb.MONTHLY_LIMIT AS MONTHLY_CAP,
    cb.MONTHLY_LIMIT * GREATEST((SELECT COUNT(*) FROM BUDGET), 1) AS PERIOD_CAP,
    (cb.MONTHLY_LIMIT * GREATEST((SELECT COUNT(*) FROM BUDGET), 1) - NVL(SUM(e.AMOUNT), 0)) AS BUDGET_VARIANCE,
    ROUND(
        (NVL(SUM(e.AMOUNT), 0) / NULLIF(cb.MONTHLY_LIMIT * GREATEST((SELECT COUNT(*) FROM BUDGET), 1), 0)) * 100,
        2
    ) AS UTILIZATION_PCT,
    CASE
        WHEN NVL(SUM(e.AMOUNT), 0) > cb.MONTHLY_LIMIT * GREATEST((SELECT COUNT(*) FROM BUDGET), 1)
            THEN 'EXCEEDED'
        WHEN (NVL(SUM(e.AMOUNT), 0) / NULLIF(cb.MONTHLY_LIMIT * GREATEST((SELECT COUNT(*) FROM BUDGET), 1), 0)) >= 0.80
            THEN 'NEAR LIMIT'
        ELSE 'WITHIN BUDGET'
    END AS BUDGET_STATUS
FROM CATEGORY_BUDGET cb
LEFT JOIN EXPENSES e
    ON cb.CATEGORY = e.CATEGORY
   AND e.TRANSACTION_TYPE = 'Expense'
GROUP BY cb.CATEGORY, cb.MONTHLY_LIMIT;

-- ----------------------------------------------------------------------------
-- Trigger: TRG_AUDIT_EXPENSE_MUTATION
-- Statement-level trigger avoiding ORA-04091 mutating table errors while
-- synchronizing BUDGET_ALERTS_LOG after any INSERT or UPDATE on EXPENSES.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE TRIGGER TRG_AUDIT_EXPENSE_MUTATION
AFTER INSERT OR UPDATE ON EXPENSES
BEGIN
    MERGE INTO BUDGET_ALERTS_LOG tgt
    USING (
        SELECT
            BUDGET_MONTH,
            BUDGET_STATUS AS ALERT_LEVEL,
            MONTHLY_EXPENSES,
            BUDGET_LIMIT,
            BUDGET_UTILIZATION_PCT,
            'Automated Trigger Alert: ' || BUDGET_MONTH || ' reached '
            || TO_CHAR(BUDGET_UTILIZATION_PCT, 'FM990.00') || '% of monthly budget.' AS ALERT_MESSAGE
        FROM V_MONTHLY_BUDGET_SUMMARY
        WHERE BUDGET_STATUS IN ('NEAR LIMIT', 'EXCEEDED')
    ) src
    ON (tgt.BUDGET_MONTH = src.BUDGET_MONTH AND tgt.ALERT_LEVEL = src.ALERT_LEVEL)
    WHEN MATCHED THEN
        UPDATE SET
            tgt.ACTUAL_EXPENSES = src.MONTHLY_EXPENSES,
            tgt.BUDGET_LIMIT    = src.BUDGET_LIMIT,
            tgt.UTILIZATION_PCT = src.BUDGET_UTILIZATION_PCT,
            tgt.ALERT_MESSAGE   = src.ALERT_MESSAGE,
            tgt.LOGGED_AT       = SYSDATE
    WHEN NOT MATCHED THEN
        INSERT (ALERT_ID, BUDGET_MONTH, ALERT_LEVEL, ACTUAL_EXPENSES, BUDGET_LIMIT, UTILIZATION_PCT, ALERT_MESSAGE)
        VALUES (
            SEQ_BUDGET_ALERT_ID.NEXTVAL,
            src.BUDGET_MONTH,
            src.ALERT_LEVEL,
            src.MONTHLY_EXPENSES,
            src.BUDGET_LIMIT,
            src.BUDGET_UTILIZATION_PCT,
            src.ALERT_MESSAGE
        );
END;
/
