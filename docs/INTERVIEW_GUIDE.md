# Interview guide: Zambian government bond valuation project

Use this to explain and defend the project. Each section gives the
30-second version, the concepts you must be able to explain without notes, and
quiz questions with model answers. Cover the answers, answer out loud, then check.

---

## 1. The 30-second pitch

> "I built a fixed-income analysis of Zambian government bonds from Bank of
> Zambia data: 26 years of weekly auction yields and about 100 auction result
> files. I first reconciled my calculated prices with BoZ's own published
> prices: they match for 220 of 236 first observed sales of a bond in my sample. Then I fitted yield curves, tested what
> drives them, and stress-tested a bond portfolio. The main findings: the short
> end follows the policy rate, but the long end does not. After the 2020 default
> the long end stood 6 to 9 points further above bills than policy and inflation
> explain, which fits a sovereign-risk premium, though I can't rule out supply
> effects. The slope of the curve does not forecast rates. And Zambia's worst
> year of rate moves would cost banks about K8.4 to 9.4 billion on their bond
> holdings, whatever tenor mix I assume. With shocks that size, duration alone
> overstates losses by about 6 points, so convexity and full repricing matter."

---

## 2. Concepts you must own

| Concept | One-line definition | Where it shows up |
|---|---|---|
| Yield to maturity | The single discount rate that makes PV of cash flows = price | Every valuation |
| Clean vs dirty price | Dirty = clean + accrued interest; you pay dirty | Nov 2026 re-issues (accrued 2.4–4.8) |
| Premium / discount | Coupon > yield → price > 100; coupon < yield → price < 100 | Pre-2024 bonds at 40–90; 2026 re-issues at 111–117 |
| Macaulay duration | PV-weighted average time to cash flows (years) | Risk table |
| Modified duration | % price change per 1 point (100 bp) yield change = Macaulay / (1 + y/2) | Portfolio D = 4.62 |
| DV01 | Kwacha value change for 1 bp | K0.17–0.63 m per K1 bn face |
| Convexity | Curvature of price–yield; makes gains > losses for equal moves | Duration error up to 5.9 pp |
| Yield to call / to worst | Yield if the issuer redeems at the call date; take the lowest | 7-year: 12.85% vs 13.75% |
| Negative convexity | A call caps price gains when yields fall | GRZ 7/10/15y re-issues |
| Expectations hypothesis | Long rate = average expected short rates + constant premium | H3, rejected |
| Term premium | Extra yield for holding long bonds | H2 spread, Section 8 returns |
| Nelson–Siegel | 3-factor curve: level, slope, curvature | Curve fits |
| PCA of yields | Statistical factors behind curve moves | PC1 only 51% in Zambia |
| HAC (Newey–West) SEs | Standard errors robust to autocorrelation and heteroskedasticity | All regressions |
| UIP | High-yield currency should depreciate by the rate gap | Carry analysis |
| IRRBB | Interest rate risk in the banking book (Basel) | +400 bp cap |

---

## 2b. The key methods in plain terms

Each method: what it does, why it is here, how it works, what it showed, its
limits, and a one-line interview answer.

**Bond pricing and yield to maturity.** *What:* turns a coupon, a maturity and a
yield into a price. *Why:* every other result depends on prices being right.
*How:* discount each semi-annual coupon and the principal at y/2 per half-year;
the yield is the rate that makes that sum equal the price (found by root-finding).
*Result:* reconciles with BoZ's published price for 93% of first observed sales of an ISIN in the sample; re-checked
with the textbook annuity formula in the audit. *Limits:* re-openings need the
exact settlement and coupon dates, so they do not match exactly. *Say:* "I
reconciled my pricer with the central bank's published prices before trusting
anything built on it. It uses BoZ's own yields, so it checks the convention; it is
not a forecast."

**Duration and convexity.** *What:* duration is the % price change for a 1-point
yield change; convexity corrects for the curve in the price–yield line. *Why:*
the standard way banks measure rate risk. *How:* PV-weighted time to cash flows,
divided by (1 + y/2); convexity is the second derivative. *Result:* for Zambian-size
moves duration alone overstates losses by up to 6 points. *Limits:* both are
approximations; full repricing is exact. *Say:* "Duration is a tangent line; with
800 bp moves the curve bends away from it."

