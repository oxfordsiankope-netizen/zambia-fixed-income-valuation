# Valuing Zambian Government Bonds and Their Interest-Rate Risk, 2013–2026

*Evidence from Bank of Zambia auction data*

**Author:** Emmanuel Siankope · **Data:** auctions to 20 November 2026; CPI to October 2026 (see Section 3) · **Code:** `scripts/`, `src/`, `sql/`

---

## Executive summary

1. **GRZ bonds can be valued from public BoZ data, and calculated prices
   reconcile with BoZ's published prices.** For 220 of 236 first observed sales
   of an ISIN in the 2017–2023 auction files (93%), the price calculated from
   BoZ's published cut-off yield and coupon equals BoZ's published cut-off price
   to within K0.01 per K100. "First observed" means the first sale of that ISIN
   within the sample, not a confirmed first issue, and the check reconciles the
   pricing convention rather than predicting prices out of sample. For the November 2026 re-issues, which carry
   accrued interest, the error is K0.006 (7-year) to K0.15 (15-year) per K100,
   or less than 3 basis points in yield.
2. **The short end follows the BoZ Policy Rate. The long end did not, and was
   unusually far above the short end after the 2020 default.** A one-point change
   in the policy rate goes with a 0.92-point change in the 364-day bill yield in
   the same quarter (p = 0.009). It has no reliable link to the 10-year yield over
   2013–2026. Between the November 2020 default and the June 2024 Eurobond
   exchange, the 10-year minus 1-year spread averaged 10.3 points, against 1.8
   points in other quarters. After controlling for the policy rate and inflation
   the difference is 8.6 points (p < 0.001). The result holds for every window
   that starts after mid-2020 (6.3 to 9.3 points), but not for windows that start
   in 2019, and the wide spread lasted into early 2025 rather than ending with the
   exchange. The timing fits a sovereign-risk premium, but heavy domestic bond
   supply, foreign investors leaving and low bill rates fit it too; the data
   cannot separate them (Section 6, H2).
3. **The expectations hypothesis is clearly rejected.** A steep curve did *not*
   predict rising short rates. The slope coefficient is −0.35 against a
   theoretical value of 1 (t = −9.4). The spread mainly measures a time-varying
   risk premium.
4. **Interest-rate risk is large, and duration alone misstates it.** These are
   illustrative scenarios: banks' actual holdings by maturity are not published,
   so the portfolios below rest on assumed tenor mixes. A portfolio
   with the tenor mix of the outstanding stock, valued as new par bonds, has a
   modified duration of 4.6, and a +400 bp parallel shock (the Basel cap) costs
   16.0% of value. Valuing instead the bonds actually sold at 2017–2026 auctions,
   with their real coupons and remaining maturities, gives a duration of 3.3 and a
   loss of 11.7%. So the +400 bp loss on banks' K39.9 billion of GRZ bonds is
   **K4.7 to 6.4 billion**, depending on what banks hold, which is not published.
   Zambia's worst 12-month move (April 2018 to April 2019, +877 bp on average)
   costs about 21–24% under every holding assumption tested, **about K8.4 to 9.4
   billion**, because that shock hit short tenors hardest. Duration alone
   overstates the loss by 5.9 points; adding convexity cuts the error to 1.3
   points.
5. **Duration risk was rewarded on average, but unevenly.** From 2013 to October
   2026, 10-year bonds returned 26.4% a year (13.5% real) against 20.8% for
   rolling 364-day bills. The excess return is not statistically significant
   (t = 1.4, or 1.2 with autocorrelation-robust errors). Most of it came in 2024–2026, when 10-year bonds returned 44% a year
   as the restructuring, disinflation and the return of foreign investors
   re-priced sovereign risk. In 2013–2018 bonds earned *less* than bills.
6. **Published auction yields understate risk in stress periods.** In 2019–2020
   long-bond auctions attracted bids of 0.1–0.3 times the amount offered. In
   November 2026, bids for the 7, 10 and 15-year re-issues were only 4–8% of the
   amount offered, but BoZ held cut-off yields unchanged. Measured volatility,
   and the losses above, are therefore lower bounds.

---

## 1. Introduction and research problem

The GRZ bond market is where the government finances its deficit, where banks,
pension funds and insurers place most of their long-term kwacha assets, and
where the BoZ's monetary policy meets fiscal risk. At the end of October 2026
there were K212 billion of GRZ bonds outstanding. Commercial banks held about
K40 billion of them, plus K23 billion of Treasury bills (BoZ Fortnightly
Statistics).

The market has been extremely volatile. Cut-off yields on 10-year bonds ranged
from 14.5% to 34.5% between 2013 and 2026. Yields moved by more than 200 basis
points over 12 months in roughly half of all months (Table 6). Zambia defaulted
on its Eurobonds in November 2020, agreed an IMF Extended Credit Facility in
August 2022 (IMF PR 22/297), and settled the Eurobond exchange on 11 June 2024
(IMF PR 24/242). Since then inflation has fallen to 6.3% (October 2026) and
the policy rate has been cut from 14.5% to 10.75%.

