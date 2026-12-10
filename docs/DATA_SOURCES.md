# Data sources, provenance and quality

All data are public and were downloaded on 9 December 2026 without a login.
Every raw file is kept unmodified in `data/raw/`. `data/raw/retrieval_log.csv`
records the URL, UTC retrieval time, size and SHA-256 hash of each file.
`scripts/01_download_data.py` repeats the download, and
`scripts/02_build_dataset.py` rebuilds every processed file from the raw files.
No observation in this project is simulated or invented.

## 1. BoZ Fortnightly Statistics time-series workbook (core dataset)

| Item | Detail |
|---|---|
| Source | Bank of Zambia, Fortnightly Statistics, "Fortnightly Timeseries" release of 24 Nov 2026 (data to 13 Nov 2026) |
| Link | https://www.boz.zm/sites/default/files/2026-11/FORTNIGHTLYTIMESERIESending13November2026.xlsx |
| Access | Public download, linked from the BoZ Statistics page |
| File | `data/raw/boz_fortnightly_timeseries_2026-11-13.xlsx` (34 sheets) |

Sheets used:

| Sheet | Variables | Units / frequency | Period used |
|---|---|---|---|
| Govt Securities Yield Rates | Yields on 28/91/182/273/364-day bills; 12m, 18m, 24m (2y), 3, 5, 7, 10, 15-year bonds; weighted averages | % per year; weekly (auction weeks) | Dec 2000 – 13 Nov 2026 (analysis 2013–2026) |
| Old Templat Bank Interest Rates | BoZ Policy Rate (col. "BoZ Policy Rate") | %; weekly | Apr 2012 – Feb 2023 |
| New Templat BankInterest Rates | BoZ Policy Rate | %; weekly | Mar 2023 – Nov 2026 |
| Inflation | CPI (2009 = 100), annual inflation total, food, non-food | index, %; monthly | Jan 2010 – Oct 2026 |
| BoZ Mid Rates (with trailing space) | K/USD BoZ mid-rate | Kwacha per US$; daily | 2001 – 13 Nov 2026 |
| Government Bond Transactions | Outstanding GRZ bonds by tenor | K'000 face value; weekly | Oct 2007 – Nov 2026 |
| Banking system claims on GRZ | Commercial banks' holdings of T-bills and GRZ securities | K'000; weekly | 2008 – Nov 2026 |

**What an observation is.** A yield is the cut-off (marginal accepted) yield at
a BoZ primary auction for that tenor. It is not a secondary-market price. Bill
yields are simple Actual/365 yields. Bond yields are compounded semi-annually.

**Methodology changes documented by BoZ (notes on the sheet):**
1. Bill rates for June–August 2021 were revised (Vol. 28 No. 19).
2. The method for monthly average bill yields was revised in July 2022.
3. From July 2022 weekly bill yields are shown only for weeks with an auction.
4. From July 2022 **bond yields are shown only for auction months**. Before
   that, the last auction yield is repeated in non-auction weeks. This means
   pre-2022 monthly series contain carried-forward values and post-2022 series
   have gaps.
5. The 24-month bond was renamed the 2-year bond in May 2023.
6. "N/A" means the tenor was not offered (the 5-year was not offered at most
   2026 auctions).

**Other checks and issues found:**
* **Policy rate.** BoZ introduced the Policy Rate on 3 April 2012. The weekly
  column averages over weeks containing a change, so April–December 2012 shows
  fractional values. The analysis starts in January 2013. Month-end values from
  2020 onward match the BoZ MPR decision list (file 4) exactly, except that the
  JSON list contains two February 2021 entries (9.00% on 16 Feb and 8.50% on
  17 Feb). The second is the decision. The first appears to be a data-entry error.
* **Inflation dates.** Some months are stamped on the 2nd–7th day. Each row is
  one calendar month and is mapped to month-end. October 2026 annual inflation
  (6.3%) matches the ZamStats release used in the author's companion study of exchange-rate pass-through.
* **Discrepancies with the auction result files.** For the 21 Aug 2026 auction
  the sheet shows a 2-year yield of 13.00%, while the BoZ results file shows
  13.99%. For the 25 Sep 2026 auction (dated 18 Sep in the sheet) the sheet
  shows 15.54% for the 15-year, while the results file and the BoZ JSON record
  show 15.45%. Both look like keying errors in the sheet. The sheet values are
  kept, because the analysis uses the sheet consistently, and the differences
  are too small to change any result.
* **Curve kinks.** In 52 months since 2013, a longer tenor yields at least 2pp
  less than a shorter one (query 5 in `sql/02_quality_checks.sql`). Many come
  from auctions with negligible volumes (next point).
