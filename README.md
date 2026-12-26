# option-pricer

European option pricing with the Black-Scholes model, written in pure Python and fully tested.

Built while studying the *Equity and FX Derivatives* course of the Master in Quantitative Finance at AFI.
The goal is a small, readable library that grows with the course: pricing first, then Greeks, option
strategies and implied volatility.

## Features

- Black-Scholes prices for European calls and puts on a non-dividend-paying asset
- Cash-or-nothing digital calls and puts
- Input validation
- Tests based on model-free no-arbitrage results: put-call parity, digital parity, price bounds and limits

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

## Usage

```python
from option_pricer import call_price, put_price

call_price(spot=11.35, strike=11.35, rate=0.002, vol=0.115, maturity=2.0)  # 0.7570
put_price(spot=11.35, strike=11.35, rate=0.002, vol=0.115, maturity=2.0)   # 0.7117
```

## Running the tests

```bash
git clone https://github.com/Diegostvz/option-pricer.git
cd option-pricer
python -m venv .venv
.venv\Scripts\activate        # Windows (on macOS/Linux: source .venv/bin/activate)
pip install -r requirements-dev.txt
pytest -v
```

No runtime dependencies: the normal CDF comes from Python's `statistics.NormalDist`.

## Roadmap

- [x] Black-Scholes call, put and digital prices
- [ ] Greeks: delta, gamma, vega, theta, rho
- [ ] Option strategies (spreads, straddles, butterflies) built from vanilla legs
- [ ] Implied volatility
