# LexiFlux paired actual-rollout acquisition / retention decomposition

Each row matches candidate/control at both ends of the same adjacent checkpoint transition on exact initial prompt/state identity. Retention is evaluated only where both arms succeeded at the left checkpoint; acquisition only where both failed. This avoids comparing different eligibility sets.

| pair | transitions | jointly mastered | retention Δ | jointly failed | acquisition Δ |
|---|---:|---:|---:|---:|---:|
| seed0 LexiFlux - outcome | 586 | 146 | +17.12 pp | 324 | +3.40 pp |
| seed0 LexiFlux - shuffle | 586 | 148 | +10.81 pp | 335 | +4.48 pp |
| seed1 LexiFlux - beta0 | 585 | 147 | +13.61 pp | 327 | +2.45 pp |
| seed2 LexiFlux - beta0 fixed50 | 579 | 157 | +5.73 pp | 320 | +0.62 pp |

## Exact pooled results

### seed0 LexiFlux - outcome

- jointly mastered retention: candidate `0.9110` vs control `0.7397`; Δ `+17.12 pp`; identity-cluster CI95 `[0.09701492537313439, 0.2586206896551724]`; discordant retained/lost `30/5`; McNemar `p=2.23615e-05`
- jointly failed acquisition: candidate `0.1667` vs control `0.1327`; Δ `+3.40 pp`; identity-cluster CI95 `[-0.007247035573122507, 0.07668711656441717]`; discordant acquired/not `37/26`; McNemar `p=0.207368`

| transition | jointly mastered | retention Δ | jointly failed | acquisition Δ |
|---:|---:|---:|---:|---:|
| 0->5 | 14 | +21.43 pp | 57 | +0.00 pp |
| 5->10 | 12 | -16.67 pp | 35 | -8.57 pp |
| 10->15 | 17 | +5.88 pp | 25 | -4.00 pp |
| 15->20 | 22 | +18.18 pp | 26 | +3.85 pp |
| 20->25 | 12 | +25.00 pp | 30 | +3.33 pp |
| 25->30 | 14 | +42.86 pp | 35 | +8.57 pp |
| 30->35 | 17 | +29.41 pp | 32 | +21.88 pp |
| 35->40 | 14 | +14.29 pp | 28 | +7.14 pp |
| 40->45 | 12 | +16.67 pp | 27 | +0.00 pp |
| 45->50 | 12 | +8.33 pp | 29 | +3.45 pp |

### seed0 LexiFlux - shuffle

- jointly mastered retention: candidate `0.9054` vs control `0.7973`; Δ `+10.81 pp`; identity-cluster CI95 `[0.027395388876412907, 0.19444444444444442]`; discordant retained/lost `23/7`; McNemar `p=0.00522288`
- jointly failed acquisition: candidate `0.1612` vs control `0.1164`; Δ `+4.48 pp`; identity-cluster CI95 `[0.0, 0.09302325581395349]`; discordant acquired/not `37/22`; McNemar `p=0.0674446`

| transition | jointly mastered | retention Δ | jointly failed | acquisition Δ |
|---:|---:|---:|---:|---:|
| 0->5 | 14 | +0.00 pp | 57 | +8.77 pp |
| 5->10 | 9 | -11.11 pp | 36 | -8.33 pp |
| 10->15 | 16 | +12.50 pp | 28 | +7.14 pp |
| 15->20 | 16 | +6.25 pp | 30 | +3.33 pp |
| 20->25 | 18 | +11.11 pp | 29 | -10.34 pp |
| 25->30 | 12 | +25.00 pp | 36 | +8.33 pp |
| 30->35 | 20 | +20.00 pp | 31 | +12.90 pp |
| 35->40 | 17 | +5.88 pp | 27 | +3.70 pp |
| 40->45 | 12 | +8.33 pp | 29 | +6.90 pp |
| 45->50 | 14 | +21.43 pp | 32 | +9.38 pp |

### seed1 LexiFlux - beta0

- jointly mastered retention: candidate `0.8912` vs control `0.7551`; Δ `+13.61 pp`; identity-cluster CI95 `[0.06432644110275694, 0.20869565217391306]`; discordant retained/lost `30/10`; McNemar `p=0.00222143`
- jointly failed acquisition: candidate `0.1407` vs control `0.1162`; Δ `+2.45 pp`; identity-cluster CI95 `[-0.031519302558911014, 0.07770538009190724]`; discordant acquired/not `33/25`; McNemar `p=0.358143`

| transition | jointly mastered | retention Δ | jointly failed | acquisition Δ |
|---:|---:|---:|---:|---:|
| 0->5 | 16 | +0.00 pp | 55 | +0.00 pp |
| 5->10 | 8 | +12.50 pp | 36 | +5.56 pp |
| 10->15 | 21 | +23.81 pp | 23 | +0.00 pp |
| 15->20 | 18 | +27.78 pp | 25 | +4.00 pp |
| 20->25 | 13 | +7.69 pp | 28 | -10.71 pp |
| 25->30 | 16 | +12.50 pp | 40 | +7.50 pp |
| 30->35 | 11 | +0.00 pp | 35 | +5.71 pp |
| 35->40 | 17 | +11.76 pp | 32 | -3.12 pp |
| 40->45 | 15 | +13.33 pp | 24 | +0.00 pp |
| 45->50 | 12 | +16.67 pp | 29 | +13.79 pp |

### seed2 LexiFlux - beta0 fixed50

- jointly mastered retention: candidate `0.8599` vs control `0.8025`; Δ `+5.73 pp`; identity-cluster CI95 `[-0.01370099196976859, 0.1298701298701298]`; discordant retained/lost `19/10`; McNemar `p=0.136046`
- jointly failed acquisition: candidate `0.1187` vs control `0.1125`; Δ `+0.62 pp`; identity-cluster CI95 `[-0.036011080332409975, 0.04912306054152721]`; discordant acquired/not `22/20`; McNemar `p=0.877614`

| transition | jointly mastered | retention Δ | jointly failed | acquisition Δ |
|---:|---:|---:|---:|---:|
| 0->5 | 13 | -15.38 pp | 58 | -6.90 pp |
| 5->10 | 11 | -9.09 pp | 36 | +2.78 pp |
| 10->15 | 18 | +0.00 pp | 29 | +0.00 pp |
| 15->20 | 23 | +8.70 pp | 26 | -7.69 pp |
| 20->25 | 14 | +14.29 pp | 31 | +6.45 pp |
| 25->30 | 16 | +6.25 pp | 34 | +0.00 pp |
| 30->35 | 13 | +7.69 pp | 31 | +12.90 pp |
| 35->40 | 19 | +15.79 pp | 27 | -7.41 pp |
| 40->45 | 11 | -9.09 pp | 23 | +0.00 pp |
| 45->50 | 19 | +21.05 pp | 25 | +12.00 pp |

## Evidence boundary

These are repeatedly observed valid_seen development trajectories. They diagnose how the policies change; they are not sealed generalization estimates. Adjacent transitions share identity clusters, so pooled uncertainty resamples the whole identity cluster rather than treating transitions as independent.
