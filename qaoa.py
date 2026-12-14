"""QAOA: from the QUBO to qubit numbers, dial tuning on the laptop, the circuit, and the noisy simulator.

See docs/HOW_IT_WORKS.md for the ideas behind each step.
"""
import numpy as np
from qiskit import QuantumCircuit, transpile
from scipy.optimize import minimize

SEED = 7


def ising(pr, k):
    """Rewrite the QUBO in the qubit's language (+1/-1): one number per qubit (h), one per pair (J).

    Both are divided by the largest absolute value, so the largest becomes 1.
    """
    a, b, P = pr["a"], pr["b"], pr["penalty"]
    linear = -a + P * (1 - 2 * k)  # QUBO energy: linear * x + quadratic * x * x
    quadratic = -b + 2 * P * np.triu(np.ones_like(b), 1)
    h = -linear / 2 - (quadratic + quadratic.T).sum(axis=1) / 4
    J = quadratic / 4
    scale = max(abs(h).max(), abs(J).max())
    return h / scale, J / scale


def energies(h, J, x):
    """Energy of every bit string in the +1/-1 form (bit 0 -> +1, bit 1 -> -1)."""
    z = 1 - 2 * x
    return z @ h + np.einsum("zi,ij,zj->z", z, J, z)


def distributions(angles, E, n):
    """Exact, noiseless probabilities for several sets of dials at once (one set per row).

    A set of dials is [gamma_1..gamma_p, beta_1..beta_p] (marking dials, then mixing dials).
    """
    angles = np.atleast_2d(angles)
    m, p = len(angles), angles.shape[1] // 2
    state = np.full((m, 2**n), 2 ** (-n / 2), dtype=complex)  # every qubit 50/50
    for layer in range(p):
        state *= np.exp(-1j * angles[:, layer, None] * E)  # marking
        c = np.cos(angles[:, p + layer])[:, None, None]  # mixing: rx(2*beta) on every qubit
        s = -1j * np.sin(angles[:, p + layer])[:, None, None]
        for q in range(n):
            v = state.reshape(m, -1, 2, 2**q)
            zero, one = v[:, :, 0].copy(), v[:, :, 1].copy()
            v[:, :, 0] = c * zero + s * one
            v[:, :, 1] = s * zero + c * one
    return np.abs(state) ** 2


def distribution(angles, E, n):
    """Exact probability of each bit string, without noise."""
    return distributions(angles, E, n)[0]


def tune(E, n, p, previous=None, seed=SEED):
    """Find the dials that lower the average energy. Never uses which portfolio is best.

    Fixed range: gamma in [-pi, pi] (no rotation exceeds one turn, since the largest number is 1)
    and beta in [-pi/2, pi/2]. First try a very large number of settings, then refine the best ones.
    """
    mean_energy = lambda t: distribution(t, E, n) @ E
    bounds = [(-np.pi, np.pi)] * p + [(-np.pi / 2, np.pi / 2)] * p
    if p == 1:
        g, b = np.meshgrid(np.linspace(-np.pi, np.pi, 401), np.linspace(-np.pi / 2, np.pi / 2, 81))
        trials, refine = np.column_stack([g.ravel(), b.ravel()]), 60
    else:
        rng = np.random.default_rng(seed)
        trials = rng.uniform([lo for lo, _ in bounds], [hi for _, hi in bounds], (200_000, 2 * p))
        refine = 300
    batch = max(1, 1_000_000 // 2**n)
    means = np.concatenate([distributions(trials[i:i + batch], E, n) @ E
                            for i in range(0, len(trials), batch)])
    starts = list(trials[np.argsort(means)[:refine]])
    if previous is not None:  # also start from the one-round solution
        g, b = previous
        starts += [np.array([g / 2, g, b, b / 2]), np.array([g, g, b, b])]
    results = [minimize(mean_energy, t, method="L-BFGS-B", bounds=bounds) for t in starts]
    return min(results, key=lambda r: r.fun).x


def circuit(angles, h, J):
    """The QAOA circuit: start 50/50, then per round mark (rz, rzz) and mix (rx); finally read."""
    n, p = len(h), len(angles) // 2
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for gamma, beta in zip(angles[:p], angles[p:]):
        for i in range(n):
            qc.rz(2 * gamma * h[i], i)
        for i in range(n):
            for j in range(i + 1, n):
                qc.rzz(2 * gamma * J[i, j], i, j)
        qc.rx(2 * beta, range(n))
    qc.measure_all()
    return qc


_fake_garnet = None


def fake_garnet():
    """IQM's noisy simulator of the 20-qubit Garnet chip (gate and readout noise only)."""
    global _fake_garnet
    if _fake_garnet is None:
        from iqm.qiskit_iqm.fake_backends.fake_garnet import IQMFakeGarnet
        _fake_garnet = IQMFakeGarnet()
    return _fake_garnet


def run_noisy(qc, shots):
    """Run the circuit on the noisy simulator. Returns (counts per bit string, two-qubit gate count)."""
    backend = fake_garnet()
    t = transpile(qc, backend=backend, optimization_level=3, seed_transpiler=SEED)
    counts = backend.run(t, shots=shots, seed_simulator=SEED).result().get_counts()
    return to_array(counts, qc.num_qubits), t.count_ops().get("cz", 0)


def to_array(counts, n):
    """Qiskit counts {'bit string': times} -> array indexed by portfolio z (Qiskit puts qubit 0 last)."""
    out = np.zeros(2**n)
    for bits, c in counts.items():
        out[int(bits.replace(" ", ""), 2)] += c
    return out
