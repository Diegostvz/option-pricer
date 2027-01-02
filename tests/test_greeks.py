import math

import pytest

from option_pricer import (
    call_delta,
    call_price,
    call_theta,
    gamma,
    put_delta,
    put_price,
    put_theta,
    vega,
)

S, K, R, VOL, T = 100.0, 100.0, 0.03, 0.20, 1.0
H = 1e-4  # bump for finite differences


# Delta


def test_call_delta_matches_finite_difference():
    c1 = call_price(S + H, K, R, VOL, T)
    c2 = call_price(S - H, K, R, VOL, T)
    central_diff = (c1 - c2) / (2 * H)

    assert central_diff == pytest.approx(call_delta(S, K, R, VOL, T), abs=1e-6)


def test_put_delta_matches_finite_difference():
    p1 = put_price(S + H, K, R, VOL, T)
    p2 = put_price(S - H, K, R, VOL, T)
    central_diff = (p1 - p2) / (2 * H)

    assert central_diff == pytest.approx(put_delta(S, K, R, VOL, T), abs=1e-6)


@pytest.mark.parametrize("spot", [80.0, 90.0, 99.5, 100.0, 100.5, 105.0, 110.0])
def test_delta_parity(spot):
    diff = call_delta(spot, K, R, VOL, T) - put_delta(spot, K, R, VOL, T)
    assert diff == pytest.approx(1)


@pytest.mark.parametrize(
    "spot", [50.0, 60.0, 70.0, 80.0, 90.0, 100.0, 110.0, 120.0, 130.0, 140.0, 150.0]
)
def test_call_delta_bounds(spot):
    assert 0 <= call_delta(spot, K, R, VOL, T) <= 1


def test_call_delta_limits():
    delta_otm = call_delta(20.0, K, R, VOL, T)
    delta_itm = call_delta(500.0, K, R, VOL, T)

    assert delta_otm == pytest.approx(0, abs=1e-4)
    assert delta_itm == pytest.approx(1, abs=1e-4)


def test_atm_call_delta_above_half():
    assert call_delta(K, K, R, VOL, T) > 0.5


def test_delta_is_half_at_s_star():
    # d+ = 0  <=>  S* = K exp(-(r + vol^2/2) T), which lies below the strike
    s_star = K * math.exp(-(R + VOL**2 / 2) * T)

    assert call_delta(s_star, K, R, VOL, T) == pytest.approx(0.5)


# Gamma


def test_gamma_matches_finite_difference_of_delta():
    delta_c1 = call_delta(S + H, K, R, VOL, T)
    delta_c2 = call_delta(S - H, K, R, VOL, T)
    central_diff = (delta_c1 - delta_c2) / (2 * H)

    assert central_diff == pytest.approx(gamma(S, K, R, VOL, T), abs=1e-8)


def test_gamma_matches_second_difference_of_price():
    # With h = 1e-6 the result is garbage (0.0355 vs 0.0193): we subtract prices that agree in
    # ~16 digits and divide by h**2 = 1e-12, so rounding errors get amplified. h = 1e-2 balances
    # truncation and rounding error.
    h = 1e-2
    c_plus = call_price(S + h, K, R, VOL, T)
    c = call_price(S, K, R, VOL, T)
    c_minus = call_price(S - h, K, R, VOL, T)
    second_diff = (c_plus - 2 * c + c_minus) / h**2

    assert second_diff == pytest.approx(gamma(S, K, R, VOL, T), abs=1e-8)


def test_gamma_same_for_call_and_put():
    # Put-call parity: the deltas differ by a constant, so their derivatives coincide
    delta_p1 = put_delta(S + H, K, R, VOL, T)
    delta_p2 = put_delta(S - H, K, R, VOL, T)
    central_diff = (delta_p1 - delta_p2) / (2 * H)

    assert central_diff == pytest.approx(gamma(S, K, R, VOL, T), abs=1e-8)


@pytest.mark.parametrize(
    "spot", [50.0, 60.0, 70.0, 80.0, 90.0, 100.0, 110.0, 120.0, 130.0, 140.0, 150.0]
)
def test_gamma_positive(spot):
    assert gamma(spot, K, R, VOL, T) > 0


