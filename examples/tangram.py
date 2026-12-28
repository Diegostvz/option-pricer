"""Tangram exercise (course spreadsheet pag_114): decompose a payoff into options and price it.

The payoff at expiry is given as a table of (S_T, payoff) points. We rebuild it with vanilla calls and puts,
check the decomposition at every point and price it with Black-Scholes.
"""

import math

from option_pricer import (
    Leg,
    butterfly,
    call_spread,
    digital_as_call_spreads,
    payoff,
    price,
)

# Market data
SPOT, RATE, VOL, MATURITY = 11.35, 0.002, 0.115, 2.0

# Target payoff at expiry (the exercise statement)
TARGET = [
    (6.0, -3),
    (6.5, -2),
    (7.0, -1),
    (7.5, 0),
    (8.0, 0),
    (8.4, 0),
    (8.5, 3),
    (9.0, 3),
    (9.5, 3),
    (9.6, 0),
    (10.0, 0),
    (10.5, 0),
    (11.0, 1),
    (11.5, 2),
    (12.0, 1),
    (12.5, 0),
    (13.0, 0),
    (13.5, -1),
    (14.0, -2),
    (14.5, -3),
    (15.0, -3),
    (15.5, -3),
    (16.0, -3),
]


def build_tangram() -> list[Leg]:
    """Return the legs that replicate the target payoff, block by block from left to right."""
    left_tail = [Leg("put", 7.5, -2)]
    jump_up = digital_as_call_spreads(8.5, payout=3, width=0.1)
    jump_down = digital_as_call_spreads(9.6, payout=-3, width=0.1)
    triangle = butterfly(10.5, 11.5, 12.5, quantity=2)
    right_tail = call_spread(13, 14.5, -2)
    return left_tail + jump_up + jump_down + triangle + right_tail


def check_payoff(legs: list[Leg]) -> bool:
    """Print the target and replicated payoff at every point and return True if they all match."""

    all_ok = True
    for s_t, target in TARGET:
        replicated = payoff(legs, s_t)
        ok = math.isclose(replicated, target, abs_tol=1e-9)
        all_ok = all_ok and ok
        print(
            f"S_T = {s_t:5.1f} | target = {target:+.0f} | replicated = {replicated:+.2f} | {'OK' if ok else 'FAILED'}"
        )
    return all_ok


def main() -> None:
    legs = build_tangram()

    for leg in legs:
        print(f"{leg.kind:>4} {leg.strike:5.1f}  x {leg.quantity:+.0f}")

    valid_payoff = check_payoff(legs)

    print(f"Payoff matches the target at every point: {valid_payoff}")
    print(f"Fair price: {price(legs, SPOT, RATE, VOL, MATURITY):.4f}")


if __name__ == "__main__":
    main()