This report asks three questions (see `docs/RESEARCH_DESIGN.md`):

* **RQ1.** Can GRZ bonds be valued accurately from public data, and what do
  yield, duration, convexity and the call feature imply about the bonds sold in
  November 2026?
* **RQ2.** What drives the short and long ends of the curve: monetary policy,
  inflation or sovereign risk?
* **RQ3.** How large is the interest-rate risk of a GRZ portfolio, how good are
  duration-based measures for Zambian-size shocks, and has duration risk been
  paid for?

## 2. Theory and literature

**Price, yield and risk measures.** A bond's price is the present value of its
cash flows. With semi-annual coupons, price P = Σ CFₜ / (1 + y/2)^(2t).
Modified duration D = −(1/P)·dP/dy gives the first-order price change. Convexity
C = (1/P)·d²P/dy² adds the second-order correction:
ΔP/P ≈ −D·Δy + ½·C·(Δy)². The quadratic term is negligible for 10 bp moves and
large for 500 bp moves, which is why convexity matters more in Zambia than in
low-volatility markets. A useful property for interviews: as yields rise,
duration falls. A perpetuity's Macaulay duration is (1 + y/2)/y, about 6.4 years
at 17%. Very long GRZ bonds therefore cannot have long durations at current
yields, whatever their maturity.

**Term structure.** Under the expectations hypothesis (EH), long yields equal
average expected short rates plus a constant premium, so the slope should
forecast future short-rate changes one-for-one. In US data the forecasts go in
the right direction for short horizons but the coefficients are well below one,
and for long-yield changes they are often negative (Campbell and Shiller, 1991;
Fama and Bliss, 1987). This is read as evidence of a time-varying term premium.

**Sovereign risk in local currency.** Local-currency government debt is not
free of credit risk. Du and Schreger (2016) measure a material local-currency
credit spread for emerging markets. When domestic banks hold a large share of
government debt, a sovereign crisis damages bank balance sheets and lending
(Gennaioli, Martin and Rossi, 2014). Zambian banks' K40 billion of bonds make that
channel directly relevant.

**Curve models.** Nelson and Siegel (1987) summarise the curve with three
factors (level, slope, curvature), which Diebold and Li (2006) treat as
time-varying. Litterman and Scheinkman (1991) find that three principal
components explain most US bond return variation, and the first (level) explains
most of that. In thin markets the simpler Nelson–Siegel form is often preferred
to Svensson's (1994) extension (Ntawiratsa et al., 2023, for Burundi).

**Regulatory benchmarks.** The Basel standard on interest rate risk in the
banking book (BCBS, 2016) sets currency-specific shocks, capped at 400 bp for
parallel shifts. The South African rand's uncapped calibrated parallel shock is
520 bp (Basel Framework SRP98, Table 3). Zambian history suggests even the cap
is mild (Section 7).

## 3. Data

The core dataset is BoZ's weekly series of cut-off yields on bills and bonds
(2000–2026). It is complemented by 97 parsed auction result files (2017–2026), the
prospectus for auction 08/2026/BA, the BoZ Policy Rate, CPI, the K/USD rate,
outstanding bonds by tenor, banks' holdings, and the US 1-year Treasury yield
(FRED). Full provenance, variable definitions and quality checks are in
`docs/DATA_SOURCES.md`.

**Data coverage.** Data were downloaded on 9 December 2026, but the series end
at different dates. Auction yields run to the 20 November 2026 auction and the
policy rate to November 2026; the BoZ Fortnightly Statistics workbook ends on 13 November 2026;
CPI inflation ends in October 2026, so real returns (Section 8) stop there;
outstanding bonds by tenor and banks' holdings are end-October 2026. November
2026 inflation is not in that workbook and is not included. None of the indicators should be read as current to December 2026.

Three data decisions shape the results:

* **Thin auctions are removed.** 32 tenor-months with less than K1 million
  allotted (often a few thousand kwacha) are set to missing, together with the
  weeks in which BoZ repeated those yields.
* **Coupons are modelled as they were.** Before 2024, GRZ bonds carried fixed
  coupons of 9–14% and sold at deep discounts (prices of roughly 40–90). From January 2024
  new issues are at par with market-set coupons. Curve fitting prices each bond
  with its actual coupon.
* **Gaps after mid-2022.** BoZ reports bond yields only in auction months.
  Returns carry the last usable yield forward, so a change is booked when it is
  observed.

## 4. Valuation (RQ1)

### 4.1 Reconciling calculated prices with BoZ published prices

BoZ publishes a cut-off *price* for each allotment. Pricing a bond with its full
nominal tenor at the published yield and coupon, and comparing the result with
the published price, gives the reconciliation below. Because the inputs are
BoZ's own published yield and coupon, this checks that the pricing convention is
the same as BoZ's. It is not an independent or out-of-sample prediction of
prices.

**Table 1. Model vs BoZ published price, 2017–2023 auctions**

| Allotment | n | Exact match (< K0.01 per K100) | Median absolute error |
|---|---|---|---|
| First observed sale of the ISIN in the sample | 236 | 93.2% | K0.00003 |
| Later sale (re-opening) of the same ISIN | 136 | 0% | K2.54 |

