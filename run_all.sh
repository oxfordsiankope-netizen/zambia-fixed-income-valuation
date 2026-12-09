#!/usr/bin/env bash
# Rebuild every dataset, table and figure from data/raw/. Needs pdftotext (poppler-utils).
set -euo pipefail
python scripts/01_download_data.py      # skips files already in data/raw/
python scripts/02_build_dataset.py
python scripts/03_valuation.py
python scripts/04_yield_curve.py
python scripts/05_risk_returns.py
python scripts/06_robustness.py         # window, curve-fit and tenor-mix robustness checks
python scripts/run_sql.py sql/02_quality_checks.sql > /dev/null   # confirms the SQL runs
python -m pytest -q tests
