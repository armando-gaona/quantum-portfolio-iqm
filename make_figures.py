"""Writes docs/figures/probabilities.png: how the circuit reshapes the odds of the 20 portfolios.

    python make_figures.py

(The other illustrations in docs/figures were drawn for the presentation from the same numbers.)
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import qaoa
from experiment import load_dials
from model import DECISIONS, names, problem, statistics
from run_real import read_part

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    n, k, d = 6, 3, DECISIONS[-1]
    pr = problem(*statistics(d, n), n, k)
    h, J = qaoa.ising(pr, k)
    E = qaoa.energies(h, J, pr["x"])
    ideal = qaoa.distribution(load_dials()[f"{n}-{d:%Y-%m}-p1"], E, n)
    rec = read_part(f"{d:%Y-%m}")
    i = [j for j, c in enumerate(rec["circuits"]) if c["n"] == n and c["rounds"] == 1][0]
    real = qaoa.to_array(rec["counts"][i], n)
    order = pr["ranked"]
    ideal_share = ideal[order] / ideal[pr["valid"]].sum()
    real_share = real[order] / real[pr["valid"]].sum()

    plt.rcParams.update({"font.family": "Arial", "font.size": 11})
    fig, ax = plt.subplots(figsize=(11, 4.8), dpi=160)
    x = np.arange(len(order))
    ax.bar(x - 0.2, real_share * 100, 0.4, color="#8B5CF6", label="Real quantum computer (IQM Garnet)")
    ax.bar(x + 0.2, ideal_share * 100, 0.4, color="#2DE2E6", label="Ideal, noiseless circuit")
    ax.axhline(100 / len(order), color="#FFB547", lw=2, ls="--", label="Random picking (5% each)")
    ax.set_xticks(x, [f"#{r + 1}\n" + names(z, n).replace(" ", "\n") for r, z in enumerate(order)], fontsize=8)
    ax.set_ylabel("Share of valid readings (%)")
    ax.set_title("June 2026, pick 3 of 6, one round: the 20 portfolios ranked by Markowitz score")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "docs", "figures", "probabilities.png"))
    print("written docs/figures/probabilities.png")


if __name__ == "__main__":
    main()