*Source: `results/pricing_validation_summary.csv`.*

**Interpretation.** The code flags the first sale of each ISIN *within the
available files*; it cannot confirm that every one of the 236 is the bond's
first-ever issue. Where the bond is new, the formula is BoZ's formula:
semi-annual compounding, full periods, no rounding. The 16 first-observed-sale
mismatches are most likely re-openings of bonds first sold before February 2017, the start of the
parsed files. Re-openings never match, because they have fewer than the nominal
number of years left. This matters for analysis. The BoZ yield table labels each
yield by its *original* tenor, so a "10-year" yield is often a 9.2-year yield.
That is a measurement error which the curve fit inherits (Section 9).

### 4.2 The bonds sold on 20 November 2026

The prospectus gives exact terms: maturity, coupon dates, Actual/365 accrual,
settlement on 23 November 2026, and a call option on the 7, 10 and 15-year bonds
after 60% of their life.

**Table 2. Valuation and risk of the November 2026 issues (per K100 face)**

| Bond | Coupon | Yield | BoZ price | Model price | Clean | Accrued | Mod. duration | Convexity | DV01 per K1 bn (K m) | Yield to first call | After-tax yield |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2y new | 12.00% | 12.00% | 100.00 | 100.00 | 100.00 | 0.00 | 1.73 | 4.0 | 0.17 | – | 9.60% |
| 3y new | 12.59% | 12.59% | 100.00 | 100.00 | 100.00 | 0.00 | 2.44 | 7.6 | 0.24 | – | 10.07% |
| 7y re-issue (Mar 2033) | 16.00% | 13.75% | 111.66 | 111.66 | 109.30 | 2.37 | 3.95 | 21.8 | 0.44 | 12.85% (Sep 2030) | 10.64% |
| 10y re-issue (Feb 2036) | 16.60% | 14.50% | 115.03 | 114.90 | 110.40 | 4.50 | 4.69 | 33.6 | 0.54 | 13.88% (Aug 2032) | 11.27% |
| 15y re-issue (Feb 2041) | 17.59% | 15.45% | 116.99 | 116.84 | 112.06 | 4.77 | 5.36 | 49.2 | 0.63 | 15.04% (Aug 2035) | 12.12% |
| 20y new | 17.00% | 17.00% | 100.00 | 100.00 | 100.00 | 0.00 | 5.66 | 58.3 | 0.57 | – | 13.60% |

*Source: `results/nov2026_bond_valuation.csv`. DV01 = value change for a 1 bp
yield change. After-tax yield assumes 20% withholding tax on coupons only.*

**What the results tell us.**

* *Accuracy.* The 7-year price matches to K0.006. The 10 and 15-year differ by
  K0.13–0.15 (2.5 bp of yield). The prospectus does not fully specify how the
  first broken period is discounted. I tested four common conventions and none
  matched all three bonds exactly, so a small unexplained difference remains and
  is reported rather than forced away.
* *Premium bonds and the call option.* The re-issues pay coupons of 16–17.6%
  when the market wants 13.75–15.45%, so they sell well above par. Because the
  government can redeem them at par after 60% of their life, a rational investor
  should look at **yield to worst**: 12.85% for the 7-year, 0.90 points below the
  quoted yield. If rates stay low, the issuer will call, and the investor loses
  the high coupons just when reinvestment rates are low. This is *negative
  convexity*: the call caps the price gain when yields fall. The duration and
  convexity in Table 2 ignore the call, so they overstate the upside.
* *Duration compression.* The 20-year bond's duration (5.66) is barely above the
  15-year's (5.36). At 17% yields, cash flows beyond 15 years add little present
  value. For a portfolio manager this means that extending maturity in Zambia
  buys much less extra rate risk than it would at 4% yields.
* *Tax.* A 20% withholding tax on coupons takes 2.4–3.4 points off the yield. For
  the pre-2024 deep-discount bonds most of the return came as untaxed price
  accretion rather than coupons. This is a reason, which I have not tested here,
  why investors may value old low-coupon lines differently from new par bonds
  with the same pre-tax yield.

## 5. The shape and behaviour of the yield curve (RQ2)

![Yield curve snapshots](../figures/yield_curve_snapshots.png)

The curve has taken almost every shape since 2013 (figure above). It was humped
in August 2014, inverted beyond five years in mid-2016 after the 2015 kwacha
crisis, flat at 32–33% around the November 2020 default, very steep in 2023
(bills 10–16%, bonds up to 27.75%), and much lower and gently upward-sloping in
November 2026 (8.5% for 91 days, 15.45% for 15 years, 17% for 20 years).

**Fit quality.** Nelson–Siegel fits in 159 months have a median root-mean-square
error of 98 bp (range 28–227 bp; `results/ns_fit_quality.csv`), falling to about
40 bp in 2025–2026. Errors this large are not a coding problem: the unit test
recovers a known curve to within 1 bp. They show that the auction curve is not
smooth. Bills and bonds are priced by different investor groups, tenors are
often sold in tiny amounts, and "10-year" yields mix bonds with different
remaining lives. A smooth no-arbitrage curve is a simplification for Zambia,
and anyone using it to value a portfolio should know it can be 1–2 points off for
a given tenor.

