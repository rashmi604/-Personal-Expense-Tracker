-- ============================================================================
-- File: run_all.sql
-- Author: Rashmi Rajput (@rashmi604)
-- Project: Personal Expense Tracker and Budget Dashboard
-- Description: Master Oracle SQL Developer (F5) / SQL*Plus runner script.
--              Run from the repository root directory: @database/run_all.sql
-- ============================================================================

SET DEFINE OFF;
SET SERVEROUTPUT ON;
SET FEEDBACK ON;

PROMPT [1/4] Creating tables, category caps, alert log, views, and trigger...
@database/schema.sql

PROMPT [2/4] Loading 6 budget months, 8 category caps, and 96 canonical transactions...
@database/sample_data.sql

PROMPT [3/4] Running 10 analytical queries (Income, Categories, Budgets, MoM, Payment Mode, Refunds, Cashflow)...
@database/queries.sql

PROMPT [4/4] Creating and running PL/SQL monthly + category budget audit...
@database/budget_check.sql

PROMPT All Oracle SQL & PL/SQL scripts completed.
