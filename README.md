# Valuing Zambian Government Bonds and Their Interest-Rate Risk, 2013–2026

An independent fixed-income research project on Government of the Republic of
Zambia (GRZ) bonds, built entirely from Bank of Zambia (BoZ) public data: 26
years of weekly auction yields, about 100 auction result files and a bond
prospectus. The project values the bonds, studies the yield curve and measures
interest-rate risk, with every number reproducible from the committed data and
code.

**Author:** Emmanuel Siankope (BSc Economics and Finance) · **Data:** auctions to
20 November 2026, CPI to October 2026 · **Status:** complete, independently
re-checked in December 2026 ([audit](docs/AUDIT_2026-12.md))

> **Independence.** Personal research using only published data. It was not
> commissioned, reviewed or endorsed by the Bank of Zambia, the Ministry of
> Finance and National Planning or any other institution, and it uses no
> confidential information. Nothing here is investment advice.

**Objective.** To find out what GRZ bonds are worth, how much their value can
change when yields move, and whether holding long bonds has been rewarded,
using only public data. Three research questions follow from it:

1. **Valuation:** can GRZ bonds be priced accurately from public auction data?
2. **Term structure:** what shape has the curve taken since 2013, and what drives
   the short and long ends?
3. **Risk and return:** how large is the interest-rate risk of a GRZ bond
   portfolio, and has duration risk been rewarded?

Every module in the repository serves one of these questions; the map is under
*Repository layout*.

## Research deliverables

| Document | Contents |
|---|---|
| [`docs/REPORT.md`](docs/REPORT.md) | Full research report: data, methods, results, limitations, conclusions and recommendations |
| [`docs/RESEARCH_DESIGN.md`](docs/RESEARCH_DESIGN.md) | Research questions, theory, hypotheses and references, set out before estimation |
| [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md) | Data provenance, variable definitions and quality checks |
| [`docs/AUDIT_2026-12.md`](docs/AUDIT_2026-12.md) | Independent re-calculation and reproducibility checks |
| [`figures/`](figures/) and [`results/`](results/) | Every chart and table cited in the report |

## Methods

* **Bond valuation:** semi-annual pricing, yield to maturity, accrued interest,
  yield to call and after-tax yield, reconciled with BoZ's published auction
  prices.
* **Term structure:** Nelson–Siegel curves fitted to bills and coupon bonds,
  principal component analysis of curve changes, and time-series regressions
  with Newey–West (HAC) standard errors for policy transmission, the post-default
  term spread and the expectations hypothesis.
* **Risk and return:** modified duration, convexity and full repricing under
  Basel-style and historical yield shocks, holding-period returns (nominal, real
  and in US dollars) and carry against depreciation.
* **Robustness:** alternative estimation windows, placebo windows, curve-fit
  quality checks and alternative portfolio holdings.

## Key findings

| Question | Finding |
|---|---|
| Can GRZ bonds be priced from public data? | Yes. As a reconciliation check, prices calculated from BoZ's published cut-off yields and coupons equal BoZ's published cut-off prices (within K0.01 per K100) for 220 of 236 first observed sales of an ISIN in the 2017–2023 auction files (93%). "First observed" means the first sale of that ISIN within the sample; some may be re-openings of bonds first sold earlier. The Nov 2026 re-issues reconcile to within 3 bp of yield. This checks the pricing convention; it is not an out-of-sample prediction. |
| What drives the short end? | The policy rate: the 364-day yield moves 0.92 per 1-point policy change (p = 0.009). |
| What drives the long end? | Not the policy rate. After the 2020 default the 10y–1y spread was 6–9 points wider than policy and inflation explain, for every window starting after mid-2020 (8.6 for default-to-exchange), and it only narrowed in 2025. The timing fits a sovereign-risk premium, but bond supply, foreign exits and low bill rates fit it too. |
| Does the curve forecast rates? | No. The expectations hypothesis is rejected (slope −0.35 vs 1). |
| How big is rate risk? | Illustrative scenarios only: banks' actual holdings by maturity are not published, so the portfolio is built from assumed tenor mixes. Under those assumptions duration is 3.3–4.6, and +400 bp costs 11.7–16.0%, or K4.7–6.4 bn if applied to banks' K39.9 bn of GRZ bonds. Zambia's worst 12 months (+877 bp) cost about 21–24% under every mix tested, K8.4–9.4 bn. Duration alone overstates that loss by about 6 points. |
| Was duration rewarded? | 10-year bonds beat 364-day bills by 5.9 points a year in 2013–2026 (not significant: t = 1.4, or 1.2 with autocorrelation-robust errors), mostly in the 2024–2026 re-pricing. |
| How reliable is the fitted curve? | Nelson–Siegel errors average about 1 point (about 0.4 in 2025–26), mainly at the bill–bond boundary. The main tests use observed yields; the curve-based checks are unchanged when badly fitted months are dropped. |
| Biggest caveat | Auction yields are partly managed. In Nov 2026 long re-issues drew bids of 4–8% of the amount offered at unchanged yields, so true risk is likely larger. |