The errors also have a pattern (`results/ns_errors_by_tenor.csv`). On average
the fitted curve sits 72 bp *below* the observed 364-day bill and about 50 bp
*above* the observed 2- and 3-year bonds. A smooth curve cannot bend sharply
enough at the point where the bill market ends and the bond market begins, which
is the same segmentation the PCA below picks up. The fit is worst in 2014–2016
and 2019 (median RMSE 146–191 bp) and best in 2025–2026 (about 40 bp).

How much this matters for the results: the fitted curve is used only as a
robustness check (H2, H3) and to read off the 5-year yield in November 2026,
when the fit is good (RMSE 37 bp in 2026). Dropping the 25 months with RMSE above
150 bp leaves the robustness results unchanged: the H2 stress effect on fitted
zero rates is 11.1 points (11.4 with all months), and the H3 slope is −0.49 in
both cases (`results/ns_robustness_good_fit.csv`). The main hypothesis tests use
observed yields, not the fitted curve.

**Principal components.** In 2013–2022 (76 months with all tenors), the first
component, a roughly parallel shift, explains 51% of monthly yield changes. The
second (19%) is almost entirely the 364-day bill moving against the bonds, and
the third (13%) twists the 2-year against the 7-year (`results/pca_curve_changes.csv`).
In Litterman and Scheinkman's US data the level factor alone explains most
variation. The much weaker common factor here means that **the bill market
and the bond market behave as partly separate markets**. Bills are driven by bank
liquidity and the policy rate, bonds by fiscal and sovereign risk. One
implication: hedging bond risk with bills, or treating "rates" as one risk
factor, would work much less well in Zambia than in deep markets.

## 6. What moves the curve: hypothesis tests

### H1. Policy transmission

**Table 3. Quarterly changes in yields on changes in the policy rate and inflation (HAC errors, 4 lags)**

| Dependent (Δ, pp) | Sample | Δ Policy rate | Δ Inflation | R² | n |
|---|---|---|---|---|---|
| 364-day bill | 2013–2026 | **0.92** (0.35)*** | 0.09 (0.11) | 0.13 | 50 |
| 5-year bond | 2013–2026 | 0.38 (0.30) | **0.22** (0.04)*** | 0.13 | 50 |
| 10-year bond | 2013–2026 | −0.43 (0.68) | 0.19 (0.12) | 0.06 | 50 |
| 10-year bond | 2013–2019 | **0.78** (0.33)** | −0.04 (0.07) | 0.15 | 26 |
| 10-year bond | 2020–2026 | **−1.70** (0.62)*** | **0.37** (0.17)** | 0.31 | 24 |

*Standard errors in parentheses. \*\* p < 0.05, \*\*\* p < 0.01. Source: `results/h1_policy_transmission.csv`.*

**Interpretation.**
* *Short end.* The 364-day yield moves almost one-for-one with the policy rate,
  as theory predicts (the coefficient is not statistically different from 1).
  This is the money-market leg of monetary transmission working.
* *Long end.* Over the full sample there is no reliable relation between the
  policy rate and the 10-year yield. The sub-samples show why. Before 2020 the
  10-year moved with policy (0.78). After 2020 the relation turns *negative*:
  the BoZ raised the policy rate from 9% to 14.5% between 2023 and 2025 while
  10-year yields *fell* from about 28% to 19% as restructuring progressed.
  Then in 2026 both fell together. The negative coefficient does not mean that
  tightening lowers long yields. It means a third factor, the re-pricing of
  sovereign default risk, dominated the long end and happened to coincide with
  policy tightening. This is a textbook omitted-variable problem, and the
  coefficient should not be read causally.
* *Inflation* matters more at the 5-year point (0.22 per point, p < 0.001), which
  is consistent with investors adding an inflation premium to medium-term yields.
* *Reliability.* R² values are low (0.06–0.31). Quarterly changes are noisy, the
  sample is short, and the policy rate is itself a response to inflation and
  exchange-rate shocks, so these are associations, not causal effects.

### H2. An extra long-end premium after the default

**Table 4. 10-year minus 364-day spread (quarterly means, pp; HAC errors)**

| Specification | Policy rate | Inflation | Stress dummy | R² |
|---|---|---|---|---|
| Stress = 2020Q4–2024Q2 (default to exchange) | −0.14 (0.26) | −0.08 (0.10) | **8.55** (1.22)*** | 0.68 |
| Stress = 2019Q1–2024Q2 (wider window) | −0.48 (0.35) | 0.07 (0.16) | 4.28 (2.95) | 0.40 |
| No stress term | **−1.06** (0.39)*** | 0.23 (0.12)* | – | 0.31 |
| Nelson–Siegel zero-rate spread (robustness) | 0.33 (0.31) | −0.13 (0.12) | **11.40** (1.43)*** | 0.69 |