**Nelson–Siegel curve.** *What:* a smooth curve with three factors (level, slope,
curvature) fitted to bill and bond yields. *Why:* to get a yield for any maturity
and a zero-coupon curve. *How:* least squares on price errors scaled by duration,
with the decay parameter chosen on a grid. *Result:* average error about 1 point,
mostly where bills meet bonds; used only for robustness and one interpolated
yield. *Limits:* a smooth curve can't fit a segmented market. *Say:* "The errors
tell you bills and bonds are partly separate markets."

**Regression with Newey–West (HAC) errors and a period dummy.** *What:* tests
whether the term spread was higher in a period, holding policy and inflation
fixed. *Why:* to test H2. *How:* OLS; HAC standard errors because quarterly
spreads are persistent. *Result:* +8.6 points, robust to window choice once the
window starts after mid-2020. *Limits:* a dummy measures a period, not a cause.
*Say:* "It's a conditional difference in means; the cause is my interpretation."

**Scenario analysis with full repricing.** *What:* revalues a portfolio after a
yield shock. *Why:* this is what IRRBB stress tests do. *How:* reprice each bond
at its new yield and compare. *Result:* worst-year loss K8.4–9.4 bn for banks
under every holding assumption. *Limits:* banks' actual holdings and accounting
are not public. *Say:* "I show a range because the holdings aren't published."

---

## 3. Quiz: valuation

**Q1. A 10-year GRZ bond has a 13% coupon and BoZ sold it at a 27.75% yield. Why is its price about 50.8, and how did you check it?**
> Coupon is far below the required yield, so the bond must sell at a deep
> discount. The investor's return comes partly from the price rising to 100 at
> maturity. I priced it with semi-annual compounding over 20 periods and got
> 50.8002, exactly BoZ's published cut-off price (auction 06/2023/BA). That
> confirmed BoZ's convention before I relied on my engine.

**Q2. Why did your model fail to match BoZ prices for re-openings?**
> A re-opening sells more of an existing ISIN, which has less than its nominal
> tenor left. I priced it with the full tenor on purpose, as a test. 0% matched,
> which confirms the bonds really are re-openings. It also shows that BoZ's
> "10-year yield" is often a 9-something-year yield, a measurement issue for
> curve fitting.

**Q3. The 15-year re-issue in November 2026 has a 17.59% coupon and a 15.45% yield. What should an investor watch out for?**
> It is a premium bond (dirty price about 117) and the government can call it
> at par after 60% of its life. If yields stay low the government will call, so
> the right yield is yield to worst: 15.04% to August 2035. The call also
> creates negative convexity: upside is capped when yields fall.

**Q4. Why is the 20-year bond's duration (5.66) barely higher than the 15-year's (5.36)?**
> At 17% yields, cash flows after year 15 have very small present values, so
> they add little to the weighted-average time. The limit is a perpetuity,
> whose Macaulay duration is (1 + y/2)/y, about 6.4 years at 17%. High yields
> compress duration.

**Q5. What is the difference between clean and dirty price, and which did BoZ publish?**
> Dirty (full) price = clean price + accrued interest since the last coupon.
> The buyer pays dirty because they receive the full next coupon. BoZ
> published the cut-off *dirty* price (e.g. 111.6564 for the 7-year).

**Q6. How does the 20% withholding tax change your view of a bond?**
> It takes 20% of every coupon, so the after-tax yield on a par bond is about
> 0.8 × coupon (17% → 13.6%). Price accretion on discount bonds is not hit by a
> coupon withholding tax, so low-coupon bonds can be more tax-efficient at the
> same pre-tax yield. I flag that as a hypothesis, not something I tested.

---

## 4. Quiz: yield curve and hypotheses

**Q7. Your Nelson–Siegel fits have errors of about 1 percentage point. Isn't that a bad model?**
> In a liquid market, yes. Here it tells us something about the market. I
> confirmed the code recovers a known curve to within 1 bp (unit test), so the
> error is in the data. Bills and bonds are priced by different investors,
> tenors are sometimes sold in tiny amounts, and "10-year" mixes different
> remaining maturities. The curve is not smooth, and anyone using a fitted curve
> to value a book should know it.

