"""Black-Scholes pricing of European options on a non-dividend-paying asset."""

import math
from statistics import NormalDist

_N = NormalDist()  # standard normal distribution: _N.cdf(x) = Φ(x)


def _validate(spot: float, strike: float, vol: float, maturity: float) -> None:
    """Raise ValueError if any input that must be positive is not."""
    if spot <= 0:
        raise ValueError(f"spot must be positive, got {spot}")
    if strike <= 0:
        raise ValueError(f"strike must be positive, got {strike}")
    if vol <= 0:
        raise ValueError(f"vol must be positive, got {vol}")
    if maturity <= 0:
        raise ValueError(f"maturity must be positive, got {maturity}")


def d_plus(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Return d+ = [ln(S/K) + (r + σ²/2)T] / (σ√T)."""
    _validate(spot, strike, vol, maturity)
    return (math.log(spot / strike) + (rate + vol**2 / 2) * maturity) / (
        vol * math.sqrt(maturity)
    )


def d_minus(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Return d- = d+ - σ√T."""
    return d_plus(spot, strike, rate, vol, maturity) - vol * math.sqrt(maturity)


def call_price(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Return the Black-Scholes price of a European call."""
    d1 = d_plus(spot, strike, rate, vol, maturity)
    d2 = d1 - vol * math.sqrt(maturity)
    return spot * _N.cdf(d1) - strike * math.exp(-rate * maturity) * _N.cdf(d2)


def put_price(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Return the Black-Scholes price of a European put."""
    d1 = d_plus(spot, strike, rate, vol, maturity)
    d2 = d1 - vol * math.sqrt(maturity)
    return strike * math.exp(-rate * maturity) * _N.cdf(-d2) - spot * _N.cdf(-d1)


def digital_call_price(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Return the price of a cash-or-nothing call paying 1 if S_T > K."""
    d2 = d_minus(spot, strike, rate, vol, maturity)
    return math.exp(-rate * maturity) * _N.cdf(d2)


def digital_put_price(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Return the price of a cash-or-nothing put paying 1 if S_T < K."""
    d2 = d_minus(spot, strike, rate, vol, maturity)
    return math.exp(-rate * maturity) * _N.cdf(-d2)
