"""Black-Scholes Greeks for European options on a non-dividend-paying asset.

Each Greek is the partial derivative of the Black-Scholes price with respect to one input.
"""

import math
from statistics import NormalDist

from option_pricer.black_scholes import d_plus  # reuse it, don't rewrite it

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
