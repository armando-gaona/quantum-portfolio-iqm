"""Minimal test on the real machine: 1 circuit (6 stocks, Jun 2026, two rounds, 1,000 readings).

    python run_real_test.py              DRY RUN: does not connect to IQM or spend anything.
    python run_real_test.py --submit     Sends the circuit. SPENDS CREDITS. Asks for the token and a confirmation.

This was used once to learn how many credits a job costs (it cost 0.50 credits).
"""
import argparse
import json
import os
from datetime import datetime

from qiskit import transpile

import qaoa
from experiment import load_dials, measure
from model import DECISIONS, names, problem, statistics
from run_real import RESULTS, connect

N, K, ROUNDS, SHOTS = 6, 3, 2, 1000
DECISION = DECISIONS[-1]


def prepare():
    """The same problem and the same dials as everywhere else."""
    pr = problem(*statistics(DECISION, N), N, K)
    h, J = qaoa.ising(pr, K)
    dials = load_dials()[f"{N}-{DECISION:%Y-%m}-p{ROUNDS}"]
    return pr, qaoa.circuit(dials, h, J)


def report(x, pr):
    m = measure(x, pr)
    print(f"  Readings: {int(x.sum())}")
    print(f"  Valid (exactly {K} stocks): {m['valid_share']:.0%}")
    print(f"  Valid readings that are the best portfolio: {m['hit_rate']:.1%}  (random: {1 / len(pr['valid']):.1%})")
    print(f"  Times better than random: {m['x_random']:.1f}")
    print(f"  Most frequent valid portfolio: {names(max(pr['valid'], key=lambda z: x[z]), N)}")
    print(f"  Best portfolio (laptop):        {names(pr['best'], N)}")


def dry_run():
    pr, qc = prepare()
    print("DRY RUN: nothing is sent to IQM.\n")
    t = transpile(qc, backend=qaoa.fake_garnet(), optimization_level=3, seed_transpiler=qaoa.SEED)
    print(f"Circuit translated to Garnet: {t.count_ops().get('cz', 0)} two-qubit (cz) operations")
    print("\nNoisy simulator's prediction (the real machine will probably do worse):")
    report(qaoa.run_noisy(qc, SHOTS)[0], pr)


def submit():
    pr, qc = prepare()
    backend = connect()
    t = transpile(qc, backend=backend, optimization_level=3, seed_transpiler=qaoa.SEED)
    print(f"\nConnected. 1 circuit with {SHOTS} readings will be sent. This SPENDS CREDITS.")
    if input("Type SUBMIT to continue: ").strip() != "SUBMIT":
        print("Nothing was sent.")
        return
    job = backend.run(t, shots=SHOTS, use_timeslot=False)
    record = dict(job_id=str(job.job_id()), submitted=datetime.now().isoformat(), shots=SHOTS,
                  circuits=[dict(n=N, k=K, decision=f"{DECISION:%Y-%m}", rounds=ROUNDS, cz=t.count_ops().get("cz", 0))])
    print(f"Submitted: {record['job_id']}. Waiting...")
    record["counts"] = [job.result(timeout=900).get_counts()]
    with open(os.path.join(RESULTS, "real_test_1000_readings.json"), "w") as f:
        json.dump(record, f, indent=1)
    report(qaoa.to_array(record["counts"][0], N), pr)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description="Minimal test on IQM's real quantum computer.")
    args.add_argument("--submit", action="store_true", help="send the circuit (spends credits)")
    submit() if args.parse_args().submit else dry_run()
