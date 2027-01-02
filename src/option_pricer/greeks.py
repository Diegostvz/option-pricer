"""Black-Scholes Greeks for European options on a non-dividend-paying asset.

Each Greek is the partial derivative of the Black-Scholes price with respect to one input.
"""

import math
from statistics import NormalDist

from option_pricer.black_scholes import d_minus, d_plus  # reuse it, don't rewrite it

_N = NormalDist()


def call_delta(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Sensitivity of the call price to the spot: Phi(d+). Between 0 and 1."""

    return _N.cdf(d_plus(spot, strike, rate, vol, maturity))


def put_delta(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Sensitivity of the put price to the spot. Between -1 and 0.

    Derived from put-call parity: differentiate c - p = S - K e^{-rT} with respect to S.
    """

    return call_delta(spot, strike, rate, vol, maturity) - 1


def gamma(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Sensitivity of the delta to the spot: phi(d+) / (S vol sqrt(T)).

    Same for calls and puts (put-call parity: the deltas differ by a constant).
    Positive for a long option, negative for a short one.
    """
    d1 = d_plus(spot, strike, rate, vol, maturity)
    return _N.pdf(d1) / (spot * vol * math.sqrt(maturity))


def call_theta(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Change in the call price as time passes (per year; divide by 255 for a daily figure).

    theta = -S phi(d+) vol / (2 sqrt(T)) - r K e^{-rT} Phi(d-). Usually negative for a long call.
    """
    d1 = d_plus(spot, strike, rate, vol, maturity)
    d2 = d_minus(spot, strike, rate, vol, maturity)
    return -spot * _N.pdf(d1) * vol / (
        2 * math.sqrt(maturity)
    ) - rate * strike * math.exp(-rate * maturity) * _N.cdf(d2)


def put_theta(
    spot: float, strike: float, rate: float, vol: float, maturity: float
) -> float:
    """Change in the put price as time passes (per year).

    From put-call parity: theta_put = theta_call + r K e^{-rT}. Can be positive for a deep ITM put.
    """
    return call_theta(spot, strike, rate, vol, maturity) + rate * strike * math.exp(
        -rate * maturity
    )


def vega(spot: float, strike: float, rate: float, vol: float, maturity: float) -> float:
    """Sensitivity of the price to the volatility: S sqrt(T) phi(d+), per unit of vol.

    Divide by 100 for the market convention (per vol point). Same for calls and puts.
    """
    d1 = d_plus(spot, strike, rate, vol, maturity)
    return spot * _N.pdf(d1) * math.sqrt(maturity)
