# LexiFlux matched development learning curve

- checkpoints: `[5, 10, 15, 20, 25, 30, 35, 40]`
- left mean success: `0.304688`
- right mean success: `0.378906`
- equal-checkpoint right−left: `+7.4219 pp`
- game-identity cluster bootstrap CI95: `[+4.0258,+10.8270] pp`
- game-identity cluster sign-flip two-sided p: `4.99995e-05`

| checkpoint | left | right | delta | gains/losses |
|---:|---:|---:|---:|---:|
| 5 | 0.2266 | 0.2578 | +3.125 pp | 13/9 |
| 10 | 0.2891 | 0.3516 | +6.250 pp | 17/9 |
| 15 | 0.3125 | 0.4453 | +13.281 pp | 27/10 |
| 20 | 0.3203 | 0.4766 | +15.625 pp | 26/6 |
| 25 | 0.3047 | 0.3359 | +3.125 pp | 14/10 |
| 30 | 0.2656 | 0.3672 | +10.156 pp | 23/10 |
| 35 | 0.2891 | 0.3594 | +7.031 pp | 21/12 |
| 40 | 0.4297 | 0.4375 | +0.781 pp | 14/13 |

This is a development learning-curve/sample-efficiency diagnostic. It is not a sealed endpoint, and a partially observed curve is not a fully prospective performance claim.
