"""Generate the article's numerical likelihood curves (requires matplotlib)."""
from pathlib import Path
from math import exp

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from likelihood_demo import log_likelihood


def main():
    available = {font.name for font in font_manager.fontManager.ttflist}
    if "Malgun Gothic" in available:
        plt.rcParams["font.family"] = "Malgun Gothic"
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["font.size"] = 12
    grid = [i / 1000 for i in range(1, 1000)]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), layout="constrained")
    fig.set_facecolor("#fbf8ef")
    for ax in axes:
        ax.set_facecolor("#fbf8ef")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(alpha=0.18)
        ax.set_xlabel("앞면 확률 p")
        ax.axvline(0.7, color="#aaa", linestyle=":")
    for n, k, color in [(10, 7, "#188b89"), (100, 70, "#c48b18")]:
        maximum = log_likelihood(0.7, k, n)
        relative = [exp(log_likelihood(p, k, n) - maximum) for p in grid]
        axes[0].plot(grid, relative, label=f"n={n}, k={k}", color=color, lw=2.5)
    axes[0].set(title="표본 크기에 따른 상대우도", ylabel="L(p) / L(0.7)", ylim=(0, 1.07))
    axes[0].legend()
    axes[1].plot(grid, [log_likelihood(p) for p in grid], color="#188b89", lw=2.5)
    axes[1].scatter([0.7], [log_likelihood(0.7)], color="#c48b18", zorder=3)
    axes[1].set(title="10번 중 앞면 7번의 로그우도", ylabel="log L(p)", ylim=(-22, 0))
    root = Path(__file__).resolve().parents[3]
    target = root / "assets/img/2026-12-16-likelihood-maximum-likelihood-guide-curves.png"
    fig.savefig(target, dpi=170)
    print(target)


if __name__ == "__main__":
    main()
