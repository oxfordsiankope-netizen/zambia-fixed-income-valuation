"""Robustness checks added in the Stage 2 audit (December 2026).

Three questions raised by the Stage 1 review:

Part A  H2 window sensitivity. Is the "stress-period" widening of the 10y-1y
        spread specific to the default-to-restructuring window (2020Q4-2024Q2),
        or would almost any window of that length show a similar effect?
          * every start quarter 2019Q1-2021Q4 x every end quarter 2023Q2-2025Q4
          * placebo: a 15-quarter window slid across the whole sample
Part B  Nelson-Siegel fit quality. Where do the fitting errors come from (which
        tenors, which months), and do the NS-based robustness results (H2, H3)
        survive when the worst-fitting months are dropped?
Part C  Tenor mix behind the bank-loss estimate. The main scenario table treats
        the outstanding stock as new par bonds with the full original tenor.
        Here the same shocks are applied to (i) the bonds actually sold at the
        2017-2026 auctions, with their real coupons and remaining maturities,
        and (ii) simple alternative mixes.

Outputs: results/h2_window_sensitivity.csv, results/h2_placebo_windows.csv,
         results/ns_errors_by_tenor.csv, results/ns_robustness_good_fit.csv,
         results/portfolio_tenor_mix_sensitivity.csv
Run from the repository root after scripts 02-05.
"""
import datetime as dt
import pathlib
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from fixed_income import (DatedBond, bill_zero, ns_bond_price, ns_zero,  # noqa: E402
                          price_from_yield, risk_measures, yield_from_price)

RES, PROC = pathlib.Path("results"), pathlib.Path("data/processed")
TENORS = [2, 3, 5, 7, 10, 15]
BILLS = {"91d": 91, "182d": 182, "273d": 273, "364d": 364}
OLD_COUPON = {2: 9.0, 3: 10.0, 5: 11.0, 7: 12.0, 10: 13.0, 15: 14.0}  # same as 04_yield_curve.py
GOOD_FIT_BP = 150   # months with NS RMSE above this are treated as poorly fitted
SETTLE = dt.date(2026, 11, 23)  # settlement date of the 20 Nov 2026 auction


def hac(y, X, lags=4):
    return sm.OLS(y, sm.add_constant(X), missing="drop").fit(cov_type="HAC", cov_kwds={"maxlags": lags})


def quarter_start(q: pd.Period) -> pd.Timestamp:
    return q.start_time


def quarter_end(q: pd.Period) -> pd.Timestamp:
    return q.end_time.normalize()


# ---------------------------------------------------------------------------
# Part A: H2 window sensitivity and placebo windows
# ---------------------------------------------------------------------------
def stress_fit(q, start, end, dep="spread_obs"):
    d = q.copy()
    d["stress"] = ((d.index >= start) & (d.index <= end)).astype(float)
    r = hac(d[dep], d[["policy_rate", "infl_yoy", "stress"]])
    return r.params["stress"], r.bse["stress"], r.pvalues["stress"], int(d["stress"].sum()), r.rsquared


def part_a():
    q = pd.read_csv(PROC / "term_spread_quarterly.csv", parse_dates=["month"], index_col="month")
    rows = []
    for s in pd.period_range("2019Q1", "2021Q4", freq="Q"):
        for e in pd.period_range("2023Q2", "2025Q4", freq="Q"):
            b, se, p, n, r2 = stress_fit(q, quarter_start(s), quarter_end(e))
            rows.append({"start": str(s), "end": str(e), "quarters_in_window": n,
                         "stress_coef_pp": b, "se_hac": se, "p": p, "r2": r2,
                         "baseline_window": str(s) == "2020Q4" and str(e) == "2024Q2"})
    sens = pd.DataFrame(rows)
    sens.to_csv(RES / "h2_window_sensitivity.csv", index=False, float_format="%.4f")

    # Placebo: the baseline window is 15 quarters long; slide it across the sample
    qs = q.index.to_period("Q")
    rows = []
    for i in range(len(qs) - 15 + 1):
        s, e = qs[i], qs[i + 14]
        b, se, p, n, r2 = stress_fit(q, quarter_start(s), quarter_end(e))
        rows.append({"start": str(s), "end": str(e), "stress_coef_pp": b, "se_hac": se, "p": p,
                     "baseline_window": str(s) == "2020Q4"})
    plac = pd.DataFrame(rows)
    plac.to_csv(RES / "h2_placebo_windows.csv", index=False, float_format="%.4f")

    print("Part A. Stress coefficient across 132 start/end combinations:")
    print(sens["stress_coef_pp"].describe().round(2).to_string())
    print(f"  share with p < 0.05: {(sens['p'] < 0.05).mean():.2f}")
    by_start = sens.groupby("start")["stress_coef_pp"].agg(["min", "median", "max"]).round(2)
    pv_start = sens.groupby("start")["p"].max().round(3).rename("max_p")
    print(by_start.join(pv_start).to_string())
    print("\nPlacebo 15-quarter windows (largest coefficients first):")
    print(plac.sort_values("stress_coef_pp", ascending=False).head(8).round(3).to_string(index=False))
    return sens, plac


