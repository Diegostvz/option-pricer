"""Tests for option strategies."""

import math

import pytest

from option_pricer import (
    Leg,
    butterfly,
    call_price,
    call_spread,
    digital_as_call_spreads,
    digital_call_price,
    payoff,
    price,
    put_spread,
    straddle,
)

S, R, VOL, T = 100.0, 0.03, 0.20, 1.0


@pytest.mark.parametrize(
    "spot_at_expiry, expected", [(90, 0), (100, 0), (105, 5), (110, 10), (130, 10)]
)
def test_call_spread_payoff(spot_at_expiry, expected):
    """Call spread 100-110 pays 0 below 100, rises with slope 1 and is capped at 10."""
    assert payoff(call_spread(100, 110), spot_at_expiry) == pytest.approx(expected)


@pytest.mark.parametrize("spot_at_expiry, expected", [(80, 20), (100, 0), (120, 20)])
def test_straddle_payoff(spot_at_expiry, expected):
    """Straddle at 100 pays |S_T - 100|."""
    assert payoff(straddle(100), spot_at_expiry) == pytest.approx(expected)


@pytest.mark.parametrize(
    "spot_at_expiry, expected", [(85, 0), (95, 5), (100, 10), (105, 5), (115, 0)]
)
def test_butterfly_payoff(spot_at_expiry, expected):
    """Butterfly 90/100/110 is a triangle with peak 10 at 100."""
    assert payoff(butterfly(90, 100, 110), spot_at_expiry) == pytest.approx(expected)


def test_price_is_sum_of_legs():
    """The price of a call spread equals call(100) - call(110) priced separately."""
    expected = call_price(S, 100, R, VOL, T) - call_price(S, 110, R, VOL, T)
    assert price(call_spread(100, 110), S, R, VOL, T) == pytest.approx(
        expected, abs=1e-12
    )


def test_box_spread_is_a_bond():
    """Call spread + put spread 100-110 pays 10 in every scenario and is worth 10·e^(-rT)."""
    box = call_spread(100, 110) + put_spread(100, 110)
    for s_t in (50, 100, 105, 150):
        assert payoff(box, s_t) == pytest.approx(10)
    assert price(box, S, R, VOL, T) == pytest.approx(10 * math.exp(-R * T), abs=1e-10)


@pytest.mark.parametrize(
    "low, mid, high",
    [(90, 95, 100), (80, 85, 90), (110, 115, 120), (100, 110, 120), (30, 50, 70)],
)
def test_butterfly_price_positive(low, mid, high):
    """A butterfly never pays less than 0, so its price must be positive (no arbitrage)."""
    assert price(butterfly(low, mid, high), S, R, VOL, T) > 0


def test_digital_over_replication():
    """The call-spread approximation ending at the strike costs slightly more than the exact digital."""
    exact = 3 * digital_call_price(S, 105, R, VOL, T)
    legs = digital_as_call_spreads(105, payout=3, width=0.1)
    approx_price = price(legs, S, R, VOL, T)
    assert approx_price > exact
    assert approx_price == pytest.approx(exact, rel=1e-2)

    for s_t in (104, 104.5, 104.75, 104.9, 104.95, 105, 105.1, 105.5, 106):
        digital_payoff = 3.0 if s_t > 105 else 0.0
        # 30 * 0.1 is not exactly 3 in floating point, hence the small tolerance
        assert payoff(legs, s_t) >= digital_payoff - 1e-9


@pytest.mark.parametrize(
    "kind, strike, field",
    [("forward", 100, "kind"), ("call", 0, "strike"), ("put", -5, "strike")],
)
def test_invalid_leg_raises(kind, strike, field):
    """Unknown kinds and non-positive strikes raise ValueError naming the bad field."""
    with pytest.raises(ValueError, match=field):
        Leg(kind, strike)


def test_invalid_builders_raise():
    """Builders reject strikes in the wrong order or a butterfly with unequal wings."""
    with pytest.raises(ValueError, match="low < high"):
        call_spread(110, 100)
    with pytest.raises(ValueError, match="equally spaced"):
        butterfly(90, 100, 120)
