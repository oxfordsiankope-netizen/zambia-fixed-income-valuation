"""Yield curve: Nelson-Siegel fits, factor dynamics, and hypothesis tests H1-H3.

H1  Policy transmission: quarterly changes in short- and long-maturity zero rates
    move with changes in the BoZ Policy Rate and inflation.
H2  Risk premium: the 10y-1y term spread was wider in the default-to-restructuring
    period (2020Q4-2024Q2) than policy rate and inflation alone would imply.
H3  Expectations hypothesis: the 2y-1y spread predicts the change in the 1y rate
    over the next 12 months with a slope coefficient of one.

Outputs: data/processed/ns_curve_monthly.csv, results/ns_fit_quality.csv,
         results/h1_policy_transmission.csv, results/h2_term_spread.csv,
         results/h3_expectations_hypothesis.csv, results/pca_curve_changes.csv,
         figures/yield_curve_snapshots.png, figures/curve_factors.png
"""
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from fixed_income import bill_zero, fit_nelson_siegel, ns_par_yield, ns_zero  # noqa: E402

RES, FIG, PROC = pathlib.Path("results"), pathlib.Path("figures"), pathlib.Path("data/processed")
BILLS = {"91d": 91, "182d": 182, "273d": 273, "364d": 364}
BONDS = {"2y": 2, "3y": 3, "5y": 5, "7y": 7, "10y": 10, "15y": 15, "20y": 20}
# Fixed coupons on GRZ bonds sold before January 2024 (BoZ results PDFs, 2014-2023);
# from January 2024 coupons are market-determined and new issues are sold at par.
OLD_COUPON = {2: 9.0, 3: 10.0, 5: 11.0, 7: 12.0, 10: 13.0, 15: 14.0}
STRESS = ("2020-10-01", "2024-06-30")   # Eurobond default (Nov 2020) to exchange settlement (Jun 2024)


def load_panel():
    p = pd.read_csv(PROC / "grz_monthly_panel.csv", parse_dates=["month"], index_col="month")
    return p.loc["2013-01-31":]


def fit_all(p):
    rows = []
    for m, r in p.iterrows():
        bills = [(d / 365, r[k] / 100) for k, d in BILLS.items() if np.isfinite(r[k])]
        par = m >= pd.Timestamp("2024-01-01")
        bonds = [(n, r[k] / 100, None if par else OLD_COUPON[n] / 100)
                 for k, n in BONDS.items() if k in r and np.isfinite(r[k])]
        if len(bonds) < 4 or len(bills) < 3:
            continue
        f = fit_nelson_siegel(bills, bonds)
        b0, b1, b2, lam = f["params"]
        row = {"month": m, "beta0": b0, "beta1": b1, "beta2": b2, "lambda": lam,
               "rmse_bp": f["rmse"] * 1e4, "max_err_bp": f["max_abs_err"] * 1e4, "n_obs": f["n"],
               "n_bonds": len(bonds)}
        for t in (1, 2, 3, 5, 7, 10, 15):
            row[f"z{t}"] = ns_zero(t, *f["params"]) * 100
        row["par5"] = ns_par_yield(5, f["params"]) * 100
        rows.append(row)
    c = pd.DataFrame(rows).set_index("month")
    c["level"] = c["beta0"] * 100
    c["slope"] = -c["beta1"] * 100          # long minus short, in pp
    c["curvature"] = c["beta2"] * 100
    c["spread_10_1"] = c["z10"] - c["z1"]
    return c


def hac(y, X, lags):
    X = sm.add_constant(X)
    return sm.OLS(y, X, missing="drop").fit(cov_type="HAC", cov_kwds={"maxlags": lags})


def tidy(res, model):
    out = pd.DataFrame({"coef": res.params, "se_hac": res.bse, "t": res.tvalues, "p": res.pvalues})
    out["model"] = model
    out["n"] = int(res.nobs)
    out["r2"] = res.rsquared
    return out.reset_index().rename(columns={"index": "term"})