*Source: `results/h2_term_spread.csv`. n = 55 quarters.*

**How sensitive is this to the choice of window?** The 2020Q4–2024Q2 window
was chosen from events (the default and the exchange settlement), not from the
data. Even so, a reader should ask whether another reasonable window would give
a different answer. `scripts/06_robustness.py` re-estimates the regression for
every start quarter from 2019Q1 to 2021Q4 combined with every end quarter from
2023Q2 to 2025Q4 (132 windows; `results/h2_window_sensitivity.csv`):

| Window starts | Windows | Stress coefficient (range, pp) | Significant at 5% |
|---|---|---|---|
| 2019Q1 to 2020Q1 | 55 | 0.9 to 7.7 | 64% |
| 2020Q2 to 2021Q4 | 77 | 6.3 to 9.3 | 100% (largest p = 0.007) |

A second check slides a 15-quarter window (the length of the baseline) across
the whole sample (`results/h2_placebo_windows.csv`). Windows that lie mostly
before 2019 give a *negative* coefficient of about −4 points, because the spread
was small or inverted then. Every window covering most of 2021–2023 gives +6 to
+9 points.

What this does and does not show:

* The finding is not an artefact of one hand-picked window. The spread was
  unusually wide relative to policy and inflation in every window centred on
  2021–2023.
* The effect does not switch off at the June 2024 exchange. Windows ending in
  2025 still give about 7 points, and the quarterly spread only fell below 5
  points in mid-2025. So "until the exchange" describes the hypothesis, not the
  data.
* Most of the widening came from the *short* end. Bill yields fell from 25–29%
  in 2020–2021 to 13.5–16% from late 2021, while 10-year yields stayed at 25–28%.
* The dummy marks a period, not a cause. Anything that happened in those
  quarters loads onto it. Calling it a "sovereign-risk premium" is an
  interpretation that the timing supports, not a measurement.

**Interpretation.** The spread averaged 10.3 points in the default-to-exchange
period and 1.8 points otherwise. Holding the policy rate and inflation fixed,
the stress period still adds about 8.6 points. The result holds when the spread
is measured with fitted zero rates. Two details sharpen the reading:

1. The wider window starting in 2019 gives a much weaker result. In 2019 the
   *whole* curve rose: bills reached 27–29%, close to the bonds. The spread
   widened only *after* the default, when bill yields fell back (BoZ eased and
   banks had liquidity) and long yields stayed above 30%. So the premium is
   specific to duration in the post-default period, not to "Zambian risk" in
   general.
2. Without the stress dummy, the policy rate seems to *narrow* the spread
   (−1.06). That coefficient disappears once stress is controlled for. It was
   picking up the fact that policy was loose (8–9%) during the default years.

**Competing explanations.** A high long-end premium after 2020 could reflect
(a) default or inflation-tax risk on local debt (the Du–Schreger channel),
(b) heavy bond *supply* as the government financed deficits domestically while
cut off from external markets, (c) non-resident investors leaving, or (d) BoZ
holding short rates low through liquidity support. These data cannot separate
(a) from (b) and (c). Doing so would need issuance volumes by tenor and holdings
by investor type (only bank totals are public). The narrowing to about 3–4.5
points in 2025–2026 coincides with the exchange, IMF reviews, disinflation and,
from January 2026, the removal of limits on foreign purchases (Zambia Monitor,
20 Feb 2026). It is consistent with all four explanations.

### H3. The expectations hypothesis

**Table 5. Campbell–Shiller regression: y₁(t+12) − y₁(t) = a + b·2(y₂(t) − y₁(t))**

| Version | b | SE (HAC, 12 lags) | t (b = 1) | R² | n |
|---|---|---|---|---|---|
| Observed yields, 2013–2026 | **−0.35** | 0.14 | −9.4 | 0.18 | 151 |
| Observed yields, 2013–2019 | −0.10 | 0.09 | −12.2 | 0.01 | 82 |
| Nelson–Siegel zero rates | −0.48 | 0.32 | −4.6 | 0.14 | 150 |

**Interpretation.** Under the EH, b = 1. Every version rejects it decisively.
The coefficient is also *negative*: when the 2-year yield was far above the bill
yield, bill yields tended to *fall* over the next year. Expected short rates
therefore do not explain the curve's slope. A time-varying premium does. Steep
curves appeared when risk was high (2020–2023), and that risk then eased.
This matches the US evidence in direction but is stronger. For a practitioner
it means the Zambian curve should not be read as a market forecast of the
policy rate. "Forward rates imply BoZ will hike" is the wrong inference.

**Caveats.** The 2-year yield is a coupon-bond yield, not a zero rate. The
12-month windows overlap, which the HAC errors address but which leaves the
effective sample small. The regression is dominated by a few large episodes.

## 7. Interest-rate risk (RQ3 and H4)

### 7.1 How big are Zambian rate shocks?

**Table 6. 12-month changes in auction yields, 2013–2026 (bp)**

