"""The experiment on the real quantum computer (IQM Garnet through IQM Resonance), in parts.

    python run_real.py                    DRY RUN: shows the plan, what is done and the estimated cost.
    python run_real.py --submit latest    Jun 2026: 3 sizes, with 1 and 2 rounds (1 job, 6 circuits).
    python run_real.py --submit rest      The other 7 dates, 3 sizes, 2 rounds (7 jobs).
    python run_real.py --summary          Tables from the results already saved. Does not connect.

--submit SPENDS CREDITS and asks you to type SUBMIT. A part that already has results is never sent
again; if a job was sent but its result did not arrive, it is retrieved instead of resent.

Your IQM token is read from the IQM_TOKEN environment variable, or asked for (hidden) when needed.
It is never printed, saved or written into this repository.
"""
import argparse
import json
import math
import os
from datetime import datetime
from getpass import getpass

import numpy as np
import pandas as pd
from qiskit import transpile

import qaoa
from experiment import load_dials, measure
from model import DECISIONS, SIZES, names, problem, statistics

SHOTS = 4000
SERVER, DEVICE = "https://resonance.iqm.tech", "garnet"
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def connect():
    from iqm.qiskit_iqm import IQMProvider

    token = os.environ.get("IQM_TOKEN") or getpass("Paste your IQM token (hidden) and press Enter: ").strip()
    return IQMProvider(SERVER, quantum_computer=DEVICE, token=token).get_backend()


def parts():
    """Each part is one job: a list of circuits (n, k, decision, rounds)."""
    latest = DECISIONS[-1]
    p = [(f"{latest:%Y-%m}", [(n, k, latest, r) for n, k in SIZES for r in (2, 1)])]
    for d in reversed(DECISIONS[:-1]):  # newest to oldest
        p.append((f"{d:%Y-%m}", [(n, k, d, 2) for n, k in SIZES]))
    return p


def path(name):
    return os.path.join(RESULTS, f"real_{name}.json")


def read_part(name):
    if not os.path.exists(path(name)):
        return None
    with open(path(name), encoding="utf-8") as f:
        return json.load(f)


def save_part(name, record):
    with open(path(name), "w", encoding="utf-8") as f:
        json.dump(record, f, indent=1)


def estimate(circuits):
    """From the first test: about 0.42 ms per reading plus 0.08 s per circuit; 0.50 credits per second."""
    return 0.5 * math.ceil(len(circuits) * (SHOTS * 0.00042 + 0.08))


def build(circuits, backend):
    dials = load_dials()
    ready = []
    for n, k, d, r in circuits:
        pr = problem(*statistics(d, n), n, k)
        h, J = qaoa.ising(pr, k)
        qc = qaoa.circuit(dials[f"{n}-{d:%Y-%m}-p{r}"], h, J)
        ready.append(transpile(qc, backend=backend, optimization_level=3, seed_transpiler=qaoa.SEED))
    return ready


def receive(name, job, record):
    try:
        result = job.result(timeout=900)
    except (Exception, KeyboardInterrupt) as error:
        print(f"  The result did not arrive ({type(error).__name__}). The job IS already submitted.")
        print("  Run the same command again: it will retrieve it without resending.")
        raise SystemExit(1)
    if not result.success:
        print(f"  The job failed. Check it on the IQM Resonance 'Jobs' page. To retry, delete {path(name)}")
        raise SystemExit(1)
    counts = result.get_counts()
    record["counts"] = counts if isinstance(counts, list) else [counts]
    save_part(name, record)
    print(f"  Done, saved in {path(name)}")


def submit(which):
    chosen = [(nm, c) for nm, c in parts() if (nm == parts()[0][0]) == (which == "latest")]
    pending = [(nm, c) for nm, c in chosen if "counts" not in (read_part(nm) or {})]
    if not pending:
        print("All of that already has results. Nothing is sent.")
        return summary()
    new = [(nm, c) for nm, c in pending if read_part(nm) is None]
    print(f"Jobs to submit: {len(new)} | to retrieve (already submitted): {len(pending) - len(new)}")
    for nm, c in new:
        print(f"  {nm}: {len(c)} circuits of {SHOTS} readings, about {estimate(c):.1f} credits")
    backend = connect()
    if new:
        print(f"Estimated total: {sum(estimate(c) for _, c in new):.1f} credits (an estimate; it can vary).")
        print("Write down your current credits (web: Account > Credits).")
        if input("Type SUBMIT to continue: ").strip() != "SUBMIT":
            print("Nothing was sent.")
            return
    for nm, circuits in pending:
        print(f"\n{nm}:")
        record = read_part(nm)
        if record:
            receive(nm, backend.retrieve_job(record["job_id"]), record)
            continue
        ready = build(circuits, backend)
        try:
            job = backend.run(ready, shots=SHOTS, use_timeslot=False)
        except Exception as error:
            print(f"  Could not submit: {error}")
            print("  Before retrying, check the 'Jobs' page to make sure it was not submitted.")
            raise SystemExit(1)
        record = dict(job_id=str(job.job_id()), submitted=datetime.now().isoformat(), shots=SHOTS,
                      circuits=[dict(n=n, k=k, decision=f"{d:%Y-%m}", rounds=r, cz=t.count_ops().get("cz", 0))
                                for (n, k, d, r), t in zip(circuits, ready)])
        save_part(nm, record)  # before waiting, so the job id is never lost
        print(f"  Submitted: {record['job_id']}")
        receive(nm, job, record)
    print("\nCheck on the web how many credits are left.")
    summary()