def h1(curve, p):
    """Quarterly changes in observed auction yields on policy-rate and inflation changes."""
    q = p[["364d", "5y", "10y", "policy_rate", "infl_yoy"]].resample("QE").mean()
    d = q.diff().dropna()
    out = []
    for dep in ("364d", "5y", "10y"):
        out.append(tidy(hac(d[dep], d[["policy_rate", "infl_yoy"]], 4), f"d_{dep} ~ d_policy + d_infl (quarterly)"))
    pre = d.loc[:"2019-12-31"]
    out.append(tidy(hac(pre["10y"], pre[["policy_rate", "infl_yoy"]], 4), "d_10y, 2013-2019 only"))
    post = d.loc["2020-01-01":]
    out.append(tidy(hac(post["10y"], post[["policy_rate", "infl_yoy"]], 4), "d_10y, 2020-2026 only"))
    return pd.concat(out)


def h2(curve, p):
    """Term spread = observed 10-year bond yield minus 364-day bill yield (pp),
    quarterly means. NS zero-rate spread used as a robustness check."""
    q = (p[["10y", "364d", "policy_rate", "infl_yoy"]].join(curve[["spread_10_1"]])
         .resample("QE").mean())
    q["spread_obs"] = q["10y"] - q["364d"]
    q = q.dropna(subset=["spread_obs", "policy_rate", "infl_yoy"])
    q["stress"] = ((q.index >= STRESS[0]) & (q.index <= STRESS[1])).astype(float)
    q["stress_wide"] = ((q.index >= "2019-01-01") & (q.index <= STRESS[1])).astype(float)
    X = ["policy_rate", "infl_yoy"]
    out = [tidy(hac(q["spread_obs"], q[X + ["stress"]], 4), "spread_obs ~ policy + infl + stress(2020Q4-2024Q2)"),
           tidy(hac(q["spread_obs"], q[X + ["stress_wide"]], 4), "spread_obs ~ policy + infl + stress(2019Q1-2024Q2)"),
           tidy(hac(q["spread_obs"], q[X], 4), "spread_obs ~ policy + infl (no stress term)"),
           tidy(hac(q["spread_10_1"], q[X + ["stress"]], 4), "NS zero spread ~ policy + infl + stress (robustness)")]
    q.to_csv(PROC / "term_spread_quarterly.csv", float_format="%.4f")
    return pd.concat(out)


def h3(curve, p):
    """Campbell-Shiller (1991) short-rate regression with 1y and 2y rates.
    Under the expectations hypothesis (constant term premium),
    y1(t+12) - y1(t) = a + b * 2 * (y2(t) - y1(t)) + e, with b = 1.
    Main version: observed 364-day bill and 2-year bond yields, months in which
    a 2-year yield was reported. Robustness: NS 1y and 2y zero rates."""
    y1 = p["364d"]
    df = pd.DataFrame({"y1": y1, "y2": p["2y"], "y1_fwd12": y1.shift(-12)})
    df["dy1"] = df["y1_fwd12"] - df["y1"]
    df["x"] = 2 * (df["y2"] - df["y1"])
    df = df.dropna()
    out = []
    for name, d in (("observed yields, full sample", df),
                    ("observed yields, 2013-2019", df.loc[:"2019-12-31"])):
        r = hac(d["dy1"], d[["x"]], 12)
        o = tidy(r, name)
        o["t_test_b_eq_1"] = np.where(o["term"] == "x", (r.params["x"] - 1) / r.bse["x"], np.nan)
        out.append(o)
    bill1 = p["364d"].dropna().apply(lambda y: bill_zero(y / 100, 364 / 365) * 100)
    ns = curve[["z1", "z2"]].copy()
    ns["dy1"] = bill1.shift(-12).reindex(ns.index) - bill1.reindex(ns.index)
    ns["x"] = 2 * (ns["z2"] - ns["z1"])
    ns = ns.dropna()
    r = hac(ns["dy1"], ns[["x"]], 12)
    o = tidy(r, "NS zero rates (robustness)")
    o["t_test_b_eq_1"] = np.where(o["term"] == "x", (r.params["x"] - 1) / r.bse["x"], np.nan)
    out.append(o)
    return pd.concat(out)