| Tenor | Std. dev. | 5th pct | Median | 95th pct | Share of months with |Δ| > 200 bp |
|---|---|---|---|---|---|
| 364-day | 530 | −1,060 | 30 | 705 | 60% |
| 2-year | 601 | −1,240 | 20 | 993 | 40% |
| 5-year | 605 | −1,085 | 100 | 1,133 | 60% |
| 10-year | 446 | −775 | −13 | 614 | 60% |
| 15-year | 453 | −751 | 2 | 550 | 50% |

*Source: `results/historical_12m_shocks.csv`.*

A ±200 bp move, a severe stress test in most markets, is an ordinary year in
Zambia. The Basel 400 bp cap sits below the 95th percentile of 12-month rises at
every tenor. Given thin and managed auctions, these figures
probably *understate* true volatility (Section 9).

### 7.2 Scenario analysis for a GRZ bond portfolio

These are illustrative portfolio scenarios. Commercial banks' actual GRZ bond
holdings by maturity are not publicly available, so the kwacha losses below
apply assumed tenor mixes to banks' published total holdings (K39.9 billion).
They are not estimates of any bank's actual loss.

The portfolio holds the tenor mix of the outstanding stock in October 2026
(2y 3.6%, 3y 9.0%, 5y 15.5%, 7y 13.9%, 10y 29.7%, 15y 28.4%), priced as par bonds
at the 20 November 2026 auction yields. The 5-year, not offered, is read from the
fitted curve at 13.70%. Portfolio modified duration is 4.62 and convexity is 34.6.

**Table 7. Portfolio value change under yield scenarios**

| Scenario | Avg shift | Exact (full repricing) | Duration only | Duration + convexity | Duration error | Loss on banks' K39.9 bn (K bn) |
|---|---|---|---|---|---|---|
| Parallel +100 bp | +100 | −4.45% | −4.62% | −4.45% | −0.17 pp | 1.8 |
| Parallel −100 bp | −100 | +4.80% | +4.62% | +4.80% | −0.18 pp | −1.9 (gain) |
| Parallel +200 bp | +200 | −8.59% | −9.24% | −8.55% | −0.65 pp | 3.4 |
| Parallel +400 bp (Basel cap) | +400 | −16.04% | −18.49% | −15.72% | −2.45 pp | 6.4 |
| Bear steepener (+100 → +400 bp) | +250 | −13.22% | −15.13% | −12.97% | −1.91 pp | 5.3 |
| Bull flattener (−300 → −100 bp) | −200 | +7.22% | +6.86% | +7.21% | −0.36 pp | −2.9 (gain) |
| PC1 shock, +2 s.d. over 12 months | +548 | −19.00% | −22.39% | −18.51% | −3.39 pp | 7.6 |
| **Historical worst 12 months (Apr 2018–Apr 2019)** | **+877** | **−21.59%** | **−27.50%** | **−20.27%** | **−5.91 pp** | **8.6** |

*Source: `results/portfolio_scenarios.csv`. Bank losses assume banks hold the
same tenor mix as the outstanding stock, valued as new par bonds (see 7.3 for
how much that assumption matters).*

**Interpretation.**
* *H4 is supported.* Duration alone errs by 0.2 points for a 100 bp move and by
  5.9 points for the historical shock. The error is always in the same
  direction: it overstates losses and understates gains, because the
  price–yield curve is convex (`figures/price_yield_convexity.png`). Adding
  convexity cuts the historical-shock error from 5.9 to 1.3 points. For Zambian
  shock sizes, duration-only risk reports are not good enough, and full
  repricing is cheap enough to be standard.
* *Size relative to banks.* Under the historical scenario banks would lose about
  K8.4–9.4 billion of economic value (K8.6 billion in Table 7; the range comes
  from Section 7.3). Whether this threatens solvency depends on
  bank capital and on accounting. Bonds held at amortised cost (IFRS 9
  "hold to collect") do not show the loss in profit or capital immediately. It
  appears only if the bank must sell, for example to meet deposit outflows. This
  is how Silicon Valley Bank failed in 2023 with "safe" government bonds.
  Bank-level capital and accounting data are not public, so this report sizes the
  exposure but does not judge solvency.
* *Who benefits from cuts.* The mirror image explains 2026. The same convexity
  that cushions losses makes gains larger than duration predicts. Holders of long
  GRZ bonds through the 2025–2026 rally gained more than a linear model would show.

### 7.3 How much does the holding assumption matter?

Table 7 makes two simplifications. It uses the tenor mix of *all* outstanding
bonds, because banks' own mix is not published. And it values each tenor as a
new par bond with its full original life, although a "10-year" bond sold in 2019
has only about three years left. The second simplification overstates duration.

To test both, `scripts/06_robustness.py` repeats the scenarios for (a) three
alternative tenor mixes and (b) the 279 bonds actually sold at the 2017–2026
auctions and still outstanding, each priced with its real coupon and remaining
maturity off the November 2026 curve. These bonds have K134 billion of face
value, 63% of the K212 billion outstanding; bonds sold before 2017 are not in the
parsed auction files and would have shorter remaining lives still.

**Table 7b. Scenario returns and losses on banks' K39.9 bn under different holdings**

