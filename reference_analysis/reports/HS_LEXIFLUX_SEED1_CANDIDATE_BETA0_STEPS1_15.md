# HS-LexiFlux partial-label mechanism screen

Decision: **reject_before_training**.

This is a retrospective operator audit on training rollouts, not a training or held-out performance result.

| task | exact rows | current complete-mask rows | coverage gain | new rows nonzero | nonzero trajectories | HS/raw L1 |
|---|---:|---:|---:|---:|---:|---:|
| place | 99.94% | 99.58% | +0.36 pp | 65.00% | 97.70% | 55.34% |
| clean | 86.03% | 75.47% | +10.57 pp | 36.42% | 88.02% | 53.02% |
| heat | 71.90% | 44.92% | +26.98 pp | 42.37% | 77.72% | 54.57% |
| cool | 63.41% | 43.38% | +20.03 pp | 33.02% | 64.69% | 55.20% |
| two | 82.49% | 67.67% | +14.82 pp | 60.42% | 85.54% | 55.99% |
| look | 100.00% | 100.00% | +0.00 pp | n/a | 95.96% | 60.07% |

## Conservation and information

- Segments: 4436; singleton rate 4.91%; zero-HS rate 22.61%.
- Positive raw segment mass removed: 13.03543.
- Negative raw/HS mass magnitude: 0.90148665/0.45074333.
- Maximum positive HS segment mass: 4.77e-18.
- Maximum halfspace identity residual: 4.77e-18.

## Cycle-hacking screen

| state | cycle class | cycles | positive | max positive mass |
|---|---|---:|---:|---:|
| full_state | all | 82003 | 0 | 2.1684043e-19 |
| full_state | within_one_exact_segment | 69424 | 0 | 2.1684043e-19 |
| full_state | cross_missing | 12579 | 0 | 1.0842022e-19 |
| core_state | all | 111642 | 3 | 0.00089902066 |
| core_state | within_one_exact_segment | 93870 | 0 | 4.3368087e-19 |
| core_state | cross_missing | 17772 | 3 | 0.00089902066 |

## Gates

- Hard gates passed: **False**.
- Information gates passed: **True**.
- Mixed outcome groups: 216; minimum sampled margin 0.7531410667434674; violations 0.
- All-fail groups with nonzero HS credit: 219/242.

HS-LexiFlux is rejected because partial labels admit a positive observed state-cycle channel.  Passing the within-exact-segment proof is insufficient when cycles can cross missing-label transitions.
