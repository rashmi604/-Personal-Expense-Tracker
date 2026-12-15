-- ============================================================================
-- File: budget_check.sql
-- Author: Rashmi Rajput (@rashmi604)
-- Project: Personal Expense Tracker and Budget Dashboard
-- Description: PL/SQL stored procedure evaluating both overall monthly budget
--              thresholds and category-level caps, printing formatted alerts
--              via DBMS_OUTPUT and reviewing BUDGET_ALERTS_LOG.
-- ============================================================================

SET DEFINE OFF;
SET SERVEROUTPUT ON;

CREATE OR REPLACE PROCEDURE check_monthly_budget (
    p_month IN VARCHAR2
) IS
    v_month           CHAR(7);
    v_budget_limit    BUDGET.BUDGET_LIMIT%TYPE;
    v_total_expenses  NUMBER(12, 2) := 0;
    v_total_income    NUMBER(12, 2) := 0;
    v_total_refunds   NUMBER(12, 2) := 0;
    v_difference      NUMBER(12, 2) := 0;
    v_utilization     NUMBER(6, 2)  := 0;
    v_cat_over_count  NUMBER(5)     := 0;
BEGIN
    v_month := TRIM(p_month);

    SELECT BUDGET_LIMIT
    INTO v_budget_limit
    FROM BUDGET
    WHERE BUDGET_MONTH = v_month;

    IF v_budget_limit IS NULL OR v_budget_limit <= 0 THEN
        DBMS_OUTPUT.PUT_LINE('ERROR: Invalid budget limit for month ' || v_month || '.');
        RETURN;
    END IF;

    SELECT
        NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Expense' THEN AMOUNT ELSE 0 END), 0),
        NVL(SUM(CASE WHEN TRANSACTION_TYPE = 'Income' THEN AMOUNT ELSE 0 END), 0),
        NVL(SUM(CASE WHEN IS_REFUND = 1 THEN AMOUNT ELSE 0 END), 0)
    INTO v_total_expenses, v_total_income, v_total_refunds
    FROM EXPENSES
    WHERE BUDGET_MONTH = v_month;

    v_utilization := ROUND((v_total_expenses / v_budget_limit) * 100, 2);

    DBMS_OUTPUT.PUT_LINE('------------------------------------------------------------');
    DBMS_OUTPUT.PUT_LINE('Budget Audit Report for Month : ' || v_month);
    DBMS_OUTPUT.PUT_LINE('Monthly Income                : INR ' || TO_CHAR(v_total_income, 'FM999,999,990.00'));
    DBMS_OUTPUT.PUT_LINE('Refunds Credited (is_refund=1): INR ' || TO_CHAR(v_total_refunds, 'FM999,999,990.00'));
    DBMS_OUTPUT.PUT_LINE('Monthly Budget Limit          : INR ' || TO_CHAR(v_budget_limit, 'FM999,999,990.00'));
    DBMS_OUTPUT.PUT_LINE('Actual Monthly Expenses       : INR ' || TO_CHAR(v_total_expenses, 'FM999,999,990.00'));
    DBMS_OUTPUT.PUT_LINE('Budget Utilization            : ' || TO_CHAR(v_utilization, 'FM990.00') || '%');

    IF v_total_expenses > v_budget_limit THEN
        v_difference := v_total_expenses - v_budget_limit;
        DBMS_OUTPUT.PUT_LINE(
            'WARNING: Budget limit EXCEEDED by INR ' || TO_CHAR(v_difference, 'FM999,999,990.00') || '!'
        );
    ELSIF v_utilization >= 80 THEN
        v_difference := v_budget_limit - v_total_expenses;
        DBMS_OUTPUT.PUT_LINE(
            'CAUTION: Approaching budget limit. Remaining balance: INR ' || TO_CHAR(v_difference, 'FM999,999,990.00')
        );
    ELSE
        v_difference := v_budget_limit - v_total_expenses;
        DBMS_OUTPUT.PUT_LINE(
            'STATUS OK: Spending is within budget. Remaining balance: INR ' || TO_CHAR(v_difference, 'FM999,999,990.00')
        );
    END IF;

    -- Category-level cap check for the audited month
    FOR cat_rec IN (
        SELECT
            cb.CATEGORY,
            NVL(SUM(e.AMOUNT), 0) AS CAT_SPENT,
            cb.MONTHLY_LIMIT
        FROM CATEGORY_BUDGET cb
        LEFT JOIN EXPENSES e
            ON cb.CATEGORY = e.CATEGORY
           AND e.BUDGET_MONTH = v_month
           AND e.TRANSACTION_TYPE = 'Expense'
        GROUP BY cb.CATEGORY, cb.MONTHLY_LIMIT
        HAVING NVL(SUM(e.AMOUNT), 0) > cb.MONTHLY_LIMIT
        ORDER BY (NVL(SUM(e.AMOUNT), 0) - cb.MONTHLY_LIMIT) DESC
    ) LOOP
        v_cat_over_count := v_cat_over_count + 1;
        DBMS_OUTPUT.PUT_LINE(
            '  [Category Overrun] ' || cat_rec.CATEGORY || ': INR '
            || TO_CHAR(cat_rec.CAT_SPENT, 'FM999,999,990.00')
            || ' vs Cap INR ' || TO_CHAR(cat_rec.MONTHLY_LIMIT, 'FM999,999,990.00')
        );
    END LOOP;

    IF v_cat_over_count = 0 THEN
        DBMS_OUTPUT.PUT_LINE('  [Category Caps] All categories within monthly cap.');
    END IF;

    DBMS_OUTPUT.PUT_LINE('------------------------------------------------------------');

EXCEPTION
    WHEN NO_DATA_FOUND THEN
        DBMS_OUTPUT.PUT_LINE('ERROR: No budget configuration found for month ' || p_month || '.');
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE('ERROR: Unexpected failure during budget check - ' || SQLERRM);
END check_monthly_budget;
/

-- Audit all configured months and display automated alert log rows
BEGIN
    FOR rec IN (SELECT BUDGET_MONTH FROM BUDGET ORDER BY BUDGET_MONTH) LOOP
        check_monthly_budget(rec.BUDGET_MONTH);
    END LOOP;
END;
/

SELECT
    ALERT_ID,
    BUDGET_MONTH,
    ALERT_LEVEL,
    ACTUAL_EXPENSES,
    BUDGET_LIMIT,
    UTILIZATION_PCT,
    ALERT_MESSAGE
FROM BUDGET_ALERTS_LOG
ORDER BY BUDGET_MONTH;
