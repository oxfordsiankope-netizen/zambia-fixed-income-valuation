"""Interest-rate risk and realised returns.

Part A  Scenario analysis for a GRZ bond portfolio with the tenor mix of the
        outstanding stock (BoZ, end-October 2026) priced at the 20 Nov 2026
        auction yields. Compares duration-only, duration+convexity and full
        repricing under parallel, Basel-style and historical shocks.
Part B  Historical 12-month yield changes: how large are Zambian rate shocks?
Part C  Realised monthly holding-period returns 2013-2026 for constant-maturity
        par bonds vs rolling 364-day bills: nominal, real (CPI) and in US dollars.
Part D  Carry vs depreciation: 364-day kwacha bill yield minus US 1-year yield
        vs realised 12-month kwacha depreciation (uncovered interest parity).

Outputs: results/portfolio_scenarios.csv, results/historical_12m_shocks.csv,
         results/holding_period_returns.csv, results/uip_carry.csv,
         data/processed/monthly_returns.csv, figures/cumulative_returns.png,
         figures/auction_demand.png
"""
import pathlib
import sqlite3
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from fixed_income import ns_par_yield, price_from_yield, risk_measures  # noqa: E402

RES, FIG, PROC = pathlib.Path("results"), pathlib.Path("figures"), pathlib.Path("data/processed")
TENORS = [2, 3, 5, 7, 10, 15]


def panel():
    return pd.read_csv(PROC / "grz_monthly_panel.csv", parse_dates=["month"], index_col="month")


# ---------------------------------------------------------------------------
# Part A
# ---------------------------------------------------------------------------
def current_curve(p):
    """Nov 2026 auction yields; the 5-year was not offered (prospectus notice),
    so it is read off the Nelson-Siegel curve fitted that month."""
    c = pd.read_csv(PROC / "ns_curve_monthly.csv", parse_dates=["month"], index_col="month")
    r = c.loc["2026-11-30"]
    y = {n: p.loc["2026-11-30", f"{n}y"] for n in TENORS}
    y[5] = ns_par_yield(5, (r.beta0, r.beta1, r.beta2, r["lambda"])) * 100
    return {k: v / 100 for k, v in y.items()}


def weights(p):
    o = p.loc["2026-10-31", [f"out_{n}y" for n in TENORS]]
    return (o / o.sum()).rename(lambda s: int(s[4:-1]))


def scenario_shifts(p, pcs):
    """Each scenario maps tenor -> yield change (decimal)."""
    sc = {
        "Parallel +100bp": {n: 0.01 for n in TENORS},
        "Parallel -100bp": {n: -0.01 for n in TENORS},
        "Parallel +200bp": {n: 0.02 for n in TENORS},
        "Parallel +400bp (Basel cap for parallel shocks)": {n: 0.04 for n in TENORS},
        "Bear steepener (+100bp 2y rising to +400bp 15y)": dict(zip(TENORS, np.linspace(0.01, 0.04, 6))),
        "Bull flattener (-300bp 2y, -100bp 15y)": dict(zip(TENORS, np.linspace(-0.03, -0.01, 6))),
    }
    # Historical: largest 12-month rise in the average bond yield, 2013-2022
    cols = [f"{n}y" for n in TENORS]
    ch = p.loc["2013-01-31":"2022-12-31", cols].ffill(limit=3).diff(12).dropna()
    worst = ch.mean(axis=1).idxmax()
    sc[f"Historical worst 12m ({(worst - pd.DateOffset(months=12)).strftime('%b %Y')}-{worst.strftime('%b %Y')})"] = {
        n: ch.loc[worst, f"{n}y"] / 100 for n in TENORS}
    # 2 standard-deviation moves in the first principal component, scaled to 12 months
    load = pcs["PC1"]
    sd12 = pcs.loc["std_dev_pp", "PC1"] * np.sqrt(12)
    m = {2: "2y", 3: "3y", 5: "5y", 7: "7y", 10: "10y", 15: "15y"}
    sc["PC1 level shock, +2 s.d. over 12m"] = {n: 2 * sd12 * load[m[n]] / 100 for n in TENORS}
    return sc


