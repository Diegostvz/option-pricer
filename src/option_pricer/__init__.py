"""Option pricing library."""

from option_pricer.black_scholes import (
    call_price,
    d_minus,
    d_plus,
    digital_call_price,
    digital_put_price,
    put_price,
)
from option_pricer.greeks import (
    call_delta,
    call_theta,
    gamma,
    put_delta,
    put_theta,
    vega,
)
from option_pricer.strategies import (
    Leg,
    butterfly,
    call_spread,
    digital_as_call_spreads,
    payoff,
    price,
    put_spread,
    straddle,
)

__all__ = [
    "Leg",
    "butterfly",
    "call_delta",
    "call_price",
    "call_spread",
    "call_theta",
    "d_minus",
    "d_plus",
    "digital_as_call_spreads",
    "digital_call_price",
    "digital_put_price",
    "gamma",
    "payoff",
    "price",
    "put_delta",
    "put_price",
    "put_spread",
    "put_theta",
    "straddle",
    "vega",
]
