# LexiFlux matched development learning curve

- checkpoints: `[5, 10, 15, 20, 25]`
- left mean success: `0.309375`
- right mean success: `0.320312`
- equal-checkpoint right−left: `+1.0938 pp`
- game-identity cluster bootstrap CI95: `[-2.2331,+4.4750] pp`
- game-identity cluster sign-flip two-sided p: `0.591504`

| checkpoint | left | right | delta | gains/losses |
|---:|---:|---:|---:|---:|
| 5 | 0.2891 | 0.2578 | -3.125 pp | 7/11 |
| 10 | 0.2578 | 0.2344 | -2.344 pp | 6/9 |
| 15 | 0.4141 | 0.3594 | -5.469 pp | 12/19 |
| 20 | 0.3125 | 0.3672 | +5.469 pp | 16/9 |
| 25 | 0.2734 | 0.3828 | +10.938 pp | 21/7 |

This is a development learning-curve/sample-efficiency diagnostic. It is not a sealed endpoint, and a partially observed curve is not a fully prospective performance claim.
