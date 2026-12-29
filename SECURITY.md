# Security & Data Privacy Policy

## Supported Scope
FinPulse operates offline using local CSV files, SQLite (`data/expense_tracker.db`), Oracle SQL scripts, and browser `localStorage` without collecting telemetry or transmitting user credentials to external servers.

## Defensive Engineering Controls
1. **DOM XSS Prevention (`js/app.js`):** Interactive transaction ledger cells and smart insight panels use `textContent` and `createElement` rather than raw HTML interpolation of transaction descriptions.
2. **CSV Formula & Quote Escaping (`js/app.js`, Python `csv`):** CSV downloads wrap and escape double quotes, commas, and newlines per RFC 4180.
3. **SQL Integrity & Injection Hygiene (`src/run_sql.py`, `database/`):** Analytical queries read schema-validated CSVs with explicit `CHECK` constraints (`amount > 0`, `is_refund IN (0, 1)`), while Oracle scripts enforce `SET DEFINE OFF;` and single-quote escaping.

## Reporting Issues
For data-handling or vulnerability reports in this repository, please open an issue at:
https://github.com/rashmi604/-Personal-Expense-Tracker/issues