def test_atm_gamma_grows_as_expiry_approaches():
    gamma_short = gamma(K, K, R, VOL, 0.05)
    gamma_mid = gamma(K, K, R, VOL, 1.0)
    gamma_long = gamma(K, K, R, VOL, 3.0)

    assert gamma_short > gamma_mid > gamma_long


def test_gamma_vanishes_far_from_strike_near_expiry():
    t = 0.01

    assert gamma(70.0, K, R, VOL, t) == pytest.approx(0, abs=1e-6)
    assert gamma(130.0, K, R, VOL, t) == pytest.approx(0, abs=1e-6)


# Theta


def test_call_theta_matches_finite_difference():
    # Theta is the change as time PASSES, so maturity goes DOWN: C(T - H) - C(T + H)
    c_later = call_price(S, K, R, VOL, T - H)
    c_earlier = call_price(S, K, R, VOL, T + H)
    central_diff = (c_later - c_earlier) / (2 * H)

    assert central_diff == pytest.approx(call_theta(S, K, R, VOL, T), abs=1e-6)


def test_put_theta_matches_finite_difference():
    p_later = put_price(S, K, R, VOL, T - H)
    p_earlier = put_price(S, K, R, VOL, T + H)
    central_diff = (p_later - p_earlier) / (2 * H)

    assert central_diff == pytest.approx(put_theta(S, K, R, VOL, T), abs=1e-6)


def test_theta_parity():
    # Differentiating c - p = S - K e^{-rT} with respect to time
    diff = put_theta(S, K, R, VOL, T) - call_theta(S, K, R, VOL, T)

    assert diff == pytest.approx(R * K * math.exp(-R * T))


def test_deep_itm_put_has_positive_theta():
    # Deep ITM the put is worth about K e^{-rT} - S, which grows as time passes
    assert put_theta(50.0, K, 0.05, VOL, T) > 0


# Vega


def test_vega_matches_finite_difference():
    c_up = call_price(S, K, R, VOL + H, T)
    c_down = call_price(S, K, R, VOL - H, T)
    central_diff = (c_up - c_down) / (2 * H)

    assert central_diff == pytest.approx(vega(S, K, R, VOL, T), abs=1e-6)


def test_vega_same_for_call_and_put():
    # Put-call parity: S - K e^{-rT} does not depend on the volatility
    p_up = put_price(S, K, R, VOL + H, T)
    p_down = put_price(S, K, R, VOL - H, T)
    central_diff = (p_up - p_down) / (2 * H)

    assert central_diff == pytest.approx(vega(S, K, R, VOL, T), abs=1e-6)


def test_atm_vega_shrinks_as_expiry_approaches():
    # The opposite of gamma: vega grows like sqrt(T)
    vega_long = vega(K, K, R, VOL, 3.0)
    vega_mid = vega(K, K, R, VOL, 1.0)
    vega_short = vega(K, K, R, VOL, 0.05)

    assert vega_long > vega_mid > vega_short


# Black-Scholes PDE: the Greeks must be consistent with each other


@pytest.mark.parametrize("spot", [70.0, 90.0, 100.0, 110.0, 130.0])
def test_call_satisfies_black_scholes_pde(spot):
    theta = call_theta(spot, K, R, VOL, T)
    gam = gamma(spot, K, R, VOL, T)
    delta = call_delta(spot, K, R, VOL, T)
    value = call_price(spot, K, R, VOL, T)

    pde = theta + 0.5 * VOL**2 * spot**2 * gam + R * spot * delta - R * value
    assert pde == pytest.approx(0, abs=1e-8)


@pytest.mark.parametrize("spot", [70.0, 90.0, 100.0, 110.0, 130.0])
def test_put_satisfies_black_scholes_pde(spot):
    theta = put_theta(spot, K, R, VOL, T)
    gam = gamma(spot, K, R, VOL, T)
    delta = put_delta(spot, K, R, VOL, T)
    value = put_price(spot, K, R, VOL, T)

    pde = theta + 0.5 * VOL**2 * spot**2 * gam + R * spot * delta - R * value
    assert pde == pytest.approx(0, abs=1e-8)
