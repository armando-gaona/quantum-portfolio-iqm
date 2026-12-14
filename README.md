# How close does a real quantum computer get to the best Markowitz portfolio?

![20-qubit lattice over a stock price line](docs/figures/hero.png)

An educational experiment by Armando Gaona de Stefani (December 2026). A classic finance problem, choosing the stocks with the best return–risk trade-off, was sent to a **real 20-qubit quantum computer** (IQM Garnet, through IQM Resonance's free plan) and graded against the exact answer and against random picking.

**The question is not who wins.** For problems this small a laptop finds the exact answer instantly. The question is how close today's quantum hardware gets, and what it takes to translate a spreadsheet problem into something a quantum chip can run.

Created using IQM Resonance. Educational exercise; **not investment advice**.

## In one minute

- **Problem:** from 10 US large caps, pick 3 of 6, 4 of 8 or 5 of 10 stocks (equal weights) to maximize the Markowitz score: annual return − 2 × annual variance. Eight decisions, every six months from December 2022 to June 2026, each using the previous 12 months of prices. 24 problems in total.
- **Method:** the score is rewritten as one number per stock and one per pair, turned into rotation angles, and run as a QAOA circuit (two rounds) on IQM Garnet, 4,000 readings per circuit.
- **Grading:** among valid readings (exactly the required number of stocks), how often is the reading the exact best portfolio, compared with picking at random?

| | 6 stocks | 8 stocks | 10 stocks |
|---|---:|---:|---:|
| Possible portfolios | 20 | 70 | 252 |
| Hit rate, random picking | 5.0% | 1.4% | 0.4% |
| **Hit rate, real quantum computer** | **24.3%** | **3.1%** | **1.0%** |
| **Times better than random** | **4.9×** | **2.2×** | **2.5×** |
| Dates with at least twice random (of 8) | 4 | 3 | 3 |

All three sizes passed the success rule fixed in advance (at least twice random on average). The advantage is clear with 6 stocks and fragile with 8 and 10, where a few dates carry the average: every extra stock adds many two-qubit operations, and each one adds noise.

Best single run: June 2026, 6 stocks, one round. The exact best portfolio (Apple, J&J, ExxonMobil) was **60% of valid readings**, against 5% for random picking.

![Share of valid readings per portfolio](docs/figures/probabilities.png)

Full results: [RESULTS.md](RESULTS.md).

## Start here

| If you want to… | Read |
|---|---|
| Understand how a finance problem becomes a quantum circuit, with drawings | [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) |
| Follow every number of one problem, by hand | [docs/WORKED_EXAMPLE.md](docs/WORKED_EXAMPLE.md) |
| Read the questions a newcomer asked, and the answers | [docs/FAQ.md](docs/FAQ.md) |
| See every number of all 24 problems (statistics, pieces, qubit numbers, angles, all portfolios ranked, real readings) | [tables/](tables/README.md) |
| Check the rules fixed before running | [RULES.md](RULES.md) |
| See the results, limitations and the money backtest | [RESULTS.md](RESULTS.md) |
| See what the free plan cost | [CREDITS.md](CREDITS.md) |

## The path, in seven steps

```mermaid
flowchart LR
    A[1 Prices] --> B[2 Markowitz score<br/>in pieces] --> C[3 Qubit numbers] --> D[4 Angles + dials]
    D -->|22 angles| E[5 Quantum chip:<br/>mark, mix, read]
    E -->|4,000 bit strings| F[6 Keep valid readings] --> G[7 Count and compare]
```

The quantum computer never sees a price or a company name: it receives angles and returns 0s and 1s. Everything else happens on a laptop.

## Repository

| File | What it does |
|---|---|
| `data.py` | Stocks, dates and the price download (Yahoo Finance via `yfinance`) |
| `model.py` | Annual statistics, Markowitz score pieces, the "pick exactly k" penalty, every portfolio ranked |
| `qaoa.py` | Qubit numbers (h, J), the QAOA circuit, dial tuning, exact and noisy simulation |
| `experiment.py` | Tunes the dials for the 24 problems and runs the simulations |
| `run_real.py` | Sends the circuits to IQM Resonance (only with `--submit` and typing `SUBMIT`) and summarizes the readings |
| `run_real_test.py` | The first 1,000-reading test |
| `strategy.py` | The $10,000 backtest (needs prices) |
| `verify.py` | Independent checks (needs prices) |
| `make_tables.py`, `make_figures.py` | Generate `tables/` and `docs/figures/probabilities.png` |
| `data/statistics.json` | Annual mean returns and covariances for each decision (computed from prices) |
| `results/` | Dials, simulation results, every reading from the real machine, summaries, backtest |
| `docs/` | Explanations, figures and screenshots of the IQM Resonance jobs |

### Data

Stock prices are **not redistributed**. `data/statistics.json` contains the annual statistics computed from them, which is everything the optimization needs. To work from prices instead, download them yourself:

```
python data.py
```

Yahoo Finance can adjust past prices slightly over time, so a fresh download may differ in the last decimals.

### Reproduce

Python 3.12.

```
pip install -r requirements.txt
python make_tables.py            # every number of the 24 problems, from data/statistics.json
python run_real.py --summary     # summary of the real machine's readings (no connection needed)
python experiment.py             # dial tuning and simulations (slow)
python data.py                   # optional: download prices
python strategy.py               # needs prices
python verify.py                 # needs prices, about 45 minutes
```

`run_real.py` without arguments is a dry run: it shows the plan and the estimated cost, and does not connect. Sending new jobs needs your own IQM Resonance account: set the token in the `IQM_TOKEN` environment variable (or type it when asked) and run `python run_real.py --submit latest`. It waits for you to type `SUBMIT` before spending credits, and never resends a part that already has results. Tokens are never printed, saved or committed.

## Limitations

Small problems; no quantum advantage is claimed or shown. The dials were tuned by simulating the circuit on a laptop, possible only because the problems are small. Results depend on the dial range and the penalty size, fixed before using the real machine. Only 8 decisions on one hand-picked universe of 10 stocks. See [RESULTS.md](RESULTS.md#limitations).

## Credits

- Quantum hardware: IQM Garnet via [IQM Resonance](https://resonance.iqm.tech), free starter plan. Created using IQM Resonance.
- Software: Qiskit, Qiskit Aer, IQM Client, NumPy, pandas, SciPy, Matplotlib, yfinance.
- Built with AI assistance (Claude).
- License: MIT, see [LICENSE](LICENSE).
