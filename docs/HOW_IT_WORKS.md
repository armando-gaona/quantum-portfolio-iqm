# How it works: from a spreadsheet to a quantum chip and back

This guide follows one investment decision through the whole experiment, step by step, for readers who know finance but have never touched a quantum computer. No physics background is assumed. Every number comes from the real experiment: **the June 2026 decision, picking 3 of 6 stocks**, with one round of the circuit. Each step is worked out in full in [WORKED_EXAMPLE.md](WORKED_EXAMPLE.md), and the same calculation for all 24 problems is in [tables/](../tables/README.md).

If you prefer questions and answers, see [FAQ.md](FAQ.md).

---

## 0. The big picture

```mermaid
flowchart LR
    subgraph L1[Laptop]
        A[1 Prices] --> B[2 Markowitz score<br/>in pieces]
        B --> C[3 Qubit numbers<br/>h and J]
        C --> D[4 Angles<br/>+ 2 tuned dials]
    end
    subgraph Q[Quantum computer]
        E[5 Run the circuit] --> F[6 4,000 readings<br/>of 0s and 1s]
    end
    subgraph L2[Laptop]
        G[7 Keep valid ones,<br/>count, compare]
    end
    D -->|22 angles| E
    F -->|bit strings| G
```

Two things are worth noticing before going into detail:

- **The quantum computer never sees a price or a company name.** It receives a list of rotation angles and returns strings of 0s and 1s. All the finance happens on the laptop, before and after.
- **Most of the work is translation.** The interesting engineering is how numbers that normally live in a spreadsheet become angles a chip can use, and how the chip's random readings become an answer again.

---

## 1. The finance problem, as in a spreadsheet

Ten US large caps, always in this order: Apple, Amazon, JPMorgan, Johnson & Johnson, ExxonMobil, Coca-Cola, Walmart, Caterpillar, NextEra Energy, Verizon. Three versions of the problem: pick 3 of the first 6, 4 of the first 8, or 5 of all 10. Chosen stocks get **equal weights**.

The objective is the classic Markowitz mean–variance trade-off:

> **score = expected annual return − λ × annual variance**, with risk aversion **λ = 2**

Both are estimated from the 12 months of daily adjusted prices before each decision:

- annual return = average daily return × 252
- annual variance and covariance = daily values × 252

For June 2026, Apple had an annual return of **47.3%** and a variance of **0.0487** (volatility 22.1%).

With only 6 stocks there are 20 possible portfolios, so the laptop simply computes the score of all of them and picks the largest. That exact answer is the **referee** of the experiment.

## 2. Why this gets hard

| Universe | Pick | Possible portfolios |
|---|---|---|
| 6 stocks | 3 | 20 |
| 8 stocks | 4 | 70 |
| 10 stocks | 5 | 252 |
| 5,000 stocks | 50 | a number with 121 digits |

The data grows slowly; the number of possible portfolios explodes. Real mandates add sector caps, liquidity limits and costs. Classical solvers handle such problems well with clever shortcuts, and finding out whether quantum computers can ever help is an open research question. This experiment is deliberately small so that the exact answer is known and the quantum computer can be graded against it.

## 3. What a qubit is

![A qubit drawn as an arrow on a sphere](figures/bloch_single.png)

- One qubit per stock. When it is **read**, it gives **1 (buy)** or **0 (skip)**.
- Before it is read, its state is drawn as an **arrow on a sphere**: pointing to the top means it will read 0, to the bottom means 1, and anywhere in between means a certain chance of each. The height of the arrow is the probability.
- The chip changes that state with **microwave pulses** a few tens of nanoseconds long. Nothing moves mechanically: the qubit is a tiny superconducting circuit, and the arrow is a picture of its state.
- **Reading is random**, like rolling a loaded die. The same preparation can give different answers. That is why the experiment repeats each circuit 4,000 times and counts.

Reading six qubits gives one portfolio. In this guide bits are written in stock order: **1 0 0 1 1 0** = Apple, J&J and ExxonMobil.

## 4. Step 2: the Markowitz score, split into pieces

With equal weights of ⅓, the portfolio's return and variance are:

