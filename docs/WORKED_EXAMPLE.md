# Worked example: June 2026, pick 3 of 6, every number

This file recomputes, by hand, every number that the presentation and [HOW_IT_WORKS.md](HOW_IT_WORKS.md) show for one problem. The complete machine-generated version, with more decimals, is [tables/2026-06_pick-3-of-6.md](../tables/2026-06_pick-3-of-6.md); the same tables exist for all 24 problems.

Rounding: intermediate values are shown rounded, but every calculation uses full precision.

## 1. Inputs

Daily returns from adjusted prices, 2 Jun 2025 to 29 May 2026 (the 12 months before the decision; 29 May is the last trading day before it).

| Stock | Annual return (mean daily × 252) | Variance (daily × 252) |
|---|---:|---:|
| Apple (AAPL) | 47.27% | 0.0487 |
| Amazon (AMZN) | 32.41% | 0.0884 |
| JPMorgan (JPM) | 16.89% | 0.0459 |
| J&J (JNJ) | 41.48% | 0.0279 |
| ExxonMobil (XOM) | 41.50% | 0.0594 |
| Coca-Cola (KO) | 13.36% | 0.0253 |

Covariances used below: Apple–Amazon +0.0179, Apple–J&J +0.0035, Apple–ExxonMobil −0.0048, J&J–ExxonMobil +0.0010. The full matrix is in the table file.

## 2. Score pieces (λ = 2, k = 3)

Stock piece = return ÷ 3 − 2 × variance ÷ 9:

| Stock | Calculation | Piece |
|---|---|---:|
| Apple | 0.4727 ÷ 3 − 2 × 0.0487 ÷ 9 | 0.1467 |
| Amazon | 0.3241 ÷ 3 − 2 × 0.0884 ÷ 9 | 0.0884 |
| JPMorgan | 0.1689 ÷ 3 − 2 × 0.0459 ÷ 9 | 0.0461 |
| J&J | 0.4148 ÷ 3 − 2 × 0.0279 ÷ 9 | 0.1321 |
| ExxonMobil | 0.4150 ÷ 3 − 2 × 0.0594 ÷ 9 | 0.1251 |
| Coca-Cola | 0.1336 ÷ 3 − 2 × 0.0253 ÷ 9 | 0.0389 |

Pair piece = − 2 × 2 × covariance ÷ 9 = − 4 × covariance ÷ 9:

| Pair | Calculation | Piece |
|---|---|---:|
| Apple–Amazon | − 4 × 0.0179 ÷ 9 | −0.0080 |
| Apple–J&J | − 4 × 0.0035 ÷ 9 | −0.0015 |
| Apple–ExxonMobil | − 4 × (−0.0048) ÷ 9 | +0.0021 |
| J&J–ExxonMobil | − 4 × 0.0010 ÷ 9 | −0.0004 |

(All 15 pairs are listed in the table file.)

## 3. The best portfolio, checked two ways

Apple + J&J + ExxonMobil:

- by pieces: 0.1467 + 0.1321 + 0.1251 − 0.0015 + 0.0021 − 0.0004 = **0.4041**
- by Markowitz directly: return = (47.27% + 41.48% + 41.50%) ÷ 3 = 43.42%; variance of the equal-weight portfolio = 0.0150; score = 0.4342 − 2 × 0.0150 = **0.4041** ✓

It is the largest of the 20 scores (all 20 are ranked in the table file), so it is the exact answer.

## 4. The rule as a penalty

P = the largest, over the six stocks, of |stock piece| + Σ |its pair pieces|. For Apple: 0.1467 + (0.0080 + 0.0051 + 0.0015 + 0.0021 + 0.0014) = 0.1649, the largest of the six, so **P = 0.1649**.

Cost of a reading = − score + 0.1649 × (stocks bought − 3)².

## 5. Qubit numbers

With z = +1 for skip and z = −1 for buy, the cost becomes Σ h·z + Σ J·z·z + a constant, with:

- h = (stock piece + ½ × sum of its pair pieces) ÷ 2 + P × (2k − n) ÷ 2, and the last term is zero because 2k = n;
- J = (2 × P − pair piece) ÷ 4.

