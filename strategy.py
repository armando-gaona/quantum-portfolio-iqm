"""Backtest: what happened to $10,000 invested in each strategy (needs data/prices.csv).

Strategies: the exact optimal portfolio at each decision, the most frequent valid portfolio of the
real quantum computer (two rounds), all stocks in equal weights, and the S&P 500 total return.
Full reinvestment, 0.1% cost on every purchase or sale, buying at the close of the first trading day
of December or June.

    python strategy.py      writes results/strategy.csv, strategy_portfolios.csv and strategy_curves_weekly.csv
"""
import os

import numpy as np
import pandas as pd

from data import INDEX, STOCKS, load_prices
from model import DECISIONS, SIZES, names, problem, statistics
from run_real import parts, read_part
import qaoa

CAPITAL, COST = 10_000.0, 0.001
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def simulate(prices, columns, weights_by_date):
    """weights_by_date: {purchase date: weights}. Returns the daily value."""
    p = prices[columns]
    p = p[p.index >= min(weights_by_date)]
    money = np.zeros(len(columns))
    values, previous = [], None
    for date, row in p.iterrows():
        if previous is not None:
            money = money * (row.to_numpy() / previous)
        if date in weights_by_date:
            total = money.sum() if previous is not None else CAPITAL
            target = weights_by_date[date] * total
            total -= COST * np.abs(target - money).sum()
            money = weights_by_date[date] * total
        values.append(money.sum())
        previous = row.to_numpy()
    return pd.Series(values, index=p.index)


def quantum_picks():
    """Most frequent valid portfolio of the real machine, per size and decision (two rounds)."""
    picks = {}
    for name, _ in parts():
        rec = read_part(name)
        if not rec:
            continue
        for c, counts in zip(rec["circuits"], rec["counts"]):
            if c["rounds"] != 2:
                continue
            n, k, d = c["n"], c["k"], pd.Timestamp(c["decision"] + "-01")
            pr = problem(*statistics(d, n), n, k)
            x = qaoa.to_array(counts, n)
            picks.setdefault(n, {})[d] = max(pr["valid"], key=lambda z: x[z])
    return picks


def main():
    prices = load_prices()
    buy = {d: prices.index[prices.index >= d][0] for d in DECISIONS}
    picks = quantum_picks()
    curves, chosen = {}, []
    for n, k in SIZES:
        best, equal, quantum = {}, {}, {}
        for d in DECISIONS:
            pr = problem(*statistics(d, n, prices), n, k)
            best[buy[d]] = pr["x"][pr["best"]] / k
            equal[buy[d]] = np.full(n, 1 / n)
            row = dict(n=n, decision=d.strftime("%Y-%m"), exact_best=names(pr["best"], n))
            if d in picks.get(n, {}):
                quantum[buy[d]] = pr["x"][picks[n][d]] / k
                row["quantum_pick"] = names(picks[n][d], n)
            chosen.append(row)
        curves[f"Exact optimal {k} of {n}"] = simulate(prices, STOCKS[:n], best)
        if len(quantum) == len(DECISIONS):
            curves[f"Following the quantum computer {k} of {n}"] = simulate(prices, STOCKS[:n], quantum)
        curves[f"Equal weight {n}"] = simulate(prices, STOCKS[:n], equal)
    curves["S&P 500 total return"] = simulate(prices, [INDEX], {buy[DECISIONS[0]]: np.ones(1)})

    c = pd.DataFrame(curves)
    # weekly values; the S&P 500 curve is left out because it is the index itself, rescaled
    c.drop(columns="S&P 500 total return").resample("W-FRI").last().round(2).to_csv(
        os.path.join(RESULTS, "strategy_curves_weekly.csv"))
    pd.DataFrame(chosen).to_csv(os.path.join(RESULTS, "strategy_portfolios.csv"), index=False)
    years = (c.index[-1] - c.index[0]).days / 365.25
    t = pd.DataFrame({"final_usd": c.iloc[-1],
                      "annual_return_%": ((c.iloc[-1] / CAPITAL) ** (1 / years) - 1) * 100,
                      "max_drawdown_%": (c / c.cummax() - 1).min() * 100})
    t.to_csv(os.path.join(RESULTS, "strategy.csv"))
    print("From", c.index[0].date(), "to", c.index[-1].date())
    print(t.round(1).to_string())


if __name__ == "__main__":
    main()