- return = (r₁ + r₂ + r₃) ÷ 3
- variance = (σ₁² + σ₂² + σ₃²) ÷ 9 + 2 × (cov₁₂ + cov₁₃ + cov₂₃) ÷ 9   (each weight squared is ⅓ × ⅓ = 1/9)

So the Markowitz score splits **exactly** into one piece per stock and one per pair:

| Piece | Formula (pick k, here k = 3) | Example |
|---|---|---|
| Stock | return ÷ k − λ × variance ÷ k² | Apple: 0.473 ÷ 3 − 2 × 0.0487 ÷ 9 = **0.147** |
| Pair | − λ × 2 × covariance ÷ k² | Apple–ExxonMobil, cov −0.0048: **+0.002** |
| | | Apple–Amazon, cov +0.018: **−0.008** |

Pairs that moved together (positive covariance) lose points; pairs that moved in opposite directions gain points. That is diversification, written as a number.

**Check** with the best portfolio, Apple + J&J + ExxonMobil:

| | |
|---|---|
| Stock pieces: 0.147 + 0.132 + 0.125 | 0.404 |
| Pair pieces: −0.0015 + 0.0021 − 0.0004 | +0.0002 |
| **Score** | **0.404** |
| Same thing the spreadsheet way: 43.4% − 2 × 0.0150 | 0.404 ✓ |

**Do the pairs matter?** For this date, picking the three stocks with the best individual pieces gives the same answer. Over the 24 problems, the pairs changed the answer in 3 cases (0 of 8 with 6 stocks, 1 of 8 with 8 stocks, 2 of 8 with 10 stocks). In larger problems they matter more.

## 5. Step 3a: the rule "pick exactly 3" becomes a penalty

A quantum optimizer of this kind cannot be told "pick exactly 3" directly. Instead, the rule is added to the score as a **penalty**:

> cost = − score + **P** × (stocks bought − 3)²

Here **P = 0.165**: the most any single stock can change the score (its stock piece plus all its pair pieces, in absolute value). Buying one stock too many or too few then always costs more than it could gain, so the lowest cost is always the best valid portfolio. The program checks this for all 24 problems.

This combined cost is called a **QUBO** (quadratic unconstrained binary optimization): only 0/1 variables, single terms and pair terms.

## 6. Step 3b: rewrite it in the qubit's language

Qubit operations work naturally with **+1 and −1** instead of 1 and 0. The translation is plain algebra:

> bit x = (1 − z) ÷ 2, so **z = +1 means skip** and **z = −1 means buy**

Substituting into the cost turns it into one number per stock (**h**) and one per pair (**J**):

| Number | Formula | Example |
|---|---|---|
| **h** (stock) | (stock piece + ½ × sum of its 5 pair pieces) ÷ 2 | Apple: (0.147 + ½ × (−0.014)) ÷ 2 = **0.070** |
| **J** (pair link) | (2 × P − pair piece) ÷ 4 | Apple–Amazon: (0.330 − (−0.008)) ÷ 4 = **0.084** |

Where the ½ comes from: each pair piece only counts when *both* stocks are bought. When rewritten for one stock alone, half of the pair's effect stays with that stock (on average its partner is bought half of the time) and the rest moves into the link J. Nothing is lost: for every one of the 64 possible readings, h and J give back exactly the same ranking as the Markowitz score plus penalty (checked in `verify.py`).

How to read them:

- A **positive h** pushes the qubit toward *buy*. Apple has the largest h of the six: the most attractive stock on its own.
- A **positive J** discourages the two qubits from agreeing (both in or both out). Here every J is close to 0.083, because the links mostly carry the "pick exactly 3" rule, which wants a balanced split. Pairs that moved together get a slightly larger J (Apple–Amazon, 0.084) and pairs that moved apart a slightly smaller one (Amazon–ExxonMobil, 0.081).

The six stocks and their links, drawn from these numbers (circle size = h; line color = pair piece):

![Stocks as nodes, pair pieces as links](figures/network.png)

All 21 numbers for June 2026: Apple 0.070 · Amazon 0.043 · JPMorgan 0.021 · J&J 0.065 · ExxonMobil 0.064 · Coca-Cola 0.019 · 15 links from 0.081 to 0.084.

## 7. Step 4a: one common scale

