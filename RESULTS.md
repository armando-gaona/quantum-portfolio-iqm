# Results

Educational exercise; not investment advice. Rules in [RULES.md](RULES.md). Created using IQM Resonance.

All percentages below are **among valid readings** (readings with exactly the required number of stocks). Random picking means choosing one valid portfolio at random: 1 in 20, 70 or 252.

## Real quantum computer: final result (8 decisions, two rounds)

IQM Garnet (20 qubits), 4,000 readings per circuit, 13 Dec 2026. Averages over the 8 decisions.

| | 6 stocks | 8 stocks | 10 stocks |
|---|---:|---:|---:|
| Hit rate, random picking | 5.0% | 1.4% | 0.4% |
| **Hit rate, real machine** | **24.3%** | **3.1%** | **1.0%** |
| **Times better than random (average)** | **4.9×** | **2.2×** | **2.5×** |
| 95% margin of error (readings only) | 4.7 to 5.0 | 1.9 to 2.4 | 2.0 to 3.1 |
| Typical date (median) | 3.0× | 0.9× | 1.4× |
| Dates with at least twice random (of 8) | 4 | 3 | 3 |
| Best of 20 valid proposals: dates found, real (of 8) | 6.9 | 3.1 | 1.4 |
| Best of 20 valid proposals: dates found, random (of 8) | 5.1 | 2.0 | 0.6 |
| One proposal in the best 10% (random: 10%) | 36% | 16% | 15% |
| Most frequent valid reading = exact best (of 8) | 4 | 1 | 1 |
| Readings that are valid | 49% | 28% | 25% |
| Two-qubit operations per circuit (average) | 89 | 177 | 293 |

- By the rule fixed in advance (average at least twice random, margin of error above random), **all three sizes pass**.
- With 8 and 10 stocks the average rests on a few dates: on the typical date the advantage is nil (8) or small (10).
- "Best of 20 dates found" is the expected number of dates (of 8) on which the best portfolio appears among 20 valid proposals.
- The margin of error only reflects the number of readings, not the variation between dates.

Per decision and size: [results/real_detail.csv](results/real_detail.csv). Every reading of every circuit: `results/real_*.json`. Every number of every problem: [tables/](tables/README.md).

## Real quantum computer: one round vs two rounds (June 2026 only)

| Times better than random | One round | Two rounds |
|---|---:|---:|
| 6 stocks | **12.0×** | 6.5× |
| 8 stocks | 0.5× | 2.2× |
| 10 stocks | 0.7× | 1.3× |

One round uses fewer two-qubit operations (40 vs 90 with 6 stocks), so it collects less noise. Two rounds is the main setting, fixed in advance.

## First test (1,000 readings)

6 stocks, June 2026, two rounds, job `01a272a5-cb3a-7316-a49f-52b049e42feb`: 33% of readings valid; the best portfolio (Apple, J&J, ExxonMobil) was 31% of valid readings, 6.2× random. Reported separately from the tables.

## Reference: noisy simulator

Before using the real machine, the same circuits were run on a laptop simulator of the Garnet chip with its noise model (`IQMFakeGarnet`). It predicted 5.0×, 7.4× and 9.8× random for two rounds. It was right for 6 stocks and too optimistic for 8 and 10: the model does not include all the noise of the real device (for example, while qubits wait, or crosstalk between them). Full simulation results: [results/simulation_summary.csv](results/simulation_summary.csv).

The dial search was widened once, after the first simulation run and before any use of the real machine (see [RULES.md](RULES.md)); with a too-narrow search, two rounds looked much worse than one.

## Do the pair pieces matter?

Picking the stocks with the best individual pieces (ignoring pairs) gives the exact best portfolio in 8 of 8 decisions with 6 stocks, 7 of 8 with 8, and 6 of 8 with 10. In this small universe, the pairs (covariances) changed the answer in 3 of 24 problems.

## The investor's reality check: $10,000 from Dec 2022 to Nov 2026

Rebalanced every 6 months to the chosen portfolio, equal weights, 0.1% cost per trade.

| | Final (USD) | Per year | Worst drop |
|---|---:|---:|---:|
| Exact optimal, 3 of 6 | 17,757 | 15.4% | −25.3% |
| Following the quantum computer, 3 of 6 * | 20,155 | 19.2% | −20.4% |
| Equal weight, all 6 | 21,568 | 21.2% | −15.3% |
| Exact optimal, 4 of 8 | 20,256 | 19.3% | −23.7% |
| Following the quantum computer, 4 of 8 * | 23,703 | 24.1% | −23.7% |
| Equal weight, all 8 | 23,474 | 23.8% | −16.9% |
| Exact optimal, 5 of 10 | 17,910 | 15.7% | −21.0% |
| Following the quantum computer, 5 of 10 * | 20,330 | 19.4% | −14.2% |
| Equal weight, all 10 | 21,240 | 20.7% | −14.3% |
| S&P 500 total return | 19,009 | 17.4% | −18.7% |

\* Added after the results, as a curiosity: at each decision, buy the most frequent valid portfolio of the real machine (two rounds). It beat the exact optimal portfolios **by luck, not skill**: where the quantum picks differed from the formula, the formula's picks happened to do worse. Portfolios chosen: [results/strategy_portfolios.csv](results/strategy_portfolios.csv); weekly values: [results/strategy_curves_weekly.csv](results/strategy_curves_weekly.csv).

- The best portfolio of the past was not the best of the future: in all three sizes it lost to simply buying all stocks in equal weights, with deeper drops. That grades the formula and 12-month estimates, not the computer.

## Checks (`verify.py`)

- Scores recomputed from prices by a second, independent route: identical.
- The circuit's numbers (h, J) rank all readings exactly as the Markowitz score plus penalty: identical.
- Qiskit's exact simulation agrees with the project's own calculation for 48 circuits.
- With two rounds, two independent dial searches reach the same average energy for all 24 problems.

## Limitations

- **Small problems.** A laptop finds the exact answer instantly; there is no quantum advantage here, and the dials were tuned by simulating the circuit on a laptop, which is only possible because the problems are small.
- **Dial range.** In 10 of 24 problems with two rounds (3 with one round) the marking dial ends at the edge of its range. A different range would give different numbers.
- **Penalty.** Its size affects results. It was not changed after seeing results.
- **Few readings were valid.** The dials were tuned for the average cost, not for respecting the "pick exactly k" rule; many readings broke it.
- **Only 8 decisions**, one stock universe, chosen today knowing these are still large companies (survivorship).
- **One price source** (Yahoo Finance). Adjusted prices can change slightly when downloaded again.