def part_a(p):
    y0 = current_curve(p)
    w = weights(p)
    pcs = pd.read_csv(RES / "pca_curve_changes.csv", index_col=0)
    holdings_k = p.loc["2026-10-31", "cb_grz_securities"] * 1e3  # commercial banks' GRZ securities, Kwacha
    rows = []
    port = {n: risk_measures(y0[n], y0[n], n) for n in TENORS}
    pd_ = sum(w[n] * port[n]["modified"] for n in TENORS)
    pc = sum(w[n] * port[n]["convexity"] for n in TENORS)
    for name, shift in scenario_shifts(p, pcs).items():
        exact = dur = durconv = 0.0
        for n in TENORS:
            dy = shift[n]
            rm = port[n]
            p1 = price_from_yield(y0[n], y0[n] + dy, n)
            exact += w[n] * (p1 / rm["price"] - 1)
            dur += w[n] * (-rm["modified"] * dy)
            durconv += w[n] * (-rm["modified"] * dy + 0.5 * rm["convexity"] * dy ** 2)
        rows.append({"scenario": name,
                     "avg_shift_bp": np.mean([shift[n] for n in TENORS]) * 1e4,
                     "exact_return_pct": exact * 100, "duration_only_pct": dur * 100,
                     "duration_convexity_pct": durconv * 100,
                     "duration_error_pp": (dur - exact) * 100,
                     "dur_conv_error_pp": (durconv - exact) * 100,
                     "loss_on_bank_holdings_kbn": -exact * holdings_k / 1e9})
    out = pd.DataFrame(rows)
    meta = pd.DataFrame([{"scenario": "PORTFOLIO: modified duration", "exact_return_pct": pd_},
                         {"scenario": "PORTFOLIO: convexity", "exact_return_pct": pc},
                         {"scenario": "Commercial banks' GRZ securities (K bn, Oct 2026)",
                          "exact_return_pct": holdings_k / 1e9}]
                        + [{"scenario": f"weight {n}y", "exact_return_pct": w[n]} for n in TENORS]
                        + [{"scenario": f"yield {n}y (%)", "exact_return_pct": y0[n] * 100} for n in TENORS])
    out = pd.concat([out, meta], ignore_index=True)
    out.to_csv(RES / "portfolio_scenarios.csv", index=False, float_format="%.4f")
    return out


# ---------------------------------------------------------------------------
# Part B
# ---------------------------------------------------------------------------
def part_b(p):
    cols = ["364d"] + [f"{n}y" for n in TENORS]
    ch = p.loc["2013-01-31":, cols].diff(12) * 100  # bp
    q = ch.describe(percentiles=[0.05, 0.5, 0.95]).T
    q["share_abs_gt_200bp"] = (ch.abs() > 200).mean()
    q.to_csv(RES / "historical_12m_shocks.csv", float_format="%.1f")
    return q


# ---------------------------------------------------------------------------
# Part C
# ---------------------------------------------------------------------------
def part_c(p):
    """Monthly return of a constant-maturity par bond bought at y(t) and sold a
    month later at y(t+1): carry y/12 plus price change approximated with
    duration and convexity at y(t). Bills: y(364d)/12 (carry only).
    Months without a usable yield (no auction after mid-2022, or a thin auction
    blanked in 02_build_dataset.py) carry the last usable yield forward (no
    change = no price move), so the change is booked when a new yield appears."""
    d = p.loc["2013-01-31":].copy()
    cols = [f"{n}y" for n in (2, 5, 10, 15)]
    # 5-year not offered at most 2026 auctions: use the NS par yield that month
    ns = pd.read_csv(PROC / "ns_curve_monthly.csv", parse_dates=["month"], index_col="month")
    d["5y"] = d["5y"].fillna(ns["par5"].reindex(d.index))
    d[cols] = d[cols].ffill()
    r = pd.DataFrame(index=d.index)
    r["bill_364d"] = d["364d"].shift(1) / 100 / 12
    for n in (2, 5, 10, 15):
        y = d[f"{n}y"] / 100
        y0, dy = y.shift(1), y.diff()
        D = y0.apply(lambda v: risk_measures(v, v, n)["modified"] if np.isfinite(v) else np.nan)
        C = y0.apply(lambda v: risk_measures(v, v, n)["convexity"] if np.isfinite(v) else np.nan)
        r[f"bond_{n}y"] = y0 / 12 - D * dy + 0.5 * C * dy ** 2
    r = r.loc[:"2026-10-31"].dropna()  # CPI ends Oct 2026
    assert len(r) == len(pd.period_range(r.index[0], r.index[-1], freq="M")), "gap in return series"
    # one CPI month is missing in 2025: interpolate the index so no month is skipped
    infl = d["cpi"].interpolate(limit_area="inside").pct_change().reindex(r.index)
    fx = d["kusd_eop"].ffill().pct_change().reindex(r.index)  # + = kwacha depreciation
    assert infl.notna().all() and fx.notna().all()
    r.to_csv(PROC / "monthly_returns.csv", float_format="%.6f")

    periods = {"2013-2026 full": ("2013-01-01", "2026-12-31"),
               "2013-2018": ("2013-01-01", "2018-12-31"),
               "2019-2021 stress & default": ("2019-01-01", "2021-12-31"),
               "2022-2023 IMF programme": ("2022-01-01", "2023-12-31"),
               "2024-2026 post-restructuring": ("2024-01-01", "2026-12-31")}
    rows = []
    for pname, (a, b) in periods.items():
        rr, ii, ff = r.loc[a:b], infl.loc[a:b], fx.loc[a:b]
        yrs = len(rr) / 12
        for col in r.columns:
            x = rr[col]
            nom = (1 + x).prod() ** (1 / yrs) - 1
            real = ((1 + x) / (1 + ii)).prod() ** (1 / yrs) - 1
            usd = ((1 + x) / (1 + ff)).prod() ** (1 / yrs) - 1
            ex = x - rr["bill_364d"]
            rows.append({"period": pname, "asset": col, "months": len(x),
                         "ann_nominal_pct": nom * 100, "ann_real_pct": real * 100,
                         "ann_usd_pct": usd * 100,
                         "ann_vol_pct": x.std() * np.sqrt(12) * 100,
                         "ann_excess_vs_bill_pct": ex.mean() * 12 * 100,
                         "excess_t_stat": (ex.mean() / (ex.std() / np.sqrt(len(ex)))) if col != "bill_364d" else np.nan,
                         # Newey-West t-stat (12 lags): carried-forward yields make returns autocorrelated
                         "excess_t_stat_hac12": (sm.OLS(ex, np.ones(len(ex))).fit(cov_type="HAC", cov_kwds={"maxlags": 12}).tvalues.iloc[0]
                                                 if col != "bill_364d" else np.nan),
                         "worst_month_pct": x.min() * 100,
                         "max_drawdown_pct": ((1 + x).cumprod() / (1 + x).cumprod().cummax() - 1).min() * 100})
    out = pd.DataFrame(rows)
    out.to_csv(RES / "holding_period_returns.csv", index=False, float_format="%.3f")

    fig, ax = plt.subplots(figsize=(8, 4.4))
    for col, colr in zip(["bill_364d", "bond_2y", "bond_5y", "bond_10y", "bond_15y"],
                         ["black", "#9dc3e6", "#2e75b6", "#c00000", "#7030a0"]):
        ax.plot(r.index, np.log((1 + r[col] - infl.fillna(0)).cumprod()) * 100, label=col, color=colr)
    ax.axhline(0, color="grey", lw=0.6)
    ax.set_ylabel("Cumulative real log return (%)")
    ax.set_title("Real (CPI-deflated) cumulative returns: GRZ bonds vs 364-day bills")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "cumulative_returns.png", dpi=150)
    return out


