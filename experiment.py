"""Laptop part: exact answer, random picking, and QAOA (noiseless and noisy simulator) on the 24 problems.

    python experiment.py        about 40 minutes on a laptop; writes results/simulation_*.csv and dials.json
"""
import json
import os

import numpy as np
import pandas as pd
from qiskit.quantum_info import Statevector

import qaoa
from model import DECISIONS, SIZES, names, problem, statistics

SHOTS = 20000
HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")


def measure(dist, pr):
    """Measures over valid proposals. dist can be counts or probabilities over all bit strings.

    hit_rate:   chance that ONE valid proposal is the exact best portfolio
    x_random:   hit_rate divided by random picking's chance (1 / number of valid portfolios)
    best_of_20: chance that the best portfolio appears among 20 valid proposals
    top10_*:    the same for the best 10% of portfolios
    """
    valid_total = dist[pr["valid"]].sum()
    hit = dist[pr["best"]] / valid_total
    top = dist[pr["top"]].sum() / valid_total
    return dict(valid_share=valid_total / dist.sum(), hit_rate=hit, x_random=hit * len(pr["valid"]),
                best_of_20=1 - (1 - hit) ** 20, top10_hit_rate=top, top10_best_of_20=1 - (1 - top) ** 20)


def load_dials():
    with open(os.path.join(RESULTS, "dials.json")) as f:
        return json.load(f)


def main():
    rows, dials = [], {}
    for n, k in SIZES:
        for d in DECISIONS:
            pr = problem(*statistics(d, n), n, k)
            base = dict(n=n, k=k, decision=d.strftime("%Y-%m"), portfolios=len(pr["valid"]),
                        best_portfolio=names(pr["best"], n))
            uniform = np.zeros(2**n)
            uniform[pr["valid"]] = 1
            rows.append({**base, "method": "random", "rounds": 0, **measure(uniform, pr)})

            h, J = qaoa.ising(pr, k)
            E = qaoa.energies(h, J, pr["x"])
            previous = None
            for p in (1, 2):
                t = qaoa.tune(E, n, p, previous)
                previous = t if p == 1 else previous
                ideal = qaoa.distribution(t, E, n)
                qc = qaoa.circuit(t, h, J)
                if d == DECISIONS[0]:  # control: the circuit does the same as the direct calculation
                    sv = Statevector(qc.remove_final_measurements(inplace=False)).probabilities()
                    assert np.allclose(sv, ideal, atol=1e-8)
                rows.append({**base, "method": "noiseless", "rounds": p, **measure(ideal, pr)})

                counts, cz = qaoa.run_noisy(qc, SHOTS)
                rows.append({**base, "method": "noisy", "rounds": p, **measure(counts, pr), "cz": cz,
                             "hits": int(counts[pr["best"]]), "valid_readings": int(counts[pr["valid"]].sum())})
                dials[f"{n}-{base['decision']}-p{p}"] = t.tolist()
            print(f"{n} stocks, {base['decision']}: done", flush=True)

    os.makedirs(RESULTS, exist_ok=True)
    f = pd.DataFrame(rows)
    f.to_csv(os.path.join(RESULTS, "simulation_detail.csv"), index=False)
    with open(os.path.join(RESULTS, "dials.json"), "w") as out:
        json.dump(dials, out, indent=1)
    summarize(f)


def summarize(f):
    cols = ["valid_share", "hit_rate", "x_random", "best_of_20", "top10_hit_rate", "top10_best_of_20"]
    r = f.groupby(["n", "method", "rounds"])[cols].mean()
    extra = f.assign(double=f.x_random >= 2).groupby(["n", "method", "rounds"]).agg(
        median=("x_random", "median"), worst=("x_random", "min"), best_case=("x_random", "max"),
        dates_at_least_double=("double", "sum"), dates_found_best_of_20=("best_of_20", "sum"), cz=("cz", "mean"))
    r = r.join(extra)
    # noisy: 95% margin of error from the limited number of readings, same weight per decision
    for (n, method, p), g in f[f.method == "noisy"].groupby(["n", "method", "rounds"]):
        error = 1.96 * np.sqrt((g.hit_rate * (1 - g.hit_rate) / g.valid_readings).sum()) / len(g) * g.portfolios.iloc[0]
        center = g.x_random.mean()
        r.loc[(n, method, p), ["margin_low", "margin_high"]] = center - error, center + error
    r.to_csv(os.path.join(RESULTS, "simulation_summary.csv"))
    print(r.round(3).to_string())


if __name__ == "__main__":
    main()
