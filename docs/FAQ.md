# Questions and answers

These are real questions asked while the experiment was being designed and run, by someone who knows finance well and was new to quantum computing. They follow the order of the process. For the full illustrated explanation see [HOW_IT_WORKS.md](HOW_IT_WORKS.md).

## The question

**If a laptop always finds the best portfolio, what is the point?**
Measuring how close today's real quantum hardware gets to a known right answer. The laptop is the referee: with 6, 8 or 10 stocks it checks all 20, 70 or 252 portfolios instantly. The quantum computer is graded against it and against random picking.

**When the presentation says "the laptop beat the quantum computer", does that mean a quantum simulator running on the laptop?**
No. Two different things ran on the laptop. The **exact method** is an ordinary program that computes the Markowitz score of every portfolio and takes the largest; it is right every time. A **simulator** imitates a quantum computer (with or without noise) and makes the same kind of mistakes the quantum computer makes; it was only used to prepare and check the experiment.

**Could a quantum computer one day find the optimal portfolio among thousands of stocks when classical computers cannot?**
That is an open question, not an established fact. The number of possible portfolios grows explosively (50 out of 5,000 stocks gives a number with 121 digits), but classical solvers find very good portfolios without checking them all. A quantum approach would need many more, and far more reliable, qubits than today's. This experiment shows where the hardware stands now.

## From the spreadsheet to numbers

**Why are there "pairs" of stocks if the portfolio only has 3 stocks?**
Because of the finance, not because of the qubits. Portfolio risk depends on whether stocks fall together, which is the covariance, and covariance is defined for pairs. With equal weights the Markowitz score splits exactly into one piece per stock and one per pair. A 3-stock portfolio has 3 pairs (for example Apple–J&J, Apple–ExxonMobil, J&J–ExxonMobil); the laptop computes the pieces of all possible pairs (15 with 6 stocks) because it does not know in advance which stocks will be chosen.

**Did the pairs actually matter?**
Less than one might expect. Picking the stocks with the best individual pieces gives the same answer in 21 of the 24 problems (8 of 8 with 6 stocks, 7 of 8 with 8, 6 of 8 with 10). The pairs made the difference in 3 cases. In larger, more correlated universes they matter more.

**Do qubits come in pairs?**
No. Each qubit is on its own; one qubit per stock. A "link" is an operation that acts on two qubits at once.

**What is the 0.330 in the link formula?**
Twice the penalty P = 0.165 that enforces "pick exactly 3". Expanding P × (stocks bought − 3)² produces a cost of 2P for every pair of stocks bought together; that is why it appears in every link.

**What is the ½ in "stock piece + ½ of its pair pieces"?**
A pair piece only counts when both stocks are bought. When the score is rewritten one stock at a time, half of each pair's effect is attributed to the stock (on average its partner is bought half the time) and the rest stays in the link. The sum is unchanged: for every possible reading, the qubit numbers give exactly the same ranking as the Markowitz score.

**Why divide by 0.084?**
It is the largest of the 21 numbers that go into the circuit (the Apple–Amazon link). Dividing everything by the same number does not change which portfolio is best, just like converting a price list to another currency. It puts every date and size on the same scale, so the dials can always be searched over the same range.

## From numbers to angles

**Why π? Did the laptop "decide" it?**
The search range for the marking dial was fixed in advance from −π to π, one full turn in each direction: with the largest number scaled to 1, no rotation exceeds a full turn, and beyond that the rotations start repeating. A tuning program then searched that range for the setting that makes good portfolios most likely, by simulating the circuit exactly. For this date the best value landed at the edge of the range, π. It has no financial meaning; a wider range might have produced a different value.

**What is the 91° mixing angle? Could it be 80°, 22° or 400°?**
It is the second dial, tuned together with the first. Any value is possible, but most are worse: 0° means no mixing (pure chance), 180° also wastes the marks, and 400° is the same as 40° because rotations wrap around. The best mixing angle depends on how strongly the qubits were marked, so both dials are searched as a pair. With the dials found (marking π, mixing 91°), the best portfolio got 88% of the valid probability in the ideal circuit; with a poor pair of dials it can drop to about chance.