# ---------------------------------------------------------------------------
# Part D
# ---------------------------------------------------------------------------
def part_d(p):
    d = p.loc["2013-01-31":].copy()
    d["diff"] = d["364d"] - d["us_1y"]
    d["dep_next12"] = (d["kusd_eop"].shift(-12) / d["kusd_eop"] - 1) * 100
    d["carry_excess"] = ((1 + d["364d"] / 100) / (1 + d["dep_next12"] / 100) - 1) * 100 - d["us_1y"]
    x = d[["diff", "dep_next12", "carry_excess"]].dropna()
    res = sm.OLS(x["dep_next12"], sm.add_constant(x[["diff"]])).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    out = pd.DataFrame({
        "stat": ["months", "mean_rate_differential_pp", "mean_12m_depreciation_pct",
                 "mean_carry_excess_return_pp", "share_months_carry_positive",
                 "uip_beta", "uip_beta_se_hac", "uip_beta_p_vs_0", "uip_t_beta_eq_1", "uip_r2"],
        "value": [len(x), x["diff"].mean(), x["dep_next12"].mean(), x["carry_excess"].mean(),
                  (x["carry_excess"] > 0).mean(), res.params["diff"], res.bse["diff"],
                  res.pvalues["diff"], (res.params["diff"] - 1) / res.bse["diff"], res.rsquared]})
    out.to_csv(RES / "uip_carry.csv", index=False, float_format="%.4f")
    return out


def auction_demand_figure():
    con = sqlite3.connect(PROC / "grz_fixed_income.sqlite")
    q = pathlib.Path("sql/03_auction_demand.sql").read_text()
    df = pd.read_sql(q, con, parse_dates=["year"])
    con.close()
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for band, col in zip(["short (2-3y)", "medium (5-7y)", "long (10-20y)"], ["#9dc3e6", "#2e75b6", "#c00000"]):
        s = df[df["tenor_band"] == band]
        ax.plot(s["year"].dt.year, s["bid_to_offer"], marker="o", label=band, color=col)
    ax.axhline(1, color="grey", lw=0.8, ls="--")
    ax.set_ylabel("Bids / amount offered")
    ax.set_title("Demand at GRZ bond auctions by tenor (BoZ results, 2017-2026)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "auction_demand.png", dpi=150)
    return df


def main():
    p = panel()
    print(part_a(p).round(3).to_string(index=False))
    print(part_b(p).round(1).to_string())
    print(part_c(p).round(2).to_string(index=False))
    print(part_d(p).round(3).to_string(index=False))
    print(auction_demand_figure().to_string(index=False))


if __name__ == "__main__":
    main()
