# Research design

## 1. Research problem

Zambian government (GRZ) bonds are the largest single asset class in the
Zambian financial system. At the end of October 2026 the Bank of Zambia (BoZ)
reported K212 billion (face value) of GRZ bonds outstanding, of which
commercial banks held about K40 billion, alongside K23 billion of Treasury
bills (BoZ Fortnightly Statistics, sheets "Government Bond Transactions" and
"Banking system claims on GRZ"). Pension funds, insurers and, since early 2026,
more foreign investors also hold them.

Between 2013 and 2026 these bonds went through almost every stress a
fixed-income market can face: a currency and inflation shock (2015–2016), a
fiscal crisis in which auctions failed (2018–2020), a sovereign default on the
Eurobonds (November 2020), an IMF programme (approved August 2022), a debt
restructuring (Eurobond exchange settled June 2024), and then a sharp
disinflation and rally (2025–2026) in which 10-year auction yields fell from
about 26% to 14.5%.

Holders of these bonds need to know three things: what a bond is worth, how much
its value can change when yields move, and whether the extra yield on long bonds
has paid for that risk. Those questions are routine in deep markets with
continuous prices. In Zambia they are harder, because there are few secondary
market prices, auction yields are partly managed by the issuer, and yield moves
of 500–1,000 basis points in a year are common.

## 2. Objective and research questions

**Overarching objective.** To establish what GRZ bonds are worth, how much their
value can change when yields move, and whether holding long bonds has been
rewarded, using only public Bank of Zambia data. The three questions below are
the supporting objectives; every analysis in the repository answers one of them.

* **RQ1 (valuation).** Can GRZ bonds be valued accurately from public auction
  data, and what do yield, duration, convexity and the call feature imply about
  the bonds sold in November 2026?
* **RQ2 (term structure).** What shape has the GRZ yield curve taken since 2013,
  and what drives the short and long ends: the BoZ Policy Rate, inflation, or
  sovereign risk?
* **RQ3 (risk and return).** How large is the interest-rate risk of a GRZ bond
  portfolio, how good are duration-based risk measures for Zambian-size shocks,
  and has duration risk been rewarded?

## 3. Theory

**Present value and yield.** A bond's price is the present value of its coupons
and principal. The yield to maturity is the single discount rate that equates
that present value to the price. GRZ bonds pay semi-annual coupons and the BoZ
quotes yields compounded semi-annually (prospectus for auction 08/2026/BA).

**Duration and convexity.** Modified duration is the percentage price change for
a small change in yield (Macaulay, 1938). Convexity is the second-order term.
Duration alone overstates losses when yields rise and understates gains when
they fall. The error grows with the square of the yield change, so it matters
most where shocks are large. Redington (1952) used duration matching to
immunise a portfolio, which is the basis of asset-liability management.

**Term structure.** Under the expectations hypothesis (EH), a long rate is the
average of expected future short rates plus a constant term premium. The slope
of the curve should then forecast changes in short rates one-for-one (Campbell
and Shiller, 1991; Fama and Bliss, 1987). If the premium varies over time, for
example with inflation uncertainty or sovereign credit risk, the slope partly
measures that premium instead.

**Sovereign risk in local currency.** A government that borrows in its own
currency can in principle print money to pay. Even so, local-currency spreads
contain a credit-risk component (Du and Schreger, 2016). When banks hold large
amounts of their own sovereign's debt, the sovereign's risk becomes the banks'
risk (Gennaioli, Martin and Rossi, 2014).

**Parametric curves.** The Nelson–Siegel (1987) model describes the whole curve
with level, slope and curvature factors. Diebold and Li (2006) re-interpret the
three coefficients as time-varying factors. Litterman and Scheinkman (1991)
showed that three principal components explain most US bond return variation.
In thin frontier markets the simpler Nelson–Siegel model is often preferred to
Svensson's (1994) extension. Ntawiratsa et al. (2023) reach that conclusion for
Burundi.

## 4. Hypotheses

| | Hypothesis | Test | What would reject it |
|---|---|---|---|
| H1 | Policy transmission: GRZ yields move with the BoZ Policy Rate and inflation, more strongly at the short end | Quarterly changes in the 364-day, 5-year and 10-year yields regressed on changes in the policy rate and inflation (Newey–West errors) | Policy coefficient near zero for the short end |
| H2 | Sovereign risk premium: the 10y–1y spread was wider in the default-to-restructuring period than the policy rate and inflation imply | Spread on policy rate, inflation and a stress dummy for 2020Q4–2024Q2 | Stress coefficient near zero |
| H3 | Expectations hypothesis: the 2y–1y spread predicts the 12-month change in the 1-year yield with slope 1 | Campbell–Shiller regression with HAC (12 lags) | Slope coefficient significantly different from 1 |
| H4 | Duration is not enough: for historical Zambian shocks, duration-only risk estimates have large errors that convexity largely corrects | Full repricing vs first- and second-order approximations under parallel, Basel-style, historical and principal-component shocks | Duration-only errors that are small relative to the loss |