def table():
    sim = pd.read_csv(os.path.join(RESULTS, "simulation_detail.csv"))
    sim = sim[sim.method == "noisy"].set_index(["n", "decision", "rounds"])
    rows = []
    for name, _ in parts():
        rec = read_part(name)
        if not rec or "counts" not in rec:
            continue
        for c, counts in zip(rec["circuits"], rec["counts"]):
            n, k = c["n"], c["k"]
            pr = problem(*statistics(pd.Timestamp(c["decision"] + "-01"), n), n, k)
            x = qaoa.to_array(counts, n)
            m = measure(x, pr)
            top_valid = max(pr["valid"], key=lambda z: x[z])
            rows.append(dict(n=n, decision=c["decision"], rounds=c["rounds"], valid_share=m["valid_share"],
                             hit_rate=m["hit_rate"], x_random=m["x_random"],
                             noisy_simulator_x_random=sim.loc[(n, c["decision"], c["rounds"]), "x_random"],
                             best_of_20=m["best_of_20"], top10_hit_rate=m["top10_hit_rate"],
                             valid_readings=int(x[pr["valid"]].sum()), hits=int(x[pr["best"]]),
                             most_frequent_valid_is_best=bool(top_valid == pr["best"]),
                             most_frequent_valid=names(top_valid, n), best_portfolio=names(pr["best"], n)))
    return pd.DataFrame(rows)


def summary():
    t = table()
    if t.empty:
        print("No real-machine results yet.")
        return
    t.to_csv(os.path.join(RESULTS, "real_detail.csv"), index=False)
    print("\nPer circuit (times better than random: real machine and noisy simulator):")
    print(t.drop(columns=["most_frequent_valid", "best_portfolio"]).round(3).to_string(index=False))
    g = t.assign(double=t.x_random >= 2).groupby(["n", "rounds"])
    s = pd.DataFrame({"dates": g.size(), "hit_rate": g.hit_rate.mean(), "x_random": g.x_random.mean(),
                      "median_x_random": g.x_random.median(), "dates_at_least_double": g.double.sum(),
                      "dates_found_best_of_20": g.best_of_20.sum(), "top10_hit_rate": g.top10_hit_rate.mean(),
                      "valid_share": g.valid_share.mean(), "most_frequent_valid_is_best": g.most_frequent_valid_is_best.sum()})
    # 95% margin of error from the limited number of readings, same weight per decision
    for (n, r), grp in t.groupby(["n", "rounds"]):
        portfolios = len(problem(*statistics(DECISIONS[-1], n), n, n // 2)["valid"])
        err = 1.96 * np.sqrt((grp.hit_rate * (1 - grp.hit_rate) / grp.valid_readings).sum()) / len(grp) * portfolios
        s.loc[(n, r), ["margin_low", "margin_high"]] = grp.x_random.mean() - err, grp.x_random.mean() + err
    s.to_csv(os.path.join(RESULTS, "real_summary.csv"))
    print("\nPer size:")
    print(s.round(3).to_string())


def dry_run():
    print("DRY RUN: does not connect to IQM.\n")
    for name, c in parts():
        rec = read_part(name)
        state = "done" if rec and "counts" in rec else "submitted, result pending" if rec else "pending"
        print(f"  {name:8} {len(c)} circuits  ~{estimate(c):4.1f} credits  {state}")
    print(f"\n  Whole experiment: ~{sum(estimate(c) for _, c in parts()):.1f} credits")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description="The experiment on IQM's real quantum computer, in parts.")
    args.add_argument("--submit", choices=["latest", "rest"], help="submit that part (spends credits)")
    args.add_argument("--summary", action="store_true", help="tables from the saved results")
    a = args.parse_args()
    if a.submit:
        submit(a.submit)
    elif a.summary:
        summary()
    else:
        dry_run()