**Q8. Why did you fit bonds in price space rather than just fitting their yields?**
> Before 2024 GRZ bonds had 9–14% coupons and sold at 40–90. Treating their
> yields as par yields ignores the coupon effect. I priced each bond with its
> real coupon off the fitted discount curve and scaled the price error by
> price × duration, so it reads as a yield error.

**Q9. The 364-day yield moves 0.92 for each 1-point policy change, but the 10-year doesn't. Why?**
> Bills are a money-market instrument held by banks managing liquidity, and they
> track the policy rate. The 10-year price is dominated by sovereign and fiscal
> risk. After 2020 the policy rate was being raised while long yields fell
> because default risk was receding, which even produced a *negative*
> coefficient. That is an omitted-variable problem, not evidence that hikes cut
> long yields.

**Q10. Is the 8.6-point "stress" effect causal?**
> No. It is a conditional difference in means between the default-to-restructuring
> quarters and other quarters, holding the policy rate and inflation fixed. It
> could reflect default risk, heavy domestic bond supply, foreign investors
> leaving, or BoZ keeping bill rates low. The data cannot separate them. I'd need
> issuance by tenor and holdings by investor type.

**Q11. Why does the stress effect disappear when you start the window in 2019?**
> In 2019 the whole curve rose: bills reached 27–29%, close to bonds. The spread
> only widened after the default, when bill yields fell back and long yields
> stayed above 30%. So the premium is specific to duration after the default.

**Q11b. Didn't you just pick the window that gives the biggest number?**
> I picked it from events, the default and the exchange settlement, before
> estimating. Then I checked: I re-ran the regression for 132 combinations of
> start and end quarters. Every window starting from mid-2020 gives 6.3 to 9.3
> points and is significant. Windows starting in 2019 are weaker, for the reason
> in Q11. I also slid a window of the same length across the whole sample:
> before 2019 the effect is about −4 points. One thing the check changed: the wide
> spread did not end at the June 2024 exchange, it lasted into 2025, so I no
> longer describe it as "default to exchange".

**Q12. Explain your expectations-hypothesis test and what b = −0.35 means.**
> Under the EH, 2 × (2y − 1y) is the expected change in the 1-year rate over a
> year, so regressing the actual change on it should give b = 1. I got −0.35,
> 9 standard errors below 1. Steep curves were followed by *falling* short rates.
> The slope measures a time-varying risk premium, not rate expectations. You
> should not read the Zambian curve as a forecast of BoZ policy.

**Q13. Why HAC standard errors, and why 12 lags in H3?**
> Each 12-month change overlaps the next 11, so errors are mechanically
> autocorrelated. OLS standard errors would be far too small. Newey–West with
> lags equal to the overlap corrects for that.

**Q14. Why regress changes in H1 but levels in H2?**
> Yields and the policy rate are very persistent (near unit roots), so a levels
> regression of one on the other risks spurious correlation. H1 is about
> co-movement, so changes are right. H2 asks whether the *level* of the spread
> differed in a period, so it is a difference-in-means with controls, read
> descriptively and with HAC errors.

**Q15. What does PCA tell you here that is different from the US?**
> In Litterman and Scheinkman's US data, a single level factor explains most
> moves. In Zambia PC1 explains only 51%, and PC2 is the 364-day bill moving
> on its own. Bills and bonds behave like partly separate markets, so one rate
> factor or bill-based hedges would work poorly.

---

## 5. Quiz: risk and returns

**Q16. Portfolio duration is 4.62. Estimate the loss for +400 bp, then correct it.**
> Duration only: −4.62 × 4% = −18.5%. Add convexity: +½ × 34.6 × 0.04² = +2.8%,
> so about −15.7%. Full repricing gives −16.0%. Duration alone overstates the loss
> by 2.5 points.

**Q17. Why is the duration error always in the same direction?**
> The price–yield curve is convex, so the tangent line (duration) lies below it
> everywhere. It overstates losses when yields rise and understates gains when
> they fall. The error grows with the square of the move.

**Q18. Why use Zambia's historical worst 12 months as a scenario instead of just Basel's 400 bp?**
> Because a 200 bp move happens in about half of all years in Zambia and
> 12-month rises above 400 bp occur at every tenor at the 95th percentile. The
> worst year (Apr 2018–Apr 2019) averaged +877 bp, costing about 21–24%, or
> K8.4–9.4 bn on banks' holdings. A stress test should reflect the local distribution.

