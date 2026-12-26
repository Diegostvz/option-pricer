"""Tests for the Black-Scholes pricer."""

import math

import pytest

from option_pricer import (
    call_price,
    digital_call_price,
    digital_put_price,
    put_price,
)

# Reference case (checked against the course spreadsheet pag_102.bs)
S, K, R, VOL, T = 11.35, 11.35, 0.002, 0.115, 2.0

# (spot, strike, maturity) combinations: ATM, ITM, OTM, short and long maturities
CASES = [
    (11.35, 11.35, 2.0),
    (13.0, 11.35, 1.0),
    (9.0, 11.35, 0.5),
    (100.0, 90.0, 0.25),
    (50.0, 60.0, 3.0),
]


def test_reference_values():
    """Call and put match the known values of the course spreadsheet."""
    assert call_price(S, K, R, VOL, T) == pytest.approx(0.7570, abs=1e-4)
    assert put_price(S, K, R, VOL, T) == pytest.approx(0.7117, abs=1e-4)


@pytest.mark.parametrize("spot, strike, maturity", CASES)
def test_put_call_parity(spot, strike, maturity):
    """c - p = S - K·e^(-rT)."""
    c = call_price(spot, strike, R, VOL, maturity)
    p = put_price(spot, strike, R, VOL, maturity)
    forward_value = spot - strike * math.exp(-R * maturity)
    assert c - p == pytest.approx(forward_value, abs=1e-12)


@pytest.mark.parametrize("spot, strike, maturity", CASES)
def test_digital_parity(spot, strike, maturity):
    """Digital call + digital put = e^(-rT)."""
    c = digital_call_price(spot, strike, R, VOL, maturity)
    p = digital_put_price(spot, strike, R, VOL, maturity)
    assert c + p == pytest.approx(math.exp(-R * maturity), abs=1e-12)


@pytest.mark.parametrize("spot, strike, maturity", CASES)
def test_no_arbitrage_bounds(spot, strike, maturity):
    """max(0, S - K·e^(-rT)) <= c <= S and max(0, K·e^(-rT) - S) <= p <= K·e^(-rT)."""
    c = call_price(spot, strike, R, VOL, maturity)
    p = put_price(spot, strike, R, VOL, maturity)
    pv_strike = strike * math.exp(-R * maturity)
    assert max(0.0, spot - pv_strike) <= c <= spot
    assert max(0.0, pv_strike - spot) <= p <= pv_strike


@pytest.mark.parametrize("spot", [9.0, 11.0, 12.0, 14.0])
def test_converges_to_payoff_at_expiry(spot):
    """As T -> 0 the price tends to the payoff max(0, S - K) for calls and max(0, K - S) for puts."""
    maturity = 1e-10
    assert call_price(spot, K, R, VOL, maturity) == pytest.approx(
        max(0.0, spot - K), abs=1e-4
    )
    assert put_price(spot, K, R, VOL, maturity) == pytest.approx(
        max(0.0, K - spot), abs=1e-4
    )


@pytest.mark.parametrize("spot", [9.0, 11.0, 12.0, 14.0])
def test_zero_volatility_limit(spot):
    """As vol -> 0 the call tends to max(0, S - K·e^(-rT))."""
    # With zero volatility S_T is deterministic: S_T = S·e^(rT). The payoff max(0, S·e^(rT) - K)
    # is received at T, so its value today is e^(-rT)·max(0, S·e^(rT) - K) = max(0, S - K·e^(-rT)).
    vol = 1e-8
    expected = max(0.0, spot - K * math.exp(-R * T))
    assert call_price(spot, K, R, vol, T) == pytest.approx(expected, abs=1e-4)


def test_monotonicity():
    """The call increases with S and vol, and decreases with K."""
    base = call_price(S, K, R, VOL, T)
    assert call_price(S + 1, K, R, VOL, T) > base
    assert call_price(S, K, R, VOL + 0.01, T) > base
    assert call_price(S, K + 1, R, VOL, T) < base


@pytest.mark.parametrize(
    "spot, strike, vol, maturity, field",
    [
        (0.0, K, VOL, T, "spot"),
        (S, -1.0, VOL, T, "strike"),
        (S, K, 0.0, T, "vol"),
        (S, K, VOL, -0.5, "maturity"),
    ],
)
def test_invalid_inputs_raise(spot, strike, vol, maturity, field):
    """Non-positive spot, strike, vol or maturity raise ValueError naming the bad input."""
    with pytest.raises(ValueError, match=field):
        call_price(spot, strike, R, vol, maturity)
