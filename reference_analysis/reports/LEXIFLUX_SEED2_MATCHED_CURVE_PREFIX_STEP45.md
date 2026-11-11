# LexiFlux matched development learning curve

- checkpoints: `[5, 10, 15, 20, 25, 30, 35, 40, 45]`
- left mean success: `0.332465`
- right mean success: `0.364583`
- equal-checkpoint right−left: `+3.2118 pp`
- game-identity cluster bootstrap CI95: `[+0.0592,+6.3888] pp`
- game-identity cluster sign-flip two-sided p: `0.0590094`

| checkpoint | left | right | delta | gains/losses |
|---:|---:|---:|---:|---:|
| 5 | 0.2891 | 0.2578 | -3.125 pp | 7/11 |
| 10 | 0.2578 | 0.2344 | -2.344 pp | 6/9 |
| 15 | 0.4141 | 0.3594 | -5.469 pp | 12/19 |
| 20 | 0.3125 | 0.3672 | +5.469 pp | 16/9 |
| 25 | 0.2734 | 0.3828 | +10.938 pp | 21/7 |
| 30 | 0.3047 | 0.4062 | +10.156 pp | 20/7 |
| 35 | 0.3281 | 0.4062 | +7.812 pp | 17/7 |
| 40 | 0.4062 | 0.4453 | +3.906 pp | 21/16 |
| 45 | 0.4062 | 0.4219 | +1.562 pp | 11/9 |

This is a development learning-curve/sample-efficiency diagnostic. It is not a sealed endpoint, and a partially observed curve is not a fully prospective performance claim.