**Is computing these dials part of the method?**
Yes. Every one of the 24 problems has its own dials, two per round, computed on the laptop before anything is sent to the quantum computer (`results/dials.json`). For larger problems this tuning step becomes hard in itself, which is one of the practical challenges of the method.

## Inside the quantum computer

**What exactly rotates?**
Not a physical object. Each qubit is a tiny superconducting circuit; its state is drawn as an arrow on a sphere. A microwave pulse of a few tens of nanoseconds changes that state, which is drawn as the arrow turning.

**How do "marking" and "mixing" work?**
All arrows start on the equator (50/50). Marking turns each one around the vertical axis by its angle: its height, the probability, does not change, but the direction does, leaving an invisible mark. Then mixing tilts every arrow by 91° around a horizontal axis, which turns the marks into heights, that is, into probabilities. Because the qubits are linked, portfolios behave like waves: good ones reinforce each other and bad ones cancel.

**What does a link do? Is it another qubit that turns?**
It is not a qubit. It is an operation on two qubits at once that marks each combination depending on whether the two **agree** (both buy, or both skip) or **disagree**. That is how "these two stocks move together" reaches the chip.

**Are the stock rotations applied one by one and then the links one by one?**
Yes: each stock qubit turns by its angle, then each of the 15 links is applied in turn (their order does not matter), then every qubit gets the mixing turn.

**Is the 91° applied again in each of the 4,000 repetitions?**
Each repetition runs the whole recipe from scratch: start 50/50, mark, mix 91°, read, then reset. Nothing accumulates between repetitions.

**If the recipe is identical every time, why are the results different?**
The state just before reading is identical every time, but it is a set of probabilities, not a portfolio. Reading is random by nature, like rolling the same loaded die again and again. On top of that, the hardware's small errors (noise) blur those probabilities.

**Where do "55 single-qubit pulses and 40 two-qubit operations" come from?**
From the Qiskit transpiler, which translates the recipe into the only operations the chip can do: rotate one qubit, and a two-qubit operation between neighboring qubits. Each of the 15 links needs two two-qubit operations (30); the rest connect qubits that are not physically next to each other. The 40 is confirmed by the job record. The number depends on which qubits are used: with two rounds it was 90, and with 10 stocks and two rounds, 296.

**What does "two rounds" mean? Three turns?**
No. One round is mark then mix. Two rounds are mark, mix, mark, mix, with a different pair of dials in the second round, followed by a single reading at the end.

## Reading and grading

**Why are some readings discarded?**
Only readings with exactly the required number of stocks are valid portfolios. For June 2026 (one round), 1,530 of 4,000 readings had exactly 3 stocks. The most frequent reading had 4 stocks: the links, which carry the "pick 3" rule, turned almost a full circle and were weak.

**Is the experiment badly designed, then?**
The results are valid: every method was graded the same way against the same random baseline. But it reveals a design weakness: the dials were tuned for the average cost, not for respecting the rule. A next experiment could tune them while also rewarding valid readings.

**The bit strings on the IQM web page look reversed compared with Qiskit.**
They are. Qiskit prints qubit 0 (Apple) last; the web page and this project's documents print it first.

## Money

**How much money would following the quantum computer have made?**
Taking, at each decision, the most frequent valid portfolio of the real machine (two rounds): $20,155 (6 stocks), $23,703 (8) and $20,330 (10) from $10,000, more than the exact optimal portfolios ($17,757, $20,256, $17,910). That is luck, not skill: the quantum picks deviated from the formula, and the formula's picks underperformed. This comparison was added after the rules were fixed and is reported as a curiosity.

**So the quantum computer is a better investor?**
No. It was asked to find the Markowitz portfolio and sometimes missed. Equal weight beat both. The best portfolio of the past was not the best of the future; that grades the formula and the data, not the computer.

## Access and publication

**How much did it cost?**
22.5 of the 30 free monthly credits of IQM Resonance's starter plan: 0.5 for a first test, 4.5 for the June 2026 job and 17.5 for the other seven dates. See [CREDITS.md](../CREDITS.md).

**Is the token in this repository?**
No. The programs read it from the `IQM_TOKEN` environment variable or ask for it at run time. It is never printed or saved.