| Holdings assumed | Mod. duration | +400 bp | Loss (K bn) | Worst 12m (+877 bp) | Loss (K bn) |
|---|---|---|---|---|---|
| Baseline (Table 7): outstanding mix, new par bonds | 4.62 | −16.0% | 6.4 | −21.6% | 8.6 |
| Bonds actually sold 2017–2026, real coupons and remaining life | 3.30 | −11.7% | 4.7 | −21.0% | 8.4 |
| Equal weight across 2–15 years | 3.85 | −13.6% | 5.4 | −22.7% | 9.0 |
| Short-heavy (60% in 2–3 years) | 2.99 | −10.9% | 4.3 | −23.6% | 9.4 |
| Long-heavy (60% in 10–15 years) | 4.69 | −16.3% | 6.5 | −21.2% | 8.4 |

*Source: `results/portfolio_tenor_mix_sensitivity.csv`.*

Two conclusions follow:

* For a **parallel** shock, the holding assumption matters a lot. The baseline
  overstates duration by about 40% relative to the bonds actually issued, so the
  +400 bp loss is better stated as a range, K4.7 to 6.4 billion.
* For the **historical** shock, it hardly matters: K8.4 to 9.4 billion in every
  case. The 2018–2019 move raised 2- and 3-year yields far more than 10- and
  15-year yields, so short-heavy books lose as much as long-heavy ones. That is
  itself a useful point for a bank treasurer: shorter bonds were not a hedge in
  Zambia's worst year.

## 8. Has duration risk been rewarded?

![Cumulative real returns](../figures/cumulative_returns.png)

**Table 8. Annualised returns, February 2013 – October 2026 (constant-maturity par bonds vs rolling 364-day bills)**

| Asset | Nominal | Real (CPI) | In US$ | Volatility | Excess over bills | t-stat | Max drawdown |
|---|---|---|---|---|---|---|---|
| 364-day bills | 20.8% | 8.4% | 9.7% | 1.5% | – | – | 0% |
| 2-year | 21.4% | 9.0% | 10.3% | 6.8% | 0.8 pp | 0.4 | −10.2% |
| 5-year | 25.0% | 12.1% | 13.5% | 12.4% | 4.2 pp | 1.3 | −19.4% |
| 10-year | 26.4% | 13.5% | 14.9% | 15.7% | 5.9 pp | 1.4 | −20.7% |
| 15-year | 26.3% | 13.3% | 14.7% | 13.8% | 5.4 pp | 1.4 | −27.2% |

**By sub-period, 10-year bond excess return over bills (pp per year):**
2013–2018: −3.3 · 2019–2021: +5.6 · 2022–2023: +9.2 · 2024–Oct 2026: **+23.1**
(`results/holding_period_returns.csv`).

**Interpretation.**
* On average long bonds paid 4–6 points a year more than bills. That is a
  positive ex-post term premium, in line with H2's evidence of a sizeable
  risk premium. With t-statistics around 1.3–1.4 it is **not statistically
  distinguishable from zero**. Because carried-forward yields make monthly
  returns autocorrelated, the table file also reports Newey–West t-statistics
  (12 lags), which are lower again (0.9–1.2 for the 5- to 15-year bonds). Thirteen years of very volatile returns are too
  few to prove a premium exists.
* The premium was not earned steadily. In 2013–2018, a period of rising yields,
  bonds lost to bills. Most of the full-sample excess comes from 2024–2026, a
  one-off re-pricing as default risk receded. This is a "peso problem": an
  investor in 2021 could not know that restructuring would succeed. A sample
  that ends after a successful restructuring makes bonds look better than
  the ex-ante risk justified. Had restructuring failed, the same table would show
  large losses.
* Real returns were positive for every asset (8–13% a year). Measured in dollars,
  annual kwacha depreciation of about 10% (K5.40 to K20.23 per US$) cut returns
  roughly in half. In 2024–2026 the kwacha's appreciation (from K27.89 at the end
  of 2024) *added* to dollar returns: 10-year bonds returned 57% a year in dollars.

**Supplementary: carry versus depreciation (uncovered interest parity).** This
looks at the same reward question from a dollar-based investor's side. Over 155 months, the
364-day kwacha yield exceeded the US 1-year yield by 17.6 points on average.
Average 12-month depreciation was 13.1%. A dollar investor in bills earned an
excess of about 9.1 points a year, but positive in only 54% of months. The UIP
regression slope is 0.26 (SE 0.96, R² 0.004), so the rate differential has no
detectable power to predict depreciation. The data cannot reject either UIP
(slope 1) or a random walk (slope 0). The high average carry came with crash risk:
the 2015 and 2020 depreciations wiped out years of carry within months.

## 9. Critical discussion and limitations

1. **Auction yields are partly managed prices.** This is the most important
   caveat. When demand is weak the issuer can reject bids or allot tiny amounts
   rather than accept higher yields. In 2019, long-bond bids were 0.1 times the
   amount offered. In November 2026, after long yields had fallen 3–3.5 points in
   a year, the 7, 10 and 15-year re-issues drew bids of 4–8% of the amount
   offered, but cut-off yields were left unchanged from September. The published
   yield then understates where the market would clear, and the true shock and
   loss in Tables 6–7 would be larger. Removing auctions below K1 million
   (Section 3) deals with the most extreme cases only.