| Stock | Stock piece | Sum of its 5 pair pieces | h |
|---|---:|---:|---:|
| Apple | 0.1467 | −0.0138 | (0.1467 − 0.0069) ÷ 2 = **0.0699** |
| Amazon | 0.0884 | −0.0044 | (0.0884 − 0.0022) ÷ 2 = **0.0431** |
| JPMorgan | 0.0461 | −0.0097 | (0.0461 − 0.0048) ÷ 2 = **0.0206** |
| J&J | 0.1321 | −0.0023 | (0.1321 − 0.0012) ÷ 2 = **0.0654** |
| ExxonMobil | 0.1251 | +0.0066 | (0.1251 + 0.0033) ÷ 2 = **0.0642** |
| Coca-Cola | 0.0389 | −0.0038 | (0.0389 − 0.0019) ÷ 2 = **0.0185** |

Links: 2 × P = 0.3298.

- Largest: Apple–Amazon, (0.3298 − (−0.0080)) ÷ 4 = **0.0844**
- Smallest: Amazon–ExxonMobil, (0.3298 − 0.0053) ÷ 4 = **0.0811**

## 6. Scale and angles

Largest absolute value among the 21 numbers: **0.0844** (Apple–Amazon). Everything is divided by it.

Dials for one round (from `results/dials.json`, key `6-2026-06-p1`): marking γ = 3.1416 (π), mixing β = 0.7940.

| | Scaled | Angle = 2 × γ × scaled |
|---|---:|---:|
| Apple | 0.0699 ÷ 0.0844 = 0.828 | 2 × 180° × 0.828 = 298° |
| Amazon | 0.510 | 184° |
| JPMorgan | 0.244 | 88° |
| J&J | 0.775 | 279° |
| ExxonMobil | 0.761 | 274° |
| Coca-Cola | 0.219 | 79° |
| Links | 0.961 to 1.000 | 346° to 360° |
| Mix (every qubit) | | 2 × 0.7940 rad = 1.588 rad = 91° |

## 7. The circuit

```
qubit 0 (Apple)      : H ─ Rz(298°) ─┬─ links ─ Rx(91°) ─ read
qubit 1 (Amazon)     : H ─ Rz(184°) ─┤                   ...
...                                    15 Rzz links, one per pair
qubit 5 (Coca-Cola)  : H ─ Rz(79°)  ─┴─ links ─ Rx(91°) ─ read
```

In code (`qaoa.circuit`): `h` on all qubits; per round `rz(2γh_i)` on each qubit, `rzz(2γJ_ij)` on each pair, `rx(2β)` on all; then `measure_all`. After translation for IQM Garnet: 40 two-qubit (CZ) operations.

## 8. The real machine's answer

Job `01a272c3-046d-7778-be96-3ce340661f41`, 13 Dec 2026, 4,000 readings (one round):

| Stocks in the reading | 0 | 1 | 2 | **3** | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Readings | 6 | 91 | 531 | **1,530** | 1,602 | 216 | 24 |

Most frequent valid readings (stock order):

| Reading | Portfolio | Times | Share of valid | Rank by score |
|---|---|---:|---:|---:|
| 100110 | Apple, J&J, ExxonMobil | 917 | 59.9% | 1 |
| 010110 | Amazon, J&J, ExxonMobil | 156 | 10.2% | 4 |
| 110100 | Apple, Amazon, J&J | 137 | 9.0% | 2 |
| 110010 | Apple, Amazon, ExxonMobil | 107 | 7.0% | 3 |

- hit rate = 917 ÷ 1,530 = **59.9%**
- random picking = 1 ÷ 20 = 5%
- × random = 59.9% ÷ 5% = **12.0**

The ideal, noiseless circuit would have given 87.9% (17.6× random); the noise of the real device brought it down to 59.9%.

With two rounds (the main setting), the same decision gave 464 of 1,435 valid readings = 32.3% (6.5× random). For this date one round did better on the real machine, even though two rounds is better without noise: two rounds use more than twice as many two-qubit operations (90 instead of 40), so they collect more noise.
