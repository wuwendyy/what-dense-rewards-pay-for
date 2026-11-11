# LexiFlux task × exact-planner coverage audit

Comparison: `LexiFlux − beta0` over training steps 1–15.

| task | trajectories/arm | avg exact-row coverage | treatment/control train success | success delta | complete-oracle treatment/control | timeout treatment/control |
|---|---:|---:|---:|---:|---:|---:|
| place | 456 | 99.94% | 51.54%/45.39% | +6.14 pp | 99.78%/99.56% | 0.22%/0.44% |
| clean | 288 | 86.04% | 12.15%/7.99% | +4.17 pp | 76.04%/76.39% | 23.96%/23.61% |
| heat | 312 | 71.89% | 14.74%/13.14% | +1.60 pp | 46.79%/48.08% | 53.21%/51.92% |
| cool | 320 | 63.41% | 16.56%/14.06% | +2.50 pp | 46.88%/45.62% | 53.12%/54.37% |
| two | 408 | 82.50% | 7.84%/4.41% | +3.43 pp | 69.12%/67.65% | 30.88%/32.35% |
| look | 136 | 100.00% | 36.03%/39.71% | -3.68 pp | 100.00%/100.00% | 0.00%/0.00% |

The exact potential is almost universally available for place/look but substantially less available for clean/heat/cool/two. This localizes a mechanism-coverage limitation; it does not prove that coverage alone causes the held-out task-effect pattern.

Training-rollout localization only. Same-step task schedules are matched, but stochastic trajectories come from changing policies; success differences are descriptive and cannot replace held-out matched endpoint inference.
