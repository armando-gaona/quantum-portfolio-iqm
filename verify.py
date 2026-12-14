"""Independent checks of the laptop part. Changes no saved result (needs data/prices.csv).

A. Every portfolio score, recomputed from prices by another route (daily portfolio returns).
B. The circuit's numbers (h, J) give the same ranking as the QUBO.
C. Qiskit's exact simulator agrees with this project's own probability calculation (48 circuits).
D. A second, independent dial search (two rounds) reaches the same quality.

    python verify.py      about 45 minutes
"""
from itertools import combinations

import numpy as np
import pandas as pd
from qiskit.quantum_info import Statevector

import qaoa
from data import STOCKS, load_prices
from experiment import load_dials
from model import DECISIONS, RISK_AVERSION, SIZES, problem, statistics


def direct_score(prices, d, group):
    """Without model.py: daily returns of the equally weighted portfolio over the previous 12 months."""
    changes = prices[STOCKS].pct_change()
    window = changes.loc[(changes.index >= d - pd.DateOffset(years=1)) & (changes.index < d), list(group)].dropna()
    portfolio = window.mean(axis=1)
    return 252 * portfolio.mean() - RISK_AVERSION * 252 * portfolio.var()


def main():
    prices = load_prices()
    dials = load_dials()
    worst_a = worst_b = worst_c = 0
    tuning = []
    for n, k in SIZES:
        for d in DECISIONS:
            month = d.strftime("%Y-%m")
            pr = problem(*statistics(d, n, prices), n, k)
            # A
            direct = {g: direct_score(prices, d, [STOCKS[i] for i in g]) for g in combinations(range(n), k)}
            for g, v in direct.items():
                worst_a = max(worst_a, abs(v - pr["score"][sum(1 << i for i in g)]))
            assert sum(1 << i for i in max(direct, key=direct.get)) == pr["best"]
            # B: circuit energy = QUBO energy up to a positive scale and a constant
            h, J = qaoa.ising(pr, k)
            E = qaoa.energies(h, J, pr["x"])
            line = np.polyfit(pr["energy"], E, 1)
            worst_b = max(worst_b, np.abs(np.polyval(line, pr["energy"]) - E).max())
            assert line[0] > 0
            for p in (1, 2):
                t = dials[f"{n}-{month}-p{p}"]
                # C
                qc = qaoa.circuit(t, h, J)
                exact = Statevector(qc.remove_final_measurements(inplace=False)).probabilities()
                worst_c = max(worst_c, np.abs(exact - qaoa.distribution(t, E, n)).max())
                # D (one round uses a fixed grid, so only two rounds depend on the random start)
                if p == 2:
                    other = qaoa.tune(E, n, 2, dials[f"{n}-{month}-p1"], seed=123)
                    tuning.append(abs(qaoa.distribution(t, E, n) @ E - qaoa.distribution(other, E, n) @ E))
            print(n, month, "checked", flush=True)
    print("\nA. Largest score difference:", worst_a)
    print("B. Largest circuit vs QUBO difference:", worst_b)
    print("C. Largest Qiskit vs own calculation difference:", worst_c)
    print("D. Largest mean-energy difference between two independent searches:", max(tuning))


if __name__ == "__main__":
    main()
