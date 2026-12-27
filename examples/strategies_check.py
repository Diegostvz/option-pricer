"""Price simple option strategies with Black-Scholes and check them against no-arbitrage results.

Market data: S = 100, r = 3 %, vol = 20 %, T = 1 year. Every strategy is priced as the sum of its legs.
"""

import math

from option_pricer import call_price, digital_call_price, put_price

S, R, VOL, T = 100.0, 0.03, 0.20, 1.0
DISCOUNT = math.exp(-R * T)


def call(strike: float) -> float:
    """Black-Scholes call price for the market data above."""
    return call_price(S, strike, R, VOL, T)


def put(strike: float) -> float:
    """Black-Scholes put price for the market data above."""
    return put_price(S, strike, R, VOL, T)


def check(label: str, condition: bool) -> str:
    """Format a pass/fail check."""
    return f"{label}: {'OK' if condition else 'FAILED'}"


def main() -> None:
    # 1. Call spread 100-110: payoff between 0 and 10 at T.
    # Its price is the discounted expected payoff, so price <= 10*e^(-rT), with equality only if the
    # payoff were 10 in every scenario. price / (10*e^(-rT)) is the risk-neutral expected fraction of
    # the maximum payoff that the spread delivers.
    width = 110 - 100
    call_spread = call(100) - call(110)
    print("1. Call spread 100-110")
    print(
        f"   price = {call_spread:.4f} | max payoff = {width} | PV of max payoff = {width * DISCOUNT:.4f}"
    )
    print(
        f"   expected fraction of max payoff = {call_spread / (width * DISCOUNT):.1%}"
    )
    print(f"   {check('price < PV of max payoff', call_spread < width * DISCOUNT)}\n")

    # 2. Box spread 100-110 = call spread + put spread. Its payoff is 10 in every scenario,
    # so it is a zero-coupon bond worth 10·e^(-rT). This is model-free: it follows from put-call parity.
    put_spread = put(110) - put(100)
    box = call_spread + put_spread
    print("2. Box spread 100-110")
    print(f"   price = {box:.4f} | 10·e^(-rT) = {width * DISCOUNT:.4f}")
    print(
        f"   {check('box = PV of 10', math.isclose(box, width * DISCOUNT, abs_tol=1e-10))}\n"
    )

    # 3. ATM straddle: pure time value. The rule of thumb 0.8*S·σ·√T is the expected absolute move
    # of S_T; it is exact only for an ATM-forward straddle with r = 0, so we expect it to be close, not equal.
    straddle = call(100) + put(100)
    rule = math.sqrt(2 / math.pi) * S * VOL * math.sqrt(T)
    print("3. ATM straddle K = 100")
    print(
        f"   price = {straddle:.4f} | rule 0.8*S·σ·√T = {rule:.4f} | relative gap = {straddle / rule - 1:+.2%}\n"
    )

    # 4. Butterfly 90/100/110: payoff >= 0 everywhere, so its price must be >= 0.
    # A negative price would be an arbitrage; this is the convexity of the call price in the strike.
    butterfly = call(90) - 2 * call(100) + call(110)
    print("4. Butterfly 90/100/110")
    print(f"   price = {butterfly:.4f} | {check('price > 0', butterfly > 0)}\n")

    # 5. Digital paying 3 if S_T > 105, and its two call-spread approximations (30 spreads of width 0.1).
    # The spread ending at the strike pays at least as much as the digital in every scenario
    # (over-replication), the one starting at the strike pays at most as much (under-replication).
    # By dominance: under < exact < over.
    digital = 3 * digital_call_price(S, 105, R, VOL, T)
    over = 30 * (call(104.9) - call(105.0))
    under = 30 * (call(105.0) - call(105.1))
    print("5. Digital paying 3 if S_T > 105")
    print(
        f"   under-replication = {under:.4f} | exact = {digital:.4f} | over-replication = {over:.4f}"
    )
    print(f"   {check('under < exact < over', under < digital < over)}")


if __name__ == "__main__":
    main()