Supplementary questions: whether long bonds earned more than rolling bills
(realised excess returns by sub-period), and whether high kwacha yields have
compensated foreign investors for depreciation (uncovered interest parity
regression, Fama, 1984).

## 5. Methodology and why it fits

1. **Data from the issuer's own records.** I use the BoZ weekly yield series
   (2000–2026) and 100+ auction result files. This is the only long, public,
   tenor-by-tenor price record for GRZ bonds. Secondary-market quotes from the
   Lusaka Securities Exchange are sparse and not available as a public time
   series.
2. **Pricing engine reconciled with published prices.** Before using any valuation
   formula, I reconcile its prices with the cut-off prices BoZ published for 372
   auction allotments. Unit tests pin the formulas to textbook identities.
3. **Nelson–Siegel fitted to mixed instruments.** Bills are matched as zero
   rates. Bonds are matched in price space, using their actual coupons (9–14%
   before 2024, at-par after), with errors scaled by price × duration so they
   read as yield errors. This avoids treating deep-discount bond yields as par
   yields.
4. **Hypothesis tests in changes, with HAC standard errors.** Yields and policy
   rates are highly persistent, so regressions in levels risk being spurious.
   H1 uses quarterly changes. H2 is in levels because the question is about the
   level of the spread; it is read as a conditional difference in means, not a
   structural model. H3 uses overlapping 12-month changes, so Newey–West errors
   with 12 lags are needed.
5. **Full repricing for risk.** Scenario losses are computed by repricing every
   bond, and then compared with duration and duration-plus-convexity
   approximations. Shock sizes come from Basel guidance and from Zambia's own
   history (worst 12-month move, first principal component).

## 6. Scope and what this design cannot establish

* The regressions describe conditional associations. Policy-rate changes respond
  to the same shocks that move yields, so the H1 coefficients are not causal
  effects of monetary policy.
* Auction cut-off yields are what the issuer accepted, not necessarily where the
  market would clear. This is the central limitation and is examined
  explicitly in the report rather than assumed away.
* No estimate of a model-based term premium (e.g. an affine model) is attempted.
  The data are too short and too irregular to identify one credibly.

## References

* Basel Committee on Banking Supervision (2016). *Standards: Interest rate risk in the banking book*. BIS, April 2016 (d368). Shock calibration in Basel Framework SRP98, Table 3.
* Campbell, J.Y. and Shiller, R.J. (1991). Yield spreads and interest rate movements: a bird's eye view. *Review of Economic Studies*, 58(3), 495–514.
* Diebold, F.X. and Li, C. (2006). Forecasting the term structure of government bond yields. *Journal of Econometrics*, 130(2), 337–364.
* Du, W. and Schreger, J. (2016). Local currency sovereign risk. *Journal of Finance*, 71(3), 1027–1070.
* Fama, E.F. (1984). Forward and spot exchange rates. *Journal of Monetary Economics*, 14(3), 319–338.
* Fama, E.F. and Bliss, R.R. (1987). The information in long-maturity forward rates. *American Economic Review*, 77(4), 680–692.
* Gennaioli, N., Martin, A. and Rossi, S. (2014). Sovereign default, domestic banks, and financial institutions. *Journal of Finance*, 69(2), 819–866.
* Litterman, R. and Scheinkman, J. (1991). Common factors affecting bond returns. *Journal of Fixed Income*, 1(1), 54–61.
* Macaulay, F.R. (1938). *Some Theoretical Problems Suggested by the Movements of Interest Rates, Bond Yields and Stock Prices in the United States since 1856*. NBER.
* Nelson, C.R. and Siegel, A.F. (1987). Parsimonious modeling of yield curves. *Journal of Business*, 60(4), 473–489.
* Ntawiratsa, R., Niyukuri, D., Irakoze, I. and Nkurunziza, M. (2023). Modeling the yield curve of Burundian bond market by parametric models. arXiv:2310.00321.
* Redington, F.M. (1952). Review of the principles of life-office valuations. *Journal of the Institute of Actuaries*, 78(3), 286–340.
* Svensson, L.E.O. (1994). Estimating and interpreting forward interest rates: Sweden 1992–1994. NBER Working Paper 4871.

Context sources (events): IMF Press Release 22/297 (31 Aug 2022, ECF approval);
IMF Press Release 24/242 (26 Jun 2024: Eurobond agreement 25 Mar 2024, exchange
settled 11 Jun 2024, OCC MoU Oct 2023); Al Jazeera, "Zambia to default on
foreign debt, finance minister says" (13 Nov 2020); Zambia Monitor, "Zambia's
local bond market leads Africa with 25% returns" (20 Feb 2026, on the lifting of
restrictions on foreign purchases before the 23 Jan 2026 auction).
