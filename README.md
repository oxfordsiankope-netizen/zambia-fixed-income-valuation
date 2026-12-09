# Valuing Zambian Government Bonds and Their Interest-Rate Risk, 2013–2026

A fixed-income research project on Government of the Republic of Zambia (GRZ)
bonds, built from Bank of Zambia (BoZ) public data: 26 years of weekly auction
yields, about 100 auction result files and a bond prospectus. It covers bond
pricing, duration and convexity, yield-curve fitting, tests of what drives the
curve, portfolio stress testing and realised returns.

**Read first:** [`docs/REPORT.md`](docs/REPORT.md) (full report) ·
[`docs/RESEARCH_DESIGN.md`](docs/RESEARCH_DESIGN.md) (questions, theory, hypotheses, references) ·
[`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md) (provenance and quality checks) ·
[`docs/INTERVIEW_GUIDE.md`](docs/INTERVIEW_GUIDE.md)

## Key findings

| Question | Finding |
|---|---|
| Can GRZ bonds be priced from public data? | Yes. The engine reproduces BoZ's published cut-off price exactly for 93% of new issues (2017–2023), and the Nov 2026 re-issues to within 3 bp of yield. |
| What drives the short end? | The policy rate: the 364-day yield moves 0.92 per 1-point policy change (p = 0.009). |
| What drives the long end? | Sovereign risk: the 10y–1y spread was 8.6 points wider from the 2020 default to the 2024 Eurobond exchange, after controlling for policy and inflation. |
| Does the curve forecast rates? | No. The expectations hypothesis is rejected (slope −0.35 vs 1). |
| How big is rate risk? | Portfolio duration 4.6. +400 bp costs 16%. Zambia's worst 12 months (+877 bp) cost 21.6%, about K8.6 bn on banks' K39.9 bn of GRZ bonds. Duration alone overstates that loss by 5.9 points. |
| Was duration rewarded? | 10-year bonds beat 364-day bills by 5.9 points a year in 2013–2026 (not significant, t = 1.4), mostly in the 2024–2026 re-pricing. |
| Biggest caveat | Auction yields are partly managed. In Nov 2026 long re-issues drew bids of 4–8% of the amount offered at unchanged yields, so true risk is likely larger. |

![Yield curve](figures/yield_curve_snapshots.png)

## Repository layout

```
data/raw/            Unmodified downloads + retrieval_log.csv (URL, time, SHA-256)
data/processed/      Monthly panel, weekly yields, parsed auctions, NS curves, SQLite DB
src/fixed_income.py  Pricing, YTM, duration, convexity, accrued, yield-to-call, Nelson–Siegel
scripts/01–05        Download → build → valuation → yield curve & tests → risk & returns
sql/                 Profiling, data-quality checks and auction-demand queries (SQLite)
eviews/              EViews replication of the H1–H3 regressions (not executed, see below)
tests/               15 unit tests, including reproduction of real BoZ prices
results/, figures/   Every table and chart cited in the report
```

## Reproduce

```bash
pip install -r requirements.txt     # plus poppler-utils for pdftotext
./run_all.sh                         # rebuilds data/processed, results/ and figures/ from data/raw
sqlite3 data/processed/grz_fixed_income.sqlite < sql/02_quality_checks.sql
```

GitHub Actions runs the unit tests and the full rebuild on every push.

## Tools

* **Python** (pandas, NumPy, SciPy, statsmodels, matplotlib): data cleaning, PDF
  parsing, pricing, curve fitting, regressions with Newey–West errors, PCA,
  scenario analysis.
* **SQL** (SQLite): auction database, data-quality checks, auction-demand
  aggregation.
* **EViews**: `eviews/term_structure_tests.prg` replicates the hypothesis tests.
  **It has not been executed**, because EViews was not available in the build
  environment. The Python results in `results/` are the reference.

## Data

All data are public: the BoZ Fortnightly Statistics workbook, BoZ bond auction
results and prospectus (via the BoZ website and its public JSON:API), BoZ
Monetary Policy Rate decisions, and FRED series GS1. No data are simulated. See
[`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md).

*Part of a six-project portfolio. Project 2 (exchange-rate pass-through to
inflation in Zambia) is a separate repository.*