* **Thin auctions.** In 32 tenor-months between Aug 2018 and Aug 2024, BoZ
  allotted less than K1 million (often K0.001–0.6 million) or nothing at all.
  A cut-off yield on K3,000 of bonds is not a market price. These yields, and the
  weeks in which BoZ repeated them, are set to missing in the panel. The
  originals are kept in `raw_<tenor>` columns and listed in
  `data/processed/thin_auction_months.csv`.
* **Outstanding stock** excludes the "mega bonds" (BoZ loans to government
  converted into securities), as noted on the sheet.

## 2. BoZ GRZ bond auction results (2014–2026)

| Item | Detail |
|---|---|
| Source | Bank of Zambia, Financial Markets Department, "GRZ Bond Auction Results" press releases |
| Link | Linked from each `node--bond_auction` record of the public BoZ JSON:API, https://www.boz.zm/jsonapi/node/bond_auction |
| Files | `data/raw/bond_results/` (97 PDF, 13 Word files) and `data/raw/boz_bond_auctions_jsonapi.json` |
| Unit of observation | One tenor at one auction |
| Variables | ISIN, amount offered, amount bid (face and sometimes cost), amount allotted (face and cost), cut-off price, cut-off yield, range of successful and unsuccessful bids, coupon |
| Period | PDFs: Feb 2017 – Nov 2026 (parsed). Word files 2014–2016 are kept but not parsed |

The PDFs come in four layouts. Coupon and price columns move, and from January
2024 bonds are sold at par with market-determined coupons. The parser
(`parse_pdf` in `scripts/02_build_dataset.py`) handles each layout and sets a
`qc_flag`. 568 tenor-rows were parsed: 552 clean, 8 with zero allotment, 6 where
the layout could not be parsed, and 2 where the yield was outside the
successful bid range (one is a clear parse error and is set to missing). The
February 2026 release left the coupon and yield columns blank. For it the
cut-off yield is taken as the top of the successful range, which matches the
workbook for all six tenors.

**Basis of "amount offered".** Before 2026 the amount offered is "at cost" and
bids are at face value. For deep-discount bonds (prices 45–90) this overstates
the bid-to-offer ratio. Comparisons across tenors within a year are unaffected.

## 3. Bond prospectus, auction 08/2026/BA

`data/raw/prospectus/Bond-Prospectus-Issue-No-08-2026-BA.pdf`, from
https://www.boz.zm/sites/default/files/2026-11/Bond-Prospectus-Issue-No-08-2026-BA.pdf.
It gives ISINs, maturity dates, coupon dates, coupon rates, the convention
("Coupon Interest shall be paid semi-annually based on Actual/365 days from the
date of settlement"), the call option ("may be exercised after the bond has run
60 percent of its life", for the 7, 10 and 15-year bonds), and withholding tax
on coupons ("currently at 20%").

## 4. BoZ Monetary Policy Rate decisions

`data/raw/boz_monetary_policy_rates.json` from https://www.boz.zm/api/v1/views/monetary_policy_rates.
24 decisions, 18 Nov 2020 – 30 Sep 2026. Used only to cross-check the workbook series.

## 5. US 1-year Treasury yield (FRED)

`data/raw/fred_GS1.csv` from https://fred.stlouisfed.org/graph/fredgraph.csv?id=GS1
(Board of Governors of the Federal Reserve System, series GS1, monthly average,
% per year, constant maturity). Used for the interest-rate differential in the
uncovered interest parity test.

## 6. BoZ Treasury bill auction records

`data/raw/boz_tbill_auctions_jsonapi.json` from https://www.boz.zm/jsonapi/node/tbills_auction_results.
It holds 337 auction records from 2014, with structured yields and discount
rates only for 2026. It was used to confirm the bill conventions: the 364-day
discount rate of 11.2724% converts to the published 12.70% simple yield on
Actual/365.

## Limitations and possible biases

1. **Primary-market prices only.** Auction yields are set by what the issuer
   accepts. When BoZ rejects bids or allots very little, as in the long tenors
   in 2019–2020 and November 2026, the published yield is likely *below* the
   market-clearing yield. Measured volatility and risk are therefore probably
   understated in those periods.
2. **Carry-forward before July 2022.** Repeated yields make the series look
   smoother than the market was, and they put each yield change into the month of
   the next auction.
3. **Remaining maturity.** The workbook labels a yield by its original tenor.
   A re-opened bond has a shorter remaining life. The validation shows re-openings
   are common (136 of 372 priced allotments).
4. **No secondary-market or holder-level data.** Holdings by investor type
   (beyond the commercial-bank total) and by bond are not public, so the bank
   scenario assumes banks hold the same tenor mix as the outstanding stock.