![Yield curve](figures/yield_curve_snapshots.png)

## Repository layout

```
data/raw/            Unmodified downloads + retrieval_log.csv (URL, time, SHA-256)
data/processed/      Monthly panel, weekly yields, parsed auctions, NS curves, SQLite DB
src/fixed_income.py  Pricing, YTM, duration, convexity, accrued, yield-to-call, Nelson–Siegel
scripts/01_download_data.py   Data collection (all questions)
scripts/02_build_dataset.py   Cleaning, auction PDF parsing, SQLite database (all questions)
scripts/03_valuation.py       Q1: pricing validation and the Nov 2026 bonds
scripts/04_yield_curve.py     Q2: curve fits, PCA, hypotheses H1–H3
scripts/05_risk_returns.py    Q3: stress scenarios, holding-period returns, carry (supplementary)
scripts/06_robustness.py      Q2–Q3: window, curve-fit and holding-assumption checks
scripts/run_sql.py            Runs the sql/ files without the sqlite3 shell
sql/                 Profiling, data-quality checks and auction-demand queries (SQLite)
tests/               23 unit tests, including reconciliation with published BoZ prices
results/, figures/   Every table and chart cited in the report
```

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt     # plus poppler-utils for pdftotext (auction PDFs)
./run_all.sh                         # about 40 s: rebuilds data/processed, results/ and figures/ from data/raw
python scripts/run_sql.py sql/02_quality_checks.sql   # or: sqlite3 data/processed/grz_fixed_income.sqlite < sql/02_quality_checks.sql
```

`run_all.sh` skips downloads for files already in `data/raw/`, so it rebuilds
from the committed 9 December 2026 data vintage. GitHub Actions runs the unit
tests and the full rebuild on every push, and fails if any rebuilt result
differs from the committed one.

## Verification status (December 2026 audit)

| Item | Status |
|---|---|
| Full pipeline rebuilt in a clean environment (Python 3.13, pinned versions) | **Verified.** Every committed CSV and figure was reproduced exactly; the SQLite file differs only in the last digit of some floating-point values. |
| Calculated prices reconcile with BoZ's published cut-off prices (220 of 236 first observed sales of an ISIN, 93%) | **Verified** with a separate closed-form formula. |
| Duration, convexity and scenario returns | **Verified** with closed-form formulas (portfolio duration 4.62, +400 bp −16.04%). |
| H2 regression and its HAC standard errors | **Verified** with an independent matrix calculation. |
| SQL files | **Verified**: all four run on the rebuilt database. |
| Economic interpretation (for example, sovereign risk as the cause of the wide spread) | Interpretation, not a tested result. See the report, Section 6. |

## Tools

* **Python** (pandas, NumPy, SciPy, statsmodels, matplotlib): data cleaning, PDF
  parsing, pricing, curve fitting, regressions with Newey–West errors, PCA,
  scenario analysis.
* **SQL** (SQLite): auction database, data-quality checks, auction-demand
  aggregation.

## Data

All data are public: the BoZ Fortnightly Statistics workbook, BoZ bond auction
results and prospectus (via the BoZ website and its public JSON:API), BoZ
Monetary Policy Rate decisions, and FRED series GS1. No data are simulated. See
[`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md).

**Data coverage.** Data were downloaded on 9 December 2026, but not every
series runs to that date. Auction yields run to the 20 November 2026 auction;
the BoZ workbook ends on 13 November 2026; CPI inflation ends in October 2026,
so real returns run to October 2026; bank holdings and the outstanding stock
by tenor are end-October 2026. November 2026 inflation is not in the BoZ
workbook used and is not included.

*Related research:* [Exchange rate pass-through to consumer prices in Zambia](https://github.com/oxfordsiankope-netizen/zambia-exchange-rate-pass-through).
