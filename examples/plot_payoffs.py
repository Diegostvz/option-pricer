"""Plot the payoff at expiry and the Black-Scholes value today of common option strategies.

Each figure shows, as a function of the underlying price:
  * the payoff at expiry (solid line), and
  * the value of the strategy today with Black-Scholes (dashed line).
The gap between both curves is the time value of the strategy.

Usage (from the repository root, with the virtual environment active):
    pip install -e ".[plot]"
    python examples/plot_payoffs.py            # saves every figure in plots/ (ignored by git)
    python examples/plot_payoffs.py --docs     # also refreshes the README images in docs/images/
    python examples/plot_payoffs.py --show     # also opens the figures in a window

Note: this plotting script was written with the help of Claude (Anthropic), since it is a visualisation
utility and not part of the pricing logic. The pricing library and its tests were written by the author.
"""

import argparse
import shutil
import sys
from pathlib import Path

import matplotlib

if "--show" not in sys.argv:
    matplotlib.use("Agg")  # no window needed when only saving files

import matplotlib.pyplot as plt

from option_pricer import Leg, butterfly, call_spread, digital_as_call_spreads, payoff, price, put_spread, straddle

ROOT = Path(__file__).resolve().parent.parent
PLOTS_DIR = ROOT / "plots"
DOCS_DIR = ROOT / "docs" / "images"
README_FIGURES = ["strategies_overview.png", "tangram.png"]

# Generic market data for the textbook strategies
SPOT, RATE, VOL, MATURITY = 100.0, 0.03, 0.20, 1.0

STRATEGIES: dict[str, list[Leg]] = {
    "Long call 100": [Leg("call", 100)],
    "Long put 100": [Leg("put", 100)],
    "Bull call spread 100-110": call_spread(100, 110),
    "Bear put spread 90-100": put_spread(90, 100),
    "Long straddle 100": straddle(100),
    "Butterfly 90/100/110": butterfly(90, 100, 110),
    "Iron condor 85/90/110/115": put_spread(85, 90, -1) + call_spread(110, 115, -1),
    "Digital call 105 (pays 10)": digital_as_call_spreads(105, payout=10, width=0.5),
}


def grid(low: float, high: float, n: int = 400) -> list[float]:
    """Evenly spaced points between low and high (both included)."""
    step = (high - low) / (n - 1)
    return [low + i * step for i in range(n)]


def plot_strategy(ax, legs: list[Leg], title: str, spot: float, rate: float, vol: float, maturity: float,
                  low: float, high: float) -> None:
    """Draw the payoff at expiry and the value today of one strategy on the given axes."""
    xs = grid(low, high)
    ax.plot(xs, [payoff(legs, x) for x in xs], lw=2, label="Payoff at expiry")
    ax.plot(xs, [price(legs, x, rate, vol, maturity) for x in xs], lw=1.5, ls="--", label="Value today (BS)")
    ax.axhline(0, color="grey", lw=0.6)
    ax.axvline(spot, color="grey", lw=0.6, ls=":")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("Underlying price")
    ax.grid(alpha=0.3)


def save(fig, name: str) -> Path:
    """Save a figure in plots/ and return its path."""
    PLOTS_DIR.mkdir(exist_ok=True)
    path = PLOTS_DIR / name
    fig.savefig(path, dpi=150, bbox_inches="tight")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot payoffs and Black-Scholes values of option strategies.")
    parser.add_argument("--docs", action="store_true", help="copy the README figures to docs/images/")
    parser.add_argument("--show", action="store_true", help="open the figures in a window")
    args = parser.parse_args()

    saved = []

    # One figure per strategy
    for title, legs in STRATEGIES.items():
        fig, ax = plt.subplots(figsize=(6, 4))
        plot_strategy(ax, legs, title, SPOT, RATE, VOL, MATURITY, 70, 130)
        ax.legend(fontsize=8)
        name = title.lower().split(" (")[0].replace(" ", "_").replace("/", "-") + ".png"
        saved.append(save(fig, name))
        plt.close(fig) if not args.show else None

    # Overview grid with all of them
    fig, axes = plt.subplots(2, 4, figsize=(16, 7), sharex=True)
    for ax, (title, legs) in zip(axes.flat, STRATEGIES.items()):
        plot_strategy(ax, legs, title, SPOT, RATE, VOL, MATURITY, 70, 130)
    axes.flat[0].legend(fontsize=8)
    fig.suptitle(f"Payoff at expiry vs value today  (S = {SPOT:g}, r = {RATE:.0%}, vol = {VOL:.0%}, T = {MATURITY:g}y)")
    fig.tight_layout()
    saved.append(save(fig, "strategies_overview.png"))

    # The tangram exercise
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from tangram import MATURITY as T_TG, RATE as R_TG, SPOT as S_TG, TARGET, VOL as V_TG, build_tangram

    legs = build_tangram()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    plot_strategy(ax, legs, f"Tangram: fair price {price(legs, S_TG, R_TG, V_TG, T_TG):.4f}",
                  S_TG, R_TG, V_TG, T_TG, 5.5, 16.5)
    ax.scatter([s for s, _ in TARGET], [p for _, p in TARGET], s=18, color="black", zorder=3,
               label="Target payoff (exercise)")
    ax.legend(fontsize=8)
    saved.append(save(fig, "tangram.png"))

    print(f"Saved {len(saved)} figures in {PLOTS_DIR}")

    if args.docs:
        DOCS_DIR.mkdir(parents=True, exist_ok=True)
        for name in README_FIGURES:
            shutil.copy(PLOTS_DIR / name, DOCS_DIR / name)
        print(f"Copied {', '.join(README_FIGURES)} to {DOCS_DIR}")

    if args.show:
        plt.show()


if __name__ == "__main__":
    main()
