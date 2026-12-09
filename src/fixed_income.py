"""Fixed-income mathematics used throughout the project.

Conventions follow the Bank of Zambia (BoZ) GRZ bond prospectus (e.g. auction
08/2026/BA): coupons are paid semi-annually, interest accrues on Actual/365
from the settlement date, and yields are quoted as annual rates compounded
semi-annually. Treasury bill yields are simple (money-market) yields on an
Actual/365 basis.

Every function works in "per 100 of face value" and decimal yields
(0.15 = 15%) unless stated otherwise.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq, least_squares

FREQ = 2  # GRZ bonds pay semi-annual coupons


# ---------------------------------------------------------------------------
# 1. Bonds on a regular coupon grid (pricing "per period", used for curve work)
# ---------------------------------------------------------------------------
def price_from_yield(coupon: float, ytm: float, years: float, freq: int = FREQ,
                     face: float = 100.0) -> float:
    """Price of a bond on a coupon date with `years` to maturity.

    coupon and ytm are annual decimals. When `years*freq` is not an integer,
    the first period is a fractional one (the price is then the dirty price).
    """
    n = years * freq
    m = int(np.ceil(n - 1e-9))               # number of remaining cash flows
    t = n - m + np.arange(1, m + 1)          # time (in periods) of each cash flow, ascending
    r = ytm / freq
    cf = np.full_like(t, coupon / freq * face, dtype=float)
    cf[-1] += face
    return float(np.sum(cf / (1 + r) ** t))


def yield_from_price(price: float, coupon: float, years: float, freq: int = FREQ,
                     face: float = 100.0) -> float:
    """Solve for the yield to maturity (annual, compounded `freq` times)."""
    f = lambda y: price_from_yield(coupon, y, years, freq, face) - price
    return brentq(f, -0.5, 5.0, xtol=1e-12)


def risk_measures(coupon: float, ytm: float, years: float, freq: int = FREQ) -> dict:
    """Macaulay duration, modified duration, convexity and DV01 (per 100 face).

    Closed form on a regular coupon grid: cash flows CF_j at t_j (in years),
    discount factor v_j = (1 + y/f)^(-f t_j).
    """
    n = int(round(years * freq))
    t = np.arange(1, n + 1) / freq
    cf = np.full(n, coupon / freq * 100.0)
    cf[-1] += 100.0
    v = (1 + ytm / freq) ** (-freq * t)
    pv = cf * v
    p = pv.sum()
    mac = (t * pv).sum() / p
    mod = mac / (1 + ytm / freq)
    conv = (pv * t * (t + 1 / freq)).sum() / (p * (1 + ytm / freq) ** 2)
    return {"price": p, "macaulay": mac, "modified": mod, "convexity": conv,
            "dv01": mod * p / 10_000}


# ---------------------------------------------------------------------------
# 2. Actual dated bonds (settlement-date pricing with accrued interest)
# ---------------------------------------------------------------------------
def _add_months(d: dt.date, months: int) -> dt.date:
    y, m = divmod(d.month - 1 + months, 12)
    y += d.year
    m += 1
    for day in (d.day, 30, 29, 28):
        try:
            return dt.date(y, m, day)
        except ValueError:
            continue
    raise ValueError(d)


def coupon_schedule(maturity: dt.date, settle: dt.date, freq: int = FREQ):
    """Coupon dates strictly after `settle`, and the previous coupon date."""
    step = 12 // freq
    dates = [maturity]
    while dates[-1] > settle:
        dates.append(_add_months(maturity, -step * len(dates)))
    prev = dates[-1]
    future = sorted(d for d in dates if d > settle)
    return prev, future


@dataclass
class DatedBond:
    isin: str
    coupon: float          # annual decimal
    maturity: dt.date
    freq: int = FREQ

    def cashflows(self, settle: dt.date):
        prev, future = coupon_schedule(self.maturity, settle, self.freq)
        cf = np.full(len(future), self.coupon / self.freq * 100.0)
        cf[-1] += 100.0
        return prev, future, cf

    def accrued(self, settle: dt.date) -> float:
        """Accrued interest per 100: coupon x Actual/365 days since last coupon."""
        prev, _, _ = self.cashflows(settle)
        return self.coupon * 100.0 * (settle - prev).days / 365.0

    def dirty_price(self, ytm: float, settle: dt.date) -> float:
        prev, future, cf = self.cashflows(settle)
        period = (future[0] - prev).days
        frac = (future[0] - settle).days / period   # fraction of first period left
        t = frac + np.arange(len(future))           # in coupon periods
        return float(np.sum(cf / (1 + ytm / self.freq) ** t))

    def clean_price(self, ytm: float, settle: dt.date) -> float:
        return self.dirty_price(ytm, settle) - self.accrued(settle)

    def ytm(self, dirty: float, settle: dt.date) -> float:
        return brentq(lambda y: self.dirty_price(y, settle) - dirty, -0.5, 5.0, xtol=1e-12)

    def years_to_maturity(self, settle: dt.date) -> float:
        return (self.maturity - settle).days / 365.0

    def risk(self, ytm: float, settle: dt.date, bump: float = 1e-4) -> dict:
        """Effective (numerical) duration and convexity from +/- `bump` yield shifts."""
        p0 = self.dirty_price(ytm, settle)
        pu = self.dirty_price(ytm + bump, settle)
        pd = self.dirty_price(ytm - bump, settle)
        dur = (pd - pu) / (2 * p0 * bump)
        conv = (pu + pd - 2 * p0) / (p0 * bump ** 2)
        return {"dirty": p0, "clean": p0 - self.accrued(settle),
                "accrued": self.accrued(settle), "modified": dur,
                "convexity": conv, "dv01": dur * p0 / 10_000}

    def yield_to_call(self, dirty: float, settle: dt.date, call_date: dt.date) -> float:
        """Yield assuming redemption at par on `call_date` (a coupon date)."""
        b = DatedBond(self.isin, self.coupon, call_date, self.freq)
        return b.ytm(dirty, settle)


# ---------------------------------------------------------------------------
# 3. Treasury bills
# ---------------------------------------------------------------------------
def tbill_price(simple_yield: float, days: int) -> float:
    """Price per 100 of a bill quoted on a simple Actual/365 yield."""
    return 100.0 / (1 + simple_yield * days / 365.0)


def tbill_discount_to_yield(discount: float, days: int) -> float:
    """Convert a BoZ discount rate to its simple yield (both Actual/365)."""
    price = 1 - discount * days / 365.0
    return (1 / price - 1) * 365.0 / days


# ---------------------------------------------------------------------------
# 4. Nelson-Siegel yield curve
# ---------------------------------------------------------------------------
def ns_zero(tau, b0, b1, b2, lam):
    """Nelson-Siegel (1987) continuously compounded zero rate at maturity tau (years)."""
    tau = np.maximum(np.asarray(tau, dtype=float), 1e-6)
    x = tau / lam
    f1 = (1 - np.exp(-x)) / x
    return b0 + b1 * f1 + b2 * (f1 - np.exp(-x))


def ns_discount(tau, params):
    return np.exp(-ns_zero(tau, *params) * np.asarray(tau, dtype=float))


def ns_par_yield(years, params, freq: int = FREQ) -> float:
    """Par coupon rate (compounded `freq`) of a bond maturing in `years` under the NS curve."""
    n = max(int(round(years * freq)), 1)
    t = np.arange(1, n + 1) / freq
    d = ns_discount(t, params)
    return float(freq * (1 - d[-1]) / d.sum())


def bill_zero(simple_yield: float, years: float) -> float:
    """Continuously compounded zero rate implied by a simple-yield bill."""
    return np.log(1 + simple_yield * years) / years


def ns_bond_price(years, coupon, params, freq: int = FREQ) -> float:
    """Price per 100 of a coupon bond (on a coupon date) discounted on the NS curve."""
    n = max(int(round(years * freq)), 1)
    t = np.arange(1, n + 1) / freq
    d = ns_discount(t, params)
    return float(coupon / freq * 100 * d.sum() + 100 * d[-1])


def fit_nelson_siegel(bill_obs, bond_obs, lam_grid=None):
    """Fit NS to a mix of bill and bond yields.

    bill_obs: list of (years, simple_yield)          -> matched as zero rates.
    bond_obs: list of (years, yield, coupon or None) -> the observed bond is
              priced from its yield and coupon (None = par bond, coupon = yield);
              the error is the model-minus-observed price divided by
              (price x modified duration), i.e. an approximate error in yield.
              This handles the deep-discount fixed-coupon bonds sold before 2024.
    lambda is chosen on a grid (as in Diebold and Li, 2006, lambda is held fixed
    within a fit) and betas are estimated by least squares for each lambda.
    """
    if lam_grid is None:
        lam_grid = np.round(np.arange(0.5, 6.01, 0.25), 2)
    bill_obs = [(t, y) for t, y in bill_obs if np.isfinite(y)]
    prepared = []
    for t, y, c in bond_obs:
        if not np.isfinite(y):
            continue
        c = y if c is None or not np.isfinite(c) else c
        rm = risk_measures(c, y, t)
        prepared.append((t, c, rm["price"], rm["price"] * rm["modified"]))

    def resid(beta, lam):
        p = (*beta, lam)
        r = [ns_zero(t, *p) - bill_zero(y, t) for t, y in bill_obs]
        r += [(ns_bond_price(t, c, p) - px) / pd_ for t, c, px, pd_ in prepared]
        return np.array(r)

    best = None
    allobs = [y for _, y in bill_obs] + [y for _, y, _ in bond_obs if np.isfinite(y)]
    x0 = np.clip(np.array([max(allobs), min(allobs) - max(allobs), 0.0]), -0.99, 0.99)
    for lam in lam_grid:
        sol = least_squares(resid, x0, args=(lam,), method="trf",
                            bounds=([0.0, -1.0, -1.0], [1.0, 1.0, 1.0]))
        sse = float(np.sum(sol.fun ** 2))
        if best is None or sse < best[0]:
            best = (sse, (*sol.x, lam), sol.fun)
    sse, params, res = best
    return {"params": params, "rmse": float(np.sqrt(sse / len(res))),
            "max_abs_err": float(np.max(np.abs(res))), "n": len(res)}