# ---------------------------------------------------------------------------
# Part B: Nelson-Siegel errors by tenor, and NS robustness on well-fitted months
# ---------------------------------------------------------------------------
def part_b():
    p = pd.read_csv(PROC / "grz_monthly_panel.csv", parse_dates=["month"], index_col="month").loc["2013-01-31":]
    c = pd.read_csv(PROC / "ns_curve_monthly.csv", parse_dates=["month"], index_col="month")
    rows = []
    for m, r in c.iterrows():
        prm = (r.beta0, r.beta1, r.beta2, r["lambda"])
        obs = p.loc[m]
        for k, d in BILLS.items():
            if np.isfinite(obs[k]):
                t = d / 365
                err = (ns_zero(t, *prm) - bill_zero(obs[k] / 100, t)) * 1e4
                rows.append({"month": m, "instrument": k, "error_bp": err})
        par = m >= pd.Timestamp("2024-01-01")
        for n in TENORS:
            k = f"{n}y"
            if np.isfinite(obs[k]):
                cpn = obs[k] / 100 if par else OLD_COUPON[n] / 100
                model_yield = yield_from_price(ns_bond_price(n, cpn, prm), cpn, n)
                rows.append({"month": m, "instrument": k, "error_bp": (model_yield - obs[k] / 100) * 1e4})
    e = pd.DataFrame(rows)
    order = list(BILLS) + [f"{n}y" for n in TENORS]
    by_tenor = (e.groupby("instrument")["error_bp"]
                .agg(n="count", mean_bp="mean", mean_abs_bp=lambda x: x.abs().mean(),
                     p90_abs_bp=lambda x: x.abs().quantile(0.9), max_abs_bp=lambda x: x.abs().max())
                .reindex(order))
    by_tenor.to_csv(RES / "ns_errors_by_tenor.csv", float_format="%.1f")

    # Re-run the NS-based robustness regressions on well-fitted months only
    good = c.index[c["rmse_bp"] <= GOOD_FIT_BP]
    q_all = pd.read_csv(PROC / "term_spread_quarterly.csv", parse_dates=["month"], index_col="month")
    cg = c.loc[good, ["spread_10_1"]].resample("QE").mean()
    q_good = q_all.drop(columns="spread_10_1").join(cg, how="inner").dropna(subset=["spread_10_1"])
    out = []
    for lab, q in (("all fitted months", q_all), (f"months with NS RMSE <= {GOOD_FIT_BP} bp", q_good)):
        r = hac(q["spread_10_1"], q[["policy_rate", "infl_yoy", "stress"]])
        out.append({"test": "H2: NS zero spread on stress dummy", "sample": lab, "n": int(r.nobs),
                    "coef": r.params["stress"], "se_hac": r.bse["stress"], "p": r.pvalues["stress"]})
    # H3 on NS zero rates, same specification as 04_yield_curve.py:
    # 12-month change in the 364-day bill zero rate on 2 x (NS 2y zero - NS 1y zero)
    bill1 = p["364d"].dropna().apply(lambda y: bill_zero(y / 100, 364 / 365) * 100)
    ns = c[["z1", "z2"]].copy()
    ns["dy1"] = bill1.shift(-12).reindex(ns.index) - bill1.reindex(ns.index)
    ns["x"] = 2 * (ns["z2"] - ns["z1"])
    ns = ns.dropna()
    for lab, idx in (("all fitted months", ns.index), (f"months with NS RMSE <= {GOOD_FIT_BP} bp", ns.index.intersection(good))):
        z = ns.loc[idx]
        r = hac(z["dy1"], z[["x"]], 12)
        out.append({"test": "H3: Campbell-Shiller slope on NS zero rates (EH predicts 1)", "sample": lab,
                    "n": int(r.nobs), "coef": r.params["x"], "se_hac": r.bse["x"], "p": r.pvalues["x"]})
    rob = pd.DataFrame(out)
    rob.to_csv(RES / "ns_robustness_good_fit.csv", index=False, float_format="%.4f")

    print("\nPart B. NS fitting error by instrument (model minus observed, bp):")
    print(by_tenor.round(1).to_string())
    print(f"  months fitted: {len(c)}, months with RMSE > {GOOD_FIT_BP} bp: {(c['rmse_bp'] > GOOD_FIT_BP).sum()}")
    print("  RMSE by year (median bp):")
    print(c["rmse_bp"].groupby(c.index.year).median().round(0).to_string())
    print(rob.round(3).to_string(index=False))
    return by_tenor, rob


# ---------------------------------------------------------------------------
# Part C: tenor-mix sensitivity of the scenario losses
# ---------------------------------------------------------------------------
def curve_yield(y0: dict, years: float) -> float:
    """Linear interpolation of the Nov 2026 par curve, flat beyond the ends."""
    xs = np.array(TENORS, dtype=float)
    ys = np.array([y0[n] for n in TENORS])
    return float(np.interp(years, xs, ys))


