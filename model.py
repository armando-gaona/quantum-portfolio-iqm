"""From prices to scores: decision dates, Markowitz score, QUBO and the exact solution.

Bit-string convention: portfolio z is an integer; bit i of z is stock i (STOCKS[i]).
"""
import json
import os
from itertools import combinations

import numpy as np
import pandas as pd

from data import STOCKS, has_prices, load_prices

RISK_AVERSION = 2.0  # lambda in: return - lambda * variance
SIZES = [(6, 3), (8, 4), (10, 5)]  # (stocks in the universe, stocks to pick)
DECISIONS = list(pd.date_range("2022-12-01", "2026-06-01", freq=pd.DateOffset(months=6)))
STATS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "statistics.json")


def statistics_from_prices(prices, decision, n):
    """Annual mean return and annual covariance, from the 12 months before the decision."""
    r = prices[STOCKS[:n]].pct_change().dropna()
    r = r[(r.index >= decision - pd.DateOffset(months=12)) & (r.index < decision)]
    return r.mean().to_numpy() * 252, r.cov().to_numpy() * 252


_cache = {}


def statistics(decision, n, prices=None):
    """Same as statistics_from_prices; without prices it reads data/statistics.json."""
    if prices is not None or has_prices():
        return statistics_from_prices(prices if prices is not None else _prices(), decision, n)
    if "stats" not in _cache:
        with open(STATS_FILE) as f:
            _cache["stats"] = json.load(f)
    s = _cache["stats"][f"{decision:%Y-%m}"]
    return np.array(s["mean_return"][:n]), np.array(s["covariance"])[:n, :n]


def _prices():
    if "prices" not in _cache:
        _cache["prices"] = load_prices()
    return _cache["prices"]


def pieces(mu, cov, k):
    """Score pieces with equal weights 1/k: one per stock (a) and one per pair (b, upper triangle).

    Portfolio score = sum of its stock pieces + sum of its pair pieces
                    = mean return - lambda * variance of the equally weighted portfolio.
    """
    a = mu / k - RISK_AVERSION * np.diag(cov) / k**2
    b = np.triu(-2 * RISK_AVERSION * cov / k**2, 1)
    return a, b


def all_bitstrings(n):
    """All 2^n strings of 0s and 1s. Column i is qubit (stock) i."""
    return (np.arange(2**n)[:, None] >> np.arange(n)) & 1


def problem(mu, cov, n, k):
    """Score, validity and QUBO energy (lower is better) of all 2^n bit strings."""
    a, b = pieces(mu, cov, k)
    x = all_bitstrings(n)
    score = x @ a + np.einsum("zi,ij,zj->z", x, b, x)
    count = x.sum(axis=1)
    penalty = max(abs(a) + abs(b + b.T).sum(axis=1))  # the most one stock can change the score
    energy = -score + penalty * (count - k) ** 2

    valid = np.flatnonzero(count == k)
    ranked = valid[np.argsort(-score[valid])]
    assert len(ranked) == len(list(combinations(range(n), k)))
    assert np.argmin(energy) == ranked[0], "the QUBO penalty is not large enough"
    return dict(a=a, b=b, penalty=penalty, x=x, score=score, energy=energy,
                valid=valid, ranked=ranked, best=ranked[0], top=ranked[: round(0.1 * len(ranked))])


def names(z, n):
    return " ".join(STOCKS[i] for i in range(n) if (z >> i) & 1)