def pca(p):
    """Principal components of monthly yield changes (Litterman and Scheinkman, 1991).
    Sample: 2013-2022, when BoZ reported a bond yield every month (carried forward
    between auctions); later months are auction-only and leave gaps."""
    cols = ["364d", "2y", "3y", "5y", "7y", "10y", "15y"]
    d = p.loc["2013-01-31":"2022-06-30", cols].diff().dropna()
    d = d.loc[(d != 0).any(axis=1)]
    cov = np.cov(d.values.T)
    w, v = np.linalg.eigh(cov)
    idx = w.argsort()[::-1]
    w, v = w[idx], v[:, idx]
    v = v * np.sign(v.sum(axis=0))  # orient: PC1 positive = rates up
    out = pd.DataFrame(v[:, :3], index=cols, columns=["PC1", "PC2", "PC3"])
    out.loc["share_of_variance"] = w[:3] / w.sum()
    out.loc["std_dev_pp"] = np.sqrt(w[:3])
    out.loc["n_months"] = len(d)
    return out


def figures(curve, p):
    snaps = ["2014-08-31", "2016-06-30", "2020-11-30", "2023-06-30", "2025-01-31", "2026-11-30"]
    taus = np.concatenate([np.linspace(0.25, 1.0, 16), np.arange(1.5, 20.01, 0.5)])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    colors = ["#7f7f7f", "#bf9000", "#c00000", "#7030a0", "#2e75b6", "#00b050"]
    for s, col in zip(snaps, colors):
        s = pd.Timestamp(s)
        if s not in curve.index:
            continue
        r = curve.loc[s]
        prm = (r.beta0, r.beta1, r.beta2, r["lambda"])
        ax.plot(taus, [ns_par_yield(t, prm) * 100 if t >= 1 else
                       (np.exp(ns_zero(t, *prm) * t) - 1) / t * 100 for t in taus],
                color=col, label=s.strftime("%b %Y"))
        obs = p.loc[s]
        xs = [d / 365 for d in BILLS.values()] + [n for k, n in BONDS.items() if k in obs and np.isfinite(obs[k])]
        ys = [obs[k] for k in BILLS] + [obs[k] for k, n in BONDS.items() if k in obs and np.isfinite(obs[k])]
        ax.scatter(xs, ys, color=col, s=12)
    ax.set_xlabel("Maturity (years)")
    ax.set_ylabel("Yield (%)")
    ax.set_title("GRZ yield curve: fitted Nelson-Siegel curves (lines) vs auction yields (dots)")
    ax.legend(frameon=False, ncol=3, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "yield_curve_snapshots.png", dpi=150)

    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.plot(p.index, p["364d"], label="364-day bill yield", color="#2e75b6")
    ax.plot(p.index, p["10y"].ffill(limit=3), label="10-year bond auction yield", color="#c00000")
    ax.plot(p.index, p["policy_rate"], label="BoZ Policy Rate", color="black", lw=1)
    ax.plot(p.index, p["infl_yoy"], label="CPI inflation (y/y)", color="#bf9000", lw=1)
    ax.axvspan(pd.Timestamp(STRESS[0]), pd.Timestamp(STRESS[1]), color="grey", alpha=0.15,
               label="Default to restructuring")
    ax.set_ylabel("Percent")
    ax.set_title("Short and long GRZ yields vs policy rate and inflation, 2013-2026")
    ax.legend(frameon=False, fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig(FIG / "curve_factors.png", dpi=150)


def main():
    p = load_panel()
    curve = fit_all(p)
    curve.to_csv(PROC / "ns_curve_monthly.csv", float_format="%.4f")
    q = curve[["rmse_bp", "max_err_bp", "lambda"]].describe().T
    q.to_csv(RES / "ns_fit_quality.csv", float_format="%.3f")
    print(q)
    r1, r2, r3 = h1(curve, p), h2(curve, p), h3(curve, p)
    r1.to_csv(RES / "h1_policy_transmission.csv", index=False, float_format="%.4f")
    r2.to_csv(RES / "h2_term_spread.csv", index=False, float_format="%.4f")
    r3.to_csv(RES / "h3_expectations_hypothesis.csv", index=False, float_format="%.4f")
    pc = pca(p)
    pc.to_csv(RES / "pca_curve_changes.csv", float_format="%.4f")
    for r in (r1, r2, r3):
        print(r.round(3).to_string(index=False))
    print(pc.round(3))
    figures(curve, p)


if __name__ == "__main__":
    main()