def _risk_module():
    """Load 05_risk_returns.py so this script uses exactly the same curve, weights and shocks."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("risk", pathlib.Path(__file__).parent / "05_risk_returns.py")
    risk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(risk)
    return risk


def current_curve():
    """Nov 2026 curve, baseline tenor weights and banks' GRZ bond holdings (K bn), as in 05."""
    risk = _risk_module()
    p = risk.panel()
    y0 = risk.current_curve(p)
    w = risk.weights(p).to_dict()
    hold = p.loc["2026-10-31", "cb_grz_securities"] / 1e6
    return y0, w, hold


def auction_bonds():
    """Bonds sold at the parsed 2017-2026 auctions that are still outstanding on SETTLE.
    Face amount = sum of allocations across first sale and re-openings. Maturity is
    approximated as first-sale date + tenor (settlement is a few days later)."""
    a = pd.read_csv(PROC / "bond_auctions.csv", parse_dates=["auction_date"])
    a = a[a["alloc_face_mn"].notna() & (a["alloc_face_mn"] > 0) & a["coupon"].notna()]
    g = a.sort_values("auction_date").groupby("isin").agg(
        first_sale=("auction_date", "first"), tenor=("tenor_years", "first"),
        coupon=("coupon", "first"), face_mn=("alloc_face_mn", "sum"))
    g["maturity"] = [(d + pd.DateOffset(years=int(t))).date() for d, t in zip(g["first_sale"], g["tenor"])]
    return g[g["maturity"] > SETTLE + dt.timedelta(days=30)]


def scenarios():
    """The tenor shifts used in 05_risk_returns.py (imported so both scripts agree)."""
    risk = _risk_module()
    pcs = pd.read_csv(RES / "pca_curve_changes.csv", index_col=0)
    return risk.scenario_shifts(risk.panel(), pcs)


def shift_at(shift: dict, years: float) -> float:
    return float(np.interp(years, TENORS, [shift[n] for n in TENORS]))


def part_c():
    y0, w_base, hold = current_curve()
    sc = scenarios()
    keep = [k for k in sc if k.startswith(("Parallel +100", "Parallel +400", "Historical worst", "PC1"))]
    mixes = {
        "Baseline: outstanding stock by original tenor, valued as new par bonds": w_base,
        "Equal weight across 2-15y": {n: 1 / 6 for n in TENORS},
        "Short-heavy (60% 2-3y, 30% 5-7y, 10% 10-15y)": {2: .3, 3: .3, 5: .15, 7: .15, 10: .05, 15: .05},
        "Long-heavy (10% 2-3y, 30% 5-7y, 60% 10-15y)": {2: .05, 3: .05, 5: .15, 7: .15, 10: .3, 15: .3},
    }
    rows = []
    for name, w in mixes.items():
        rm = {n: risk_measures(y0[n], y0[n], n) for n in TENORS}
        row = {"portfolio": name, "mod_duration": sum(w[n] * rm[n]["modified"] for n in TENORS),
               "avg_years_left": sum(w[n] * n for n in TENORS)}
        for k in keep:
            row[k] = sum(w[n] * (price_from_yield(y0[n], y0[n] + sc[k][n], n) / rm[n]["price"] - 1)
                         for n in TENORS) * 100
        rows.append(row)
    # Actual bonds from the auction files
    g = auction_bonds()
    recs = []
    for isin, b in g.iterrows():
        bond = DatedBond(isin, b.coupon / 100, b.maturity)
        yrs = bond.years_to_maturity(SETTLE)
        y = curve_yield(y0, yrs)
        p0 = bond.dirty_price(y, SETTLE)
        rec = {"face_mn": b.face_mn, "years_left": yrs, "dirty": p0, "mod_dur": bond.risk(y, SETTLE)["modified"]}
        for k in keep:
            rec[k] = bond.dirty_price(y + shift_at(sc[k], yrs), SETTLE) / p0 - 1
        recs.append(rec)
    d = pd.DataFrame(recs)
    wt = d["face_mn"] * d["dirty"] / (d["face_mn"] * d["dirty"]).sum()
    row = {"portfolio": "Bonds actually sold at 2017-2026 auctions (real coupons, remaining maturity)",
           "mod_duration": float((wt * d["mod_dur"]).sum()), "avg_years_left": float((wt * d["years_left"]).sum()),
           "n_bonds": len(d), "face_covered_kbn": float(d["face_mn"].sum() / 1e3)}
    for k in keep:
        row[k] = float((wt * d[k]).sum() * 100)
    rows.append(row)
    out = pd.DataFrame(rows)
    for k in keep:
        out[f"bank loss K bn: {k}"] = -out[k] / 100 * hold
    out = out.rename(columns={k: f"return %: {k}" for k in keep})
    out.to_csv(RES / "portfolio_tenor_mix_sensitivity.csv", index=False, float_format="%.4f")
    print(f"\nPart C. Tenor-mix sensitivity (banks' GRZ bonds K{hold:.1f} bn):")
    print(out.round(2).T.to_string())
    return out


def main():
    part_a()
    part_b()
    part_c()


if __name__ == "__main__":
    main()