2. **Tenor labels hide maturity drift.** Re-openings mean a "10-year" yield may
   refer to a bond with 8–9 years left. This adds noise to curve fits and biases
   the long end slightly.
3. **Carried-forward yields before 2022** make the series smoother than reality
   and shift changes to the month of the next auction. This understates monthly
   volatility and creates spurious autocorrelation in returns.
4. **Return approximation.** Monthly returns use duration and convexity of a par
   bond and ignore roll-down and reinvestment timing. With 200–1,000 bp moves,
   third-order effects are small relative to the first two (the scenario results
   show duration + convexity within 1.3 points even for +877 bp).
5. **No secondary-market prices, no investor-level holdings.** Banks' tenor mix
   is not published, so bank losses are shown as a range across holding
   assumptions (Section 7.3). Bank capital and accounting treatment are not
   public, so solvency effects are not estimated.
6. **Short, crisis-rich sample.** Fifty-odd quarters containing one default and
   one restructuring cannot pin down a term premium or a policy elasticity
   precisely. The tests are informative mainly through their direction and the
   size of the stress effect, not their decimals.

## 10. Conclusions

* **RQ1.** BoZ's pricing convention can be reproduced: calculated prices
  reconcile with published cut-off prices for 93% of first observed sales of an
  ISIN in the sample, and to within 3 bp for the November 2026 re-issues. The November 2026 re-issues are premium callable
  bonds, so yield to worst (yield to the first call date) is the relevant yield,
  0.4–0.9 points below the quoted yield. At 15–17% yields, durations are short
  (5–6 years even at 20-year maturity).
* **RQ2.** The bill market follows the BoZ Policy Rate; the long end does not.
  After the 2020 default the 10-year yield stood 6–9 points further above the
  bill yield than policy and inflation explain, for every window starting after
  mid-2020, and the gap only closed in 2025. The timing points to a sovereign-risk
  premium, but supply, foreign exits and low bill rates cannot be ruled out. The
  slope of the curve does not forecast policy rates.
* **RQ3.** Rate risk is large: one year in two brings a move above 200 bp, and the
  worst observed year would cost about a fifth of a bond portfolio's value
  (K8.4–9.4 billion for banks under every holding assumption tested; these are
  illustrative scenarios, because banks' holdings by maturity are not published). A +400 bp
  parallel shock would cost K4.7–6.4 billion, depending on banks' unpublished
  tenor mix.
  Duration-only measures overstate such losses by up to 6 points. Duration risk
  earned 4–6 points a year over bills on average, but unevenly and not
  significantly, and largely from the 2024–2026 re-pricing.

## 11. Recommendations

These follow from the evidence above and are specific to the Zambian market.

**For bank treasurers and ALM committees**
1. Stress the bond book with Zambian-sized shocks: at least the historical worst
   12-month move (+877 bp on average in 2018–2019) alongside the Basel +400 bp.
   Use full repricing, not duration alone.
2. Model callable re-issues to the call date. Report yield to worst and exclude
   upside beyond par on bonds that can be called.
3. Do not treat bills and bonds as one rate factor. The PCA shows they move
   partly independently, so a bill-funded long-bond position carries spread risk
   as well as level risk.
4. Track the economic value of bonds held at amortised cost, because the loss in
   Table 7 is real even when accounting does not show it.

**For the Bank of Zambia (as supervisor)**
5. Calibrate supervisory IRRBB shocks to kwacha history. The 400 bp cap is below
   the 95th percentile of 12-month rises at every tenor.
6. Publish more market data: bid-to-cover and allotment by tenor in the
   statistics workbook, a secondary-market yield series from LuSE trades, and
   holdings by investor type. Each would reduce the measurement problems listed
   in Section 9.

**For the Ministry of Finance and National Planning (as issuer)**
7. When long-tenor auctions are heavily undersubscribed (November 2026: bids of
   4–8% of the amount offered), publish the reason and the plan, such as a
   reduced offer or a shift to shorter tenors. Holding yields fixed protects
   the cost of borrowing in the short run, but it weakens the auction yield as a
   price signal that banks, pension funds and the BoZ rely on.
8. Weigh the call option explicitly. It lowers expected borrowing cost if rates
   fall, but investors price it. Pricing the call (as in Section 4.2) shows how
   much yield the government pays for that flexibility.

**For investors**
9. Recognise that the 2024–2026 bond returns are not a guide to future
   returns. They reflect a one-time fall in sovereign risk. At November 2026
   yields (14.5% on 10-year bonds) and October 2026 inflation (6.3%, the latest
   CPI in the data), the forward-looking real
   yield is about 8 points before tax, and the after-tax yield is 2.4–3.4 points
   lower again.

## References

See `docs/RESEARCH_DESIGN.md` for the full list. Data sources are documented in
`docs/DATA_SOURCES.md`.
