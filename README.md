# option-pricer

European option pricing with the Black-Scholes model, written in pure Python and fully tested.

Built while studying the *Equity and FX Derivatives* course of the Master in Quantitative Finance at AFI.
The goal is a small, readable library that grows with the course: pricing first, then option strategies,
Greeks and implied volatility.

![Payoff at expiry vs Black-Scholes value today of common strategies](docs/images/strategies_overview.png)

## Features

- Black-Scholes prices for European calls and puts on a non-dividend-paying asset
- Cash-or-nothing digital calls and puts
- Option strategies as lists of legs: payoff at expiry and price today by superposition
- Ready-made strategies: call spread, put spread, straddle, butterfly and digital replication with call spreads
- Input validation
- Tests based on model-free no-arbitrage results: put-call parity, digital parity, price bounds and limits,
  box spread = zero-coupon bond, butterfly price > 0, digital over-replication
- DDelta, gamma, theta and vega of calls and puts, tested against finite differences, put-call parity and the Black-Scholes PD

## Model

For spot $S$, strike $K$, risk-free rate $r$, volatility $\sigma$ and maturity $T$:

$$
d_{\pm} = \frac{\ln(S/K) + \left(r \pm \tfrac{\sigma^2}{2}\right)T}{\sigma\sqrt{T}}
$$

$$
c = S\,\Phi(d_+) - K e^{-rT}\,\Phi(d_-), \qquad
p = K e^{-rT}\,\Phi(-d_-) - S\,\Phi(-d_+)
$$

$$
c_{\text{digital}} = e^{-rT}\,\Phi(d_-), \qquad
p_{\text{digital}} = e^{-rT}\,\Phi(-d_-)
$$

where $\Phi$ is the standard normal CDF. $\Phi(d_-)$ is the risk-neutral probability that the call
finishes in the money.

A strategy is a list of legs, each with a kind, a strike and a signed quantity (positive = bought,
negative = sold). Its payoff and its price are the sums over its legs.

## Usage

```python
from option_pricer import Leg, butterfly, call_price, call_spread, payoff, price

call_price(spot=11.35, strike=11.35, rate=0.002, vol=0.115, maturity=2.0)  # 0.7570

spread = call_spread(100, 110)              # +1 call 100, -1 call 110
payoff(spread, spot_at_expiry=105)          # 5.0
price(spread, spot=100, rate=0.03, vol=0.20, maturity=1.0)  # 4.1200

# Strategies are lists, so they can be combined with +
condor = call_spread(90, 100) + [Leg("call", 110, -1), Leg("call", 120, 1)]
```

See [`examples/strategies_check.py`](examples/strategies_check.py) for spreads, a box spread, a straddle,
a butterfly and a digital priced and checked against no-arbitrage results.

## Example: a tangram exercise

A typical exam problem gives a payoff at expiry as a table and asks for its fair price. The payoff is
decomposed into vanilla options (puts for the left tail, call spreads for jumps, a butterfly for the
triangle, a sold call spread for the right tail), checked at every point and priced by superposition.
See [`examples/tangram.py`](examples/tangram.py).

![Tangram payoff rebuilt with options and its value today](docs/images/tangram.png)

## Plots

[`examples/plot_payoffs.py`](examples/plot_payoffs.py) draws, for each strategy, the payoff at expiry and
its Black-Scholes value today; the gap between both curves is the time value. Figures are saved in
`plots/`, which is not tracked by git; `--docs` refreshes the README images in `docs/images/`.

```bash
pip install -e ".[plot]"
python examples/plot_payoffs.py            # all figures in plots/
python examples/plot_payoffs.py --docs     # also update docs/images/
```

The plotting script was written with the help of Claude (Anthropic), as it is a visualisation utility and
not part of the pricing logic. The library, its tests and the other examples are my own work.

## Installation and tests

```bash
git clone https://github.com/Diegostvz/option-pricer.git
cd option-pricer
python -m venv .venv
.venv\Scripts\activate        # Windows (on macOS/Linux: source .venv/bin/activate)
pip install -e .
pip install -r requirements-dev.txt
pytest -v
python examples/strategies_check.py
```

No runtime dependencies: the normal CDF comes from Python's `statistics.NormalDist`.
matplotlib is only needed for the plots (optional `plot` extra).

## Roadmap

- [x] Black-Scholes call, put and digital prices
- [x] Option strategies built from vanilla and digital legs
- [x] Tangram example and payoff plots
- [ ] Greeks: delta ✓, gamma ✓, vega ✓, theta ✓, rho
- [ ] Greeks of a strategy
- [ ] Implied volatility