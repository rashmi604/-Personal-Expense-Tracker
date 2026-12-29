# Contributing to FinPulse

Thank you for contributing to the **FinPulse Personal Expense Tracker & Budget Dashboard**.

---

## 1. Local Development Setup

```bash
git clone https://github.com/rashmi604/-Personal-Expense-Tracker.git
cd Personal_Expense_Tracker
pip install -r requirements.txt
```

## 2. Rebuilding Pipeline Artifacts

Whenever modifying data generation, cleaning rules, SQL queries, or KPI derivations, run the full orchestrator:

```bash
python expense_analysis.py
```

If reusing existing `data/raw/*.csv` files in CI or fast iteration:

```bash
python expense_analysis.py --skip-generate
```

## 3. Coding & Formatting Standards

- Respect `.editorconfig` and `.gitattributes` (UTF-8, LF line endings, 4-space indentation for Python & SQL, 2-space for HTML/CSS/JS).
- Never silently drop raw records in ETL helpers; preserve explicit audit entries in `rejected_rows.csv` and `data_quality_log.csv`.
- Add or update unit tests in `tests/test_project.py` for every bugfix or feature change.

## 4. Required Pull Request Verification

Before pushing or opening a PR, verify all gates pass with zero failures:

```bash
python tests/test_pipeline.py
python -m unittest discover -s tests -v
```
