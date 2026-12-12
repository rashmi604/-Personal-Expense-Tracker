# Data Quality & Analytical Verification Report

Generated automatically by `expense_analysis.py`.

## 1. Cleaning & Validation Audit

| Metric | Value |
| :--- | ---: |
| Raw Input Rows | 100 |
| Dropped (Invalid Date) | 1 |
| Dropped (Invalid / Non-Positive Amount) | 3 |
| Total Invalid Rows Dropped | 4 |
| Coerced Transaction Types | 1 |
| Duplicates Removed (Transaction ID) | 3 |
| Duplicates Removed (Composite Signature) | 3 |
| Total Duplicates Removed | 6 |
| Missing Categories Imputed | 3 |
| Auto-Generated Fallback IDs | 2 |
| Final Clean Rows | 90 |

## 2. Statistical Outlier Audit (Tukey 1.5x IQR on Expenses)

- **Q1 (25th Percentile):** INR 1,350.00
- **Q3 (75th Percentile):** INR 2,875.00
- **IQR:** INR 1,525.00
- **Upper Outlier Cutoff (`Q3 + 1.5 * IQR`):** INR 5,162.50
- **Flagged Expense Records:** 8 ({'Housing & Rent': 6, 'Shopping': 2})
- **Treatment Policy:** Retained 8 upper-tail records across Housing & Rent (6), Shopping (2) (e.g., TX-2046 (Housing & Rent: INR 13,500.00), TX-2060 (Housing & Rent: INR 13,500.00), TX-2075 (Housing & Rent: INR 13,500.00)) after verifying they represent legitimate transactions.

## 3. Verified Headline KPIs, Health Score & Forecast

- **Total Income:** INR 384,600.00
- **Total Expenses:** INR 223,800.00
- **Total Savings:** INR 160,800.00 (41.81%)
- **Monthly Budget Limit:** INR 40,000.00
- **Over-Budget Months:** 2026-10, 2026-12
- **Near-Limit Months (>=80%):** 2026-08, 2026-11
- **Financial Health Score:** 90.98/100 (Grade `A+`)
- **Next-Month Expense Forecast (3M WMA):** INR 42,055.00 (Trend: Stable)

## 4. Monthly Summary

| year_month | month_name | total_income | total_expenses | total_savings | savings_rate_pct | cumulative_savings | monthly_budget | budget_variance | budget_utilization_pct | budget_status | mom_expense_change | mom_expense_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-07 | Jul 2026 | 60500.0 | 31350.0 | 29150.0 | 48.18 | 29150.0 | 40000.0 | 8650.0 | 78.38 | Within Budget | 0.0 | 0.0 |
| 2026-08 | Aug 2026 | 63000.0 | 35500.0 | 27500.0 | 43.65 | 56650.0 | 40000.0 | 4500.0 | 88.75 | Near Limit | 4150.0 | 13.24 |
| 2026-09 | Sep 2026 | 58100.0 | 31550.0 | 26550.0 | 45.7 | 83200.0 | 40000.0 | 8450.0 | 78.88 | Within Budget | -3950.0 | -11.13 |
| 2026-10 | Oct 2026 | 70300.0 | 43750.0 | 26550.0 | 37.77 | 109750.0 | 40000.0 | -3750.0 | 109.38 | Exceeded | 12200.0 | 38.67 |
| 2026-11 | Nov 2026 | 64200.0 | 37600.0 | 26600.0 | 41.43 | 136350.0 | 40000.0 | 2400.0 | 94.0 | Near Limit | -6150.0 | -14.06 |
| 2026-12 | Dec 2026 | 68500.0 | 44050.0 | 24450.0 | 35.69 | 160800.0 | 40000.0 | -4050.0 | 110.12 | Exceeded | 6450.0 | 17.15 |

## 5. Expense Category Breakdown & Budget Caps

| category | transaction_count | total_amount | avg_amount | median_amount | max_amount | share_pct | monthly_budget_cap | period_budget_cap | budget_variance | utilization_pct | budget_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Housing & Rent | 6 | 81000.0 | 13500.0 | 13500.0 | 13500.0 | 36.19 | 13500.0 | 81000.0 | 0.0 | 100.0 | Near Limit |
| Food & Dining | 16 | 38250.0 | 2390.62 | 2075.0 | 4600.0 | 17.09 | 7000.0 | 42000.0 | 3750.0 | 91.07 | Near Limit |
| Shopping | 11 | 30900.0 | 2809.09 | 2650.0 | 5600.0 | 13.81 | 4500.0 | 27000.0 | -3900.0 | 114.44 | Exceeded |
| Utilities & Bills | 12 | 22800.0 | 1900.0 | 1675.0 | 2950.0 | 10.19 | 4000.0 | 24000.0 | 1200.0 | 95.0 | Near Limit |
| Transportation | 12 | 19800.0 | 1650.0 | 1325.0 | 4400.0 | 8.85 | 3500.0 | 21000.0 | 1200.0 | 94.29 | Near Limit |
| Education | 6 | 12650.0 | 2108.33 | 2025.0 | 2800.0 | 5.65 | 3000.0 | 18000.0 | 5350.0 | 70.28 | Within Budget |
| Entertainment | 6 | 10350.0 | 1725.0 | 1650.0 | 2500.0 | 4.62 | 2500.0 | 15000.0 | 4650.0 | 69.0 | Within Budget |
| Healthcare | 6 | 8050.0 | 1341.67 | 1400.0 | 1850.0 | 3.6 | 2000.0 | 12000.0 | 3950.0 | 67.08 | Within Budget |

## 6. Income Source Breakdown

| category | transaction_count | total_amount | avg_amount | share_pct |
| --- | --- | --- | --- | --- |
| Salary | 6 | 324000.0 | 54000.0 | 84.24 |
| Freelance | 4 | 36000.0 | 9000.0 | 9.36 |
| Other Income | 2 | 13100.0 | 6550.0 | 3.41 |
| Investment | 3 | 11500.0 | 3833.33 | 2.99 |