All 21 numbers are divided by the largest one in absolute value, here **0.084** (the Apple–Amazon link), so the largest becomes exactly 1:

> Apple: 0.070 ÷ 0.084 = **0.83**

Dividing everything by the same number is like converting a price list from pesos to dollars: it does not change which portfolio is best. It puts every date and every size on the same scale, so the dials of the next step can always be searched over the same range.

## 8. Step 4b: from numbers to angles, with two tuned dials

The circuit has two adjustable settings per round, called **dials** in this project (the literature calls them γ and β):

- the **marking dial γ** sets how strongly the numbers are imprinted;
- the **mixing dial β** sets how strongly the qubits are mixed afterwards (section 9).

Each scaled number becomes a rotation angle:

> **angle = 2 × γ × scaled number**   and the mixing angle is **2 × β** on every qubit

For June 2026 with one round, γ = π (180°) and β = 0.794 (so the mix is 91°):

![The six stock angles](figures/dials.png)

| Stock | Number h | ÷ 0.084 | Angle |
|---|---:|---:|---:|
| Apple | 0.070 | 0.83 | 2 × 180° × 0.83 = **298°** |
| Amazon | 0.043 | 0.51 | 184° |
| JPMorgan | 0.021 | 0.24 | 88° |
| J&J | 0.065 | 0.78 | 279° |
| ExxonMobil | 0.064 | 0.76 | 274° |
| Coca-Cola | 0.019 | 0.22 | 79° |
| 15 links | 0.081–0.084 | 0.96–1.00 | 346°–360° |

**That is everything the quantum computer receives: 21 angles plus one mixing angle.**

**How the dials are chosen.** They are found on the laptop, before anything is sent, by simulating the circuit exactly (possible for small problems) and searching for the pair of dials that gives the lowest average cost, that is, makes good portfolios most likely. The search never looks at which portfolio is the best one. It covers one full turn: γ from −π to π (with the largest number scaled to 1, no rotation exceeds a full turn in either direction; beyond that, rotations start to repeat) and β from −π/2 to π/2. With one round it tries a grid of 401 × 81 settings and refines the 60 best; with two rounds, 200,000 random settings and refines the 300 best. Each of the 24 problems gets its own dials (see `results/dials.json`).

Here γ landed exactly at the edge of the range, π. There is nothing special about π: a wider range might have chosen another value. Notice also that the links then turn almost a full circle (346°–360°), which makes them weak. Since the links carry the "pick 3" rule, this is one reason many readings broke it (section 12).

## 9. Step 5: inside the chip, mark then mix

![Start, mark, mix on one qubit](figures/bloch_steps.png)

**1. Start.** Every arrow is placed on the equator (a so-called Hadamard gate). Read now, each qubit is a 50/50 coin and all 64 combinations are equally likely.

**2. Mark.** Each stock's arrow turns around the **vertical** axis by its angle (Apple 298°). Turning around the vertical axis keeps the arrow at the same height, **so the odds do not change yet**. What changes is the direction in which it points, which acts as an invisible mark. Then each of the 15 links acts on two qubits at once and marks each combination differently depending on whether the two qubits **agree** (both buy or both skip) or **disagree**:

| Apple | Amazon | Mark from the Apple–Amazon link |
|---|---|---|
| buy | buy | one direction |
| skip | skip | one direction |
| buy | skip | the opposite direction |
| skip | buy | the opposite direction |

Taken together, every one of the 64 possible portfolios ends up with a mark proportional to its cost: good portfolios get one kind of mark, bad ones another. A link is not an extra qubit; on the chip it is an operation that couples two neighboring qubits.

**3. Mix.** Every arrow turns by 91° around a **horizontal** axis (the violet line in the drawing). This turns the hidden marks into **height**, that is, into probability: Apple's qubit, on its own, would now read *buy* 94% of the time. Because the six qubits are linked, the portfolios combine like waves: where the marks line up they **reinforce** each other, and where they clash they **cancel**. Done right, good portfolios come out more often. Without the mixing step, reading would give pure chance; with the wrong mixing angle, the marks barely show. That is why the mixing dial is tuned together with the marking dial.

The sphere picture shows a single qubit; with links, the six qubits can no longer be described one arrow at a time, which is exactly what lets the circuit treat portfolios as a whole.

