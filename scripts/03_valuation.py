"""Bond valuation: validate the pricing engine against BoZ's published auction
prices, then value and risk-measure the bonds sold at auction 08/2026/BA.

Outputs: results/pricing_validation.csv, results/pricing_validation_summary.csv,
         results/nov2026_bond_valuation.csv, figures/price_yield_convexity.png
"""
import datetime as dt
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from fixed_income import DatedBond, price_from_yield, risk_measures  # noqa: E402

RES, FIG = pathlib.Path("results"), pathlib.Path("figures")


def validate_auction_prices():
    """For every auction with a published cut-off price, price a bond with the
    full nominal tenor at the cut-off yield. New issues should match exactly;
    re-openings (same ISIN sold again later, so with a shorter remaining life)
    should not, which lets us separate the two."""
    a = pd.read_csv("data/processed/bond_auctions.csv", parse_dates=["auction_date"])
    a = a[(a["qc_flag"] == "ok") & a["price"].notna() & a["coupon"].notna() & (a["format"] == "price_first")].copy()
    first = a.groupby("isin")["auction_date"].transform("min")
    a["first_sale_of_isin"] = a["auction_date"] == first
    a["model_price"] = [price_from_yield(c / 100, y / 100, n) for c, y, n in
                        zip(a["coupon"], a["cutoff_yield"], a["tenor_years"])]
    a["abs_error"] = (a["model_price"] - a["price"]).abs()
    a["match_1bp_price"] = a["abs_error"] < 0.01
    a.to_csv(RES / "pricing_validation.csv", index=False, float_format="%.4f")
    summ = (a.groupby("first_sale_of_isin")
              .agg(n=("price", "size"), share_exact=("match_1bp_price", "mean"),
                   median_abs_error=("abs_error", "median"))
              .reset_index())
    summ.to_csv(RES / "pricing_validation_summary.csv", index=False, float_format="%.4f")
    return summ


# Terms from the BoZ prospectus for auction 08/2026/BA (data/raw/prospectus/)
SETTLE = dt.date(2026, 11, 23)
NOV2026 = [
    # isin, tenor label, coupon, maturity, cut-off yield, BoZ dirty price, issue date (for the call rule)
    ("ZM1000007964", "2y new", 0.1200, dt.date(2028, 11, 23), 0.1200, 100.0000, dt.date(2026, 11, 23)),
    ("ZM1000007972", "3y new", 0.1259, dt.date(2029, 11, 23), 0.1259, 100.0000, dt.date(2026, 11, 23)),
    ("ZM1000007683", "7y re-issue", 0.1600, dt.date(2033, 3, 30), 0.1375, 111.6564, dt.date(2026, 3, 30)),
    ("ZM1000007642", "10y re-issue", 0.1660, dt.date(2036, 2, 16), 0.1450, 115.0332, dt.date(2026, 2, 16)),
    ("ZM1000007659", "15y re-issue", 0.1759, dt.date(2041, 2, 16), 0.1545, 116.9900, dt.date(2026, 2, 16)),
    ("ZM1000008020", "20y new", 0.1700, dt.date(2046, 11, 23), 0.1700, 100.0000, dt.date(2026, 11, 23)),
]
CALLABLE = {"ZM1000007683", "ZM1000007642", "ZM1000007659"}  # prospectus: callable after 60% of life
WHT = 0.20  # withholding tax on coupons (prospectus, "currently at 20%")


def first_call_date(bond, issue):
    """First coupon date on or after 60% of the bond's life has run."""
    life = (bond.maturity - issue).days
    threshold = issue + dt.timedelta(days=int(np.ceil(0.6 * life)))
    d = bond.maturity
    step = 0
    cands = []
    while d > issue:
        cands.append(d)
        step += 1
        y, m = divmod(bond.maturity.month - 1 - 6 * step, 12)
        d = dt.date(bond.maturity.year + y, m + 1, min(bond.maturity.day, 28 if m + 1 == 2 else 30))
    return min(c for c in cands if c >= threshold)


def after_tax_ytm(bond, dirty, settle, tax):
    """Yield when coupons are paid net of withholding tax (principal untaxed)."""
    net = DatedBond(bond.isin, bond.coupon * (1 - tax), bond.maturity)
    # Same cash-flow dates; solve the yield on net coupons for the same dirty price
    return net.ytm(dirty, settle)


def value_nov2026():
    rows = []
    for isin, label, c, mat, y, boz_px, issue in NOV2026:
        b = DatedBond(isin, c, mat)
        r = b.risk(y, SETTLE)
        row = {"isin": isin, "bond": label, "coupon_pct": c * 100, "maturity": mat,
               "years_to_maturity": b.years_to_maturity(SETTLE), "cutoff_yield_pct": y * 100,
               "boz_dirty_price": boz_px, "model_dirty_price": r["dirty"],
               "price_diff": r["dirty"] - boz_px,
               "yield_implied_by_boz_price_pct": b.ytm(boz_px, SETTLE) * 100,
               "accrued": r["accrued"], "clean_price": r["clean"],
               "modified_duration": r["modified"], "convexity": r["convexity"],
               "dv01_per_100": r["dv01"],
               "dv01_per_k1bn_face_kmn": r["dv01"] / 100 * 1000,
               "after_tax_ytm_pct": after_tax_ytm(b, r["dirty"], SETTLE, WHT) * 100}
        if isin in CALLABLE:
            cd = first_call_date(b, issue)
            row["first_call_date"] = cd
            row["yield_to_first_call_pct"] = b.yield_to_call(r["dirty"], SETTLE, cd) * 100
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(RES / "nov2026_bond_valuation.csv", index=False, float_format="%.4f")
    return df


def convexity_figure():
    """Price-yield curve of the 15-year par bond vs its duration (tangent) line."""
    ys = np.linspace(0.05, 0.35, 121)
    y0 = 0.1545
    p = np.array([price_from_yield(y0, y, 15) for y in ys])
    rm = risk_measures(y0, y0, 15)
    tangent = rm["price"] * (1 - rm["modified"] * (ys - y0))
    second = rm["price"] * (1 - rm["modified"] * (ys - y0) + 0.5 * rm["convexity"] * (ys - y0) ** 2)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(ys * 100, p, color="#1f4e79", lw=2, label="Exact price")
    ax.plot(ys * 100, tangent, color="#c55a11", ls="--", label="Duration approximation")
    ax.plot(ys * 100, second, color="#548235", ls=":", label="Duration + convexity")
    ax.axvline(y0 * 100, color="grey", lw=0.8)
    ax.set_xlabel("Yield to maturity (%)")
    ax.set_ylabel("Price per K100 face")
    ax.set_title("15-year GRZ bond (coupon 15.45%): price-yield relationship")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "price_yield_convexity.png", dpi=150)


def main():
    RES.mkdir(exist_ok=True)
    FIG.mkdir(exist_ok=True)
    print(validate_auction_prices().to_string(index=False))
    print(value_nov2026().round(4).T.to_string())
    convexity_figure()


if __name__ == "__main__":
    main()
