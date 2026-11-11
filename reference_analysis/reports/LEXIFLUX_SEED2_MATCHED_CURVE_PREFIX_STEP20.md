# LexiFlux matched development learning curve

- checkpoints: `[5, 10, 15, 20]`
- left mean success: `0.318359`
- right mean success: `0.304688`
- equal-checkpoint right−left: `-1.3672 pp`
- game-identity cluster bootstrap CI95: `[-4.9951,+2.2861] pp`
- game-identity cluster sign-flip two-sided p: `0.532765`

| checkpoint | left | right | delta | gains/losses |
|---:|---:|---:|---:|---:|
| 5 | 0.2891 | 0.2578 | -3.125 pp | 7/11 |
| 10 | 0.2578 | 0.2344 | -2.344 pp | 6/9 |
| 15 | 0.4141 | 0.3594 | -5.469 pp | 12/19 |
| 20 | 0.3125 | 0.3672 | +5.469 pp | 16/9 |

This is a development learning-curve/sample-efficiency diagnostic. It is not a sealed endpoint, and a partially observed curve is not a fully prospective performance claim.
