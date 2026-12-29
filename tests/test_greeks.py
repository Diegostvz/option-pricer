import math

import pytest

from option_pricer import call_delta, call_price, put_delta, put_price

S, K, R, VOL, T = 100.0, 100.0, 0.03, 0.20, 1.0
H = 1e-4  # bump for finite differences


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
    assert diff == pytest.approx(1, abs=1e-4)


@pytest.mark.parametrize(
    "spot", [50.0, 60.0, 70.0, 80.0, 90.0, 100.0, 110.0, 120.0, 130.0, 140.0, 150.0]
)
def test_call_delta_bounds(spot):
    assert 0 <= call_delta(spot, K, R, VOL, T) <= 1


def test_call_delta_limits():
    s_OTM = 20
    s_ITM = 500
    delta_c_OTM = call_delta(s_OTM, K, R, VOL, T)
    delta_c_ITM = call_delta(s_ITM, K, R, VOL, T)

    assert delta_c_OTM == pytest.approx(0, abs=1e-4)
    assert delta_c_ITM == pytest.approx(1, abs=1e-4)


def test_atm_call_delta_above_half():
    s_0 = K
    assert call_delta(s_0, K, R, VOL, T) > 0.5


def test_delta_is_half_at_s_star():
    s_star = K * math.exp(-(R + VOL**2 / 2) * T)

    assert call_delta(s_star, K, R, VOL, T) == pytest.approx(0.5, abs=1e-4)
