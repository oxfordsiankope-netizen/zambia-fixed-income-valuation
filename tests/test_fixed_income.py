"""Unit tests for src/fixed_income.py: textbook identities plus real BoZ prices."""
import datetime as dt
import pathlib
import sys

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from fixed_income import (DatedBond, bill_zero, fit_nelson_siegel, ns_par_yield,  # noqa: E402
                          ns_zero, price_from_yield, risk_measures, tbill_discount_to_yield,
                          tbill_price, yield_from_price)


def test_par_bond_prices_at_100():
    for n in (2, 5, 10, 15):
        assert price_from_yield(0.17, 0.17, n) == pytest.approx(100, abs=1e-10)


def test_yield_round_trip():
    p = price_from_yield(0.13, 0.2775, 10)
    assert yield_from_price(p, 0.13, 10) == pytest.approx(0.2775, abs=1e-10)


@pytest.mark.parametrize("coupon,yld,n,boz_price", [
    # BoZ auction 06/2023/BA (23 June 2023): coupon, cut-off yield, tenor, published cut-off price
    (9.0, 18.0, 2, 85.4213), (10.0, 22.0, 3, 74.6168), (11.0, 24.5, 5, 62.2481),
    (12.0, 25.3, 7, 57.3504), (13.0, 27.75, 10, 50.8002), (14.0, 27.75, 15, 51.4555),
])
def test_reproduces_boz_new_issue_prices(coupon, yld, n, boz_price):
    assert price_from_yield(coupon / 100, yld / 100, n) == pytest.approx(boz_price, abs=5e-5)


def test_zero_coupon_duration_equals_maturity():
    rm = risk_measures(0.0, 0.10, 5)
    assert rm["macaulay"] == pytest.approx(5.0, abs=1e-10)


def test_duration_and_convexity_match_numerical_derivatives():
    c, y, n, h = 0.1545, 0.1545, 15, 1e-5
    rm = risk_measures(c, y, n)
    p0, pu, pd = (price_from_yield(c, y + d, n) for d in (0, h, -h))
    assert rm["modified"] == pytest.approx((pd - pu) / (2 * p0 * h), rel=1e-6)
    assert rm["convexity"] == pytest.approx((pu + pd - 2 * p0) / (p0 * h * h), rel=1e-3)


def test_dated_bond_on_coupon_date_matches_grid_pricing():
    b = DatedBond("X", 0.17, dt.date(2046, 11, 23))
    assert b.dirty_price(0.17, dt.date(2026, 11, 23)) == pytest.approx(100, abs=1e-8)
    assert b.accrued(dt.date(2026, 11, 23)) == pytest.approx(0, abs=1e-12)


def test_dated_bond_reissue_close_to_boz_price():
    # 7-year re-issue at auction 08/2026/BA: BoZ dirty price 111.6564 at 13.75%
    b = DatedBond("ZM1000007683", 0.16, dt.date(2033, 3, 30))
    assert b.dirty_price(0.1375, dt.date(2026, 11, 23)) == pytest.approx(111.6564, abs=0.02)


def test_callable_premium_bond_yield_to_call_below_ytm():
    b = DatedBond("ZM1000007659", 0.1759, dt.date(2041, 2, 16))
    s = dt.date(2026, 11, 23)
    dirty = b.dirty_price(0.1545, s)
    assert b.yield_to_call(dirty, s, dt.date(2035, 8, 16)) < 0.1545


def test_tbill_conventions():
    # BoZ 364-day bill, Nov 2026 auction: discount 11.2724% <-> yield ~12.7%
    assert tbill_discount_to_yield(0.112724, 364) == pytest.approx(0.127, abs=5e-4)
    assert tbill_price(0.10, 365) == pytest.approx(100 / 1.10)
    assert bill_zero(0.10, 1.0) == pytest.approx(np.log(1.1))


def test_nelson_siegel_recovers_known_curve():
    true = (0.18, -0.06, 0.03, 1.5)
    bills = [(t, (np.exp(ns_zero(t, *true) * t) - 1) / t) for t in (0.25, 0.5, 0.75, 1.0)]
    bonds = [(n, ns_par_yield(n, true), None) for n in (2, 3, 5, 7, 10, 15)]
    fit = fit_nelson_siegel(bills, bonds)
    assert fit["rmse"] < 1e-4
    assert ns_zero(10, *fit["params"]) == pytest.approx(ns_zero(10, *true), abs=5e-4)


# ---------------------------------------------------------------------------
# Independent closed-form checks added in the December 2026 audit. They use
# textbook formulas written separately from the pricing code, so an error in
# price_from_yield / risk_measures would show up here.
# ---------------------------------------------------------------------------
def _annuity_price(c, y, n, f=2):
    """Closed-form bond price: coupon annuity + discounted principal."""
    r, N = y / f, n * f
    return 100 * (c / f) * (1 - (1 + r) ** -N) / r + 100 * (1 + r) ** -N


@pytest.mark.parametrize("c,y,n", [(0.09, 0.18, 2), (0.13, 0.2775, 10), (0.14, 0.11, 15), (0.1545, 0.1545, 20)])
def test_price_matches_closed_form_annuity(c, y, n):
    assert price_from_yield(c, y, n) == pytest.approx(_annuity_price(c, y, n), abs=1e-9)


@pytest.mark.parametrize("y,n", [(0.12, 2), (0.145, 10), (0.1545, 15)])
def test_par_bond_modified_duration_closed_form(y, n):
    # For a bond priced at par: D_mod = (1/y) * (1 - (1 + y/2)^(-2n))
    assert risk_measures(y, y, n)["modified"] == pytest.approx((1 / y) * (1 - (1 + y / 2) ** (-2 * n)), rel=1e-10)


def test_robustness_helpers_interpolate_curve_and_shifts():
    import importlib.util
    root = pathlib.Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("rob", root / "scripts" / "06_robustness.py")
    rob = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rob)
    y0 = {2: 0.12, 3: 0.13, 5: 0.14, 7: 0.15, 10: 0.16, 15: 0.17}
    assert rob.curve_yield(y0, 4.0) == pytest.approx(0.135)
    assert rob.curve_yield(y0, 1.0) == pytest.approx(0.12)      # flat below 2 years
    assert rob.curve_yield(y0, 20.0) == pytest.approx(0.17)     # flat beyond 15 years
    assert rob.shift_at({2: 0.01, 3: 0.01, 5: 0.02, 7: 0.02, 10: 0.04, 15: 0.04}, 6.0) == pytest.approx(0.02)