**Q18b. You don't know what banks hold. How can you put a kwacha number on their loss?**
> I can't pin it down, so I give a range. My first version treated every bond as
> a new par bond with its full original tenor, which overstates duration, because
> a "10-year" bond sold in 2019 has about three years left. So I rebuilt the
> portfolio from the 279 bonds actually sold at auctions since 2017, each with its
> real coupon and remaining maturity. Duration fell from 4.6 to 3.3, and the
> +400 bp loss from K6.4 bn to K4.7 bn. For the historical shock the answer barely
> moves (K8.4–9.4 bn) because that shock hit short tenors hardest, so a short
> book was no safer.

**Q19. Banks hold these bonds at amortised cost. So is the loss real?**
> Economically yes: the bonds are worth less. In accounting, bonds held to
> collect at amortised cost don't show the loss in profit or capital unless the
> bank sells. If deposits run and the bank must sell, the loss becomes realised.
> That is what happened to Silicon Valley Bank in 2023. I sized the exposure but
> did not judge solvency, because bank-level capital and accounting data aren't
> public.

**Q20. Long bonds beat bills by about 6 points a year. Is there a term premium?**
> On average ex post, yes, but t ≈ 1.4 (1.2 with Newey–West errors, which allow
> for the autocorrelation created by carried-forward yields), so it is not statistically significant,
> and it is uneven: bonds lost to bills in 2013–2018, and 2024–2026 alone gave
> +23 points a year. That is a peso problem. The sample ends after a successful
> restructuring. Had it failed, the same backtest would show losses.

**Q21. What is UIP and what did you find?**
> Uncovered interest parity says a currency with a 17.6-point higher interest rate
> should depreciate by about that much. The kwacha depreciated 13.1% a year on
> average, so carry paid about 9 points a year, but only in 54% of months, with
> crash risk (2015, 2020). The regression slope (0.26, SE 0.96) can't
> distinguish UIP from a random walk.

**Q22. How do you approximate monthly bond returns, and what are you ignoring?**
> Return ≈ y/12 − D·Δy + ½·C·Δy², using par-bond duration and convexity at the
> start-of-month yield. It ignores roll-down and exact coupon timing. Given the
> size of yield moves, those effects are small compared with the duration and
> convexity terms.

---

## 6. Tough challenges and how to answer

**"Your data are auction yields. How do you know they are market prices?"**
> In thin or managed auctions they're not. In November 2026 long re-issues drew
> bids of 4–8% of the amount offered while BoZ kept yields unchanged. I removed
> auctions with under K1 m allotted, kept the originals, and I state that true
> volatility and losses are probably larger than my estimates. That limitation
> runs through the conclusions.

**"Why not use Svensson or an affine term-structure model?"**
> Svensson adds two parameters to a market with 6–10 noisy points per date. It
> would over-fit, as found for Burundi. An affine model needs a long, clean,
> liquid zero curve to identify the term premium, and I don't have that.

**"Why Python and SQL?"**
> Python suits this project: pricing, root-finding and curve fitting are
> programming tasks, and statsmodels handles the regressions with Newey–West
> errors. SQL was used for the auction database and quality checks.

**"What would you do next?"**
> (1) Get LuSE secondary-market trades to test how far auction yields deviate
> from market yields. (2) Collect issuance by tenor to separate supply from
> default risk in the spread. (3) Price the call option properly with a
> short-rate tree to value what the government pays for it.

---

## 7. Numbers to remember

* 220 of 236 first observed sales (93%) reconcile with BoZ's published price. Re-issues within 3 bp.
* Policy → 364-day: 0.92. Stress spread: +8.6 pp (6.3–9.3 for windows starting after mid-2020). EH slope: −0.35.
* Portfolio duration 4.62 (3.30 for bonds actually issued), convexity 34.6. +400 bp → −11.7% to −16.0% (K4.7–6.4 bn for banks, illustrative: holdings by maturity not published). Worst year → about −21% (K8.4–9.4 bn).
* Nelson–Siegel error about 1 point on average, about 0.4 in 2025–26.
* 10-year excess return over bills ≈ 5.9 pp a year (t = 1.4); 2024–2026: +23 pp a year.
* November 2026 10-year yield: 14.5%. October 2026 inflation: 6.3% (latest CPI in the data). November 2026 policy rate: 10.75%.