**4. Read.** All six qubits are read, giving one bit string, one portfolio.

## 10. The circuit, and its translation to the chip

![The QAOA circuit for June 2026](figures/circuit.png)

This recipe has a name: **QAOA**, the Quantum Approximate Optimization Algorithm. One round is "mark, then mix". The main results use **two rounds** (mark, mix, mark, mix, with a different pair of dials in each round), followed by a single reading at the end.

![The 20 qubits of IQM Garnet and their connections](figures/lattice.png)

IQM Garnet has 20 qubits laid out in a grid; each one is connected only to its nearest neighbors (drawing above, simplified). The chip only knows two kinds of operation: rotating one qubit, and a two-qubit operation (CZ) between **neighboring** qubits. A program from Qiskit, the transpiler, translates the recipe into those operations and looks for a short version:

- each link needs two two-qubit operations: 15 × 2 = 30;
- our six qubits need links between every pair, but not every pair sits side by side on the chip, so extra operations pass information between qubits that are not neighbors;
- for June 2026 with one round, the result had **40 two-qubit operations** (confirmed in the job record) and about 55 single-qubit pulses.

The count is not fixed: it depends on which qubits of the chip are used. With two rounds it was 90; with 10 stocks and two rounds, 296. Every operation adds a little error, which is the main reason larger problems are harder today.

## 11. Repeating 4,000 times

Each repetition runs the whole recipe from scratch: start, mark, mix, read, then the qubits are reset. Nothing carries over from one repetition to the next. The state just before reading is exactly the same every time, but it is a set of **probabilities**, not a portfolio. Reading picks one portfolio at random according to those probabilities, like rolling the same loaded die 4,000 times. Counting the results reveals which portfolios the circuit favors.

On top of that natural randomness there is **noise**: small errors in the chip's operations and readings that blur the probabilities.

## 12. Steps 6 and 7: reading the output

The real machine's 4,000 readings for June 2026, one round (bits in stock order, as shown on the IQM Resonance web page; Qiskit prints them reversed):

![IQM Resonance job page](screenshots/iqm_job_jun2026.png)

| Reading | Portfolio | Times | |
|---|---|---:|---|
| 110110 | Apple, Amazon, J&J, ExxonMobil | 1,236 | 4 stocks: discarded |
| **100110** | **Apple, J&J, ExxonMobil** | **917** | the exact best |
| 010110 | Amazon, J&J, ExxonMobil | 156 | 4th best |

1. **Keep only valid readings**, the ones with exactly 3 stocks: 1,530 of 4,000. The most frequent reading of all had 4 stocks; the weak links of section 8 let it through.
2. **Count.** The exact best portfolio appeared 917 times: **60% of valid readings**, against 5% (1 in 20) for random picking, or **12 times** better than random.
3. **Compare.** The four most frequent valid portfolios were exactly the four best-scoring ones.

![How the circuit reshaped the odds](figures/probabilities.png)

The chart shows the share of valid readings for each of the 20 portfolios, from best to worst score. Random picking would give 5% to each (dashed line). The ideal, noiseless circuit puts 88% on the best one; the real machine, with noise, 60%.

## 13. Grading

For each of the 24 problems (8 decisions × 3 sizes) the experiment records, among **valid** readings:

- **hit rate:** the share that is the exact best portfolio;
- **× random:** hit rate divided by random picking's chance (1/20, 1/70 or 1/252);
- the chance that the best appears in **20** valid proposals, and the share in the **best 10%**.

The success rule, fixed before running: per size, the average × random across decisions must be at least 2, and its 95% margin of error must stay above random. Results are in [RESULTS.md](../RESULTS.md).

## 14. What this shows, and what it does not

- It shows the full path from a familiar financial optimization to a real quantum chip and back, with every number visible.
- It shows that today's hardware, on a small problem, can beat random picking clearly (6 stocks) and less consistently as the problem grows (8 and 10 stocks).
- It does **not** show a quantum advantage. A laptop finds the exact answer instantly for these sizes, and the dials themselves were tuned by simulating the circuit on a laptop, which is only possible because the problem is small.
- It does **not** say anything about how good the Markowitz portfolios are as investments; see the strategy section of [RESULTS.md](../RESULTS.md).
