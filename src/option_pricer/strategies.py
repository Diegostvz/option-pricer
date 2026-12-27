"""Option strategies as lists of vanilla and digital legs.

A strategy is a list[Leg]. Its payoff and its price are the sums over its legs (superposition),
each multiplied by its signed quantity: positive = bought, negative = sold.
"""

import math
from dataclasses import dataclass

from option_pricer.black_scholes import (
    call_price,
    digital_call_price,
    digital_put_price,
    put_price,
)

# Payoff at expiry of one unit of each instrument, as a function of (S_T, K)
_PAYOFFS = {
    "call": lambda s, k: max(0.0, s - k),
    "put": lambda s, k: max(0.0, k - s),
    "digital_call": lambda s, k: 1.0 if s > k else 0.0,
    "digital_put": lambda s, k: 1.0 if s < k else 0.0,
}

# Black-Scholes pricer of each instrument (same signature: spot, strike, rate, vol, maturity)
_PRICERS = {
    "call": call_price,
    "put": put_price,
    "digital_call": digital_call_price,
    "digital_put": digital_put_price,
}


@dataclass(frozen=True)
class Leg:
    """One position in a strategy: instrument kind, strike and signed quantity."""

    kind: str
    strike: float
    quantity: float = 1.0

    def __post_init__(self) -> None:
        """Validate the leg as soon as it is created."""
        if self.kind not in _PAYOFFS:
            raise ValueError(
                f"kind {self.kind!r} not supported, use one of {sorted(_PAYOFFS)}"
            )
        if self.strike <= 0:
            raise ValueError(f"strike must be positive, got {self.strike}")


def payoff(legs: list[Leg], spot_at_expiry: float) -> float:
    """Return the payoff at expiry of a strategy for a given S_T."""
    return sum(
        leg.quantity * _PAYOFFS[leg.kind](spot_at_expiry, leg.strike) for leg in legs
    )


def price(
    legs: list[Leg], spot: float, rate: float, vol: float, maturity: float
) -> float:
    """Return the Black-Scholes price of a strategy today."""
    return sum(
        leg.quantity * _PRICERS[leg.kind](spot, leg.strike, rate, vol, maturity)
        for leg in legs
    )


def call_spread(low: float, high: float, quantity: float = 1.0) -> list[Leg]:
    """Bull call spread: buy a call at `low`, sell a call at `high`."""

    if low >= high:
        raise ValueError(
            f"strikes must satisfy low < high, got low = {low}, high = {high}"
        )

    return [Leg("call", low, quantity), Leg("call", high, -quantity)]


def put_spread(low: float, high: float, quantity: float = 1.0) -> list[Leg]:
    """Bear put spread: buy a put at `high`, sell a put at `low`."""

    if low >= high:
        raise ValueError(
            f"strikes must satisfy low < high, got low = {low}, high = {high}"
        )

    return [Leg("put", high, quantity), Leg("put", low, -quantity)]


def straddle(strike: float, quantity: float = 1.0) -> list[Leg]:
    """Long straddle: buy a call and a put at the same strike."""
    return [Leg("call", strike, quantity), Leg("put", strike, quantity)]


def butterfly(low: float, mid: float, high: float, quantity: float = 1.0) -> list[Leg]:
    """Long call butterfly: +1 call at `low`, -2 calls at `mid`, +1 call at `high`."""

    if not (low < mid < high):
        raise ValueError(
            f"strikes must satisfy low < mid < high, got: low = {low}, mid = {mid}, high = {high}"
        )
    if not math.isclose(high - mid, mid - low):
        raise ValueError(
            f"strikes must be equally spaced, got: low = {low}, mid = {mid}, high = {high}"
        )

    return [
        Leg("call", low, quantity),
        Leg("call", mid, -2 * quantity),
        Leg("call", high, quantity),
    ]


def digital_as_call_spreads(strike: float, payout: float, width: float) -> list[Leg]:
    """Over-replicate a digital call paying `payout` if S_T > strike with call spreads ending at the strike."""

    if width <= 0:
        raise ValueError(f"width must be positive, got {width}")

    low = strike - width
    high = strike
    quantity = payout / width

    return call_spread(low, high, quantity)
