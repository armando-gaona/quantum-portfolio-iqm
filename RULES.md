# Rules of the experiment

Written before computing any result (13 Dec 2026). Educational exercise; not investment advice.

## Design

- **Stocks, in order:** AAPL, AMZN, JPM, JNJ, XOM, KO, WMT, CAT, NEE, VZ.
- **Sizes:** pick 3 of the first 6 · 4 of the first 8 · 5 of all 10.
- **Prices:** daily, adjusted for dividends and splits (Yahoo Finance), 1 Dec 2021 to 30 Nov 2026.
- **Decisions:** 8, every 6 months from December 2022. Each one uses only the previous 12 months.
- **Score:** annual return − 2 × annual variance, equal weights.
- **Money:** $10,000 (hypothetical), full reinvestment, 0.1% per purchase or sale.
- **Main comparison:** the probability that ONE valid proposal is the best portfolio, against random picking.
- **Secondary comparisons:** the best of 20 valid proposals, and the best 10% of portfolios (2, 7 and 25 portfolios).
- **Success (per size):** at least twice random, averaging over the decisions measured, with the 95% margin of error above random.

## Implementation details, fixed during the experiment

- Annual return = mean daily return × 252. Variance = variance of daily returns × 252.
- Decisions use prices up to the previous trading day; purchases happen at the close of the first trading day of December or June.
- At each decision the portfolio is reset to equal weights. Nothing is sold at the end.
- **QUBO penalty:** the largest change a single stock can cause in the score. It guarantees that the QUBO's best answer has exactly the required number of stocks (checked for all 24 problems).
- **QAOA:** standard mixer. One and two rounds (p = 1 and p = 2). The dials are tuned on the laptop, without noise, by minimizing the average energy: the tuning never uses which portfolio is best. The same dials are used in the noisy simulator and on the real machine.
- **Dial range:** γ from −π to π (with the problem's numbers scaled to a maximum of 1, no rotation exceeds one turn) and β from −π/2 to π/2. This range was in the program from the first simulation run; on 13 Dec 2026, after that first run and before any use of the real machine, it was made mandatory and the search was made much more thorough. Outside that range there are settings with lower energy and very different hit rates, without a natural point at which to stop searching. What changed is described in [RESULTS.md](RESULTS.md).
- **Noise model:** `IQMFakeGarnet` (20 qubits) from IQM's client package.
- **S&P 500:** total return (^SP500TR), bought once.
- **"Equal weight":** all stocks of that size in equal weights, same dates and costs.

## Real machine (fixed before running it, 13 Dec 2026)

- IQM Garnet, 4,000 readings per circuit, the same dials as in simulation.
- First June 2026: the 3 sizes with two rounds and with one round. Then the other 7 dates, newest to oldest, with two rounds.
- Two rounds is the main setting.
- Whether to continue is decided by available credits, not by whether the results look good. If credits run out, what exists is published, saying what is missing.
- The 1,000-reading test (6 stocks, June 2026) is reported separately; the tables use the 4,000-reading circuit.
- No job is repeated because its result is disliked. Only a job that fails without a result may be repeated. (None failed.)

## Added after the results

- The "following the quantum computer" backtest (investing in the most frequent valid portfolio of the real machine) was not part of these rules. It was added afterwards as a curiosity and is labeled as such.
