# LexiFlux seed-1 step-20 to step-25 overlap audit

The development-validation workers advance to a new deterministic task
schedule at every checkpoint. Raw checkpoint rates therefore cannot be paired
as if all 128 tasks were unchanged. This audit pairs repeated
`(gamefile)` identities by deterministic occurrence order and clusters
uncertainty by identity.

## Result

| scope | step 20 | step 25 | delta | paired flips | uncertainty |
|---|---:|---:|---:|---:|---:|
| 56 matched occurrences / 50 identity clusters | 41.07% | 32.14% | -8.93 pp | 7 pass→fail / 2 fail→pass | cluster bootstrap 95% CI [-18.97,+1.72] pp; exact paired p=.180 |

The negative direction survives restriction to repeated tasks, so the
step-25 drop is not explained only by task-type or task-identity mixture.
The interval still crosses zero and the paired subset is not the full
validation population, so this is a regression warning rather than proof of
catastrophic forgetting.

The preregistered response is unchanged: train both candidate and same-node
`beta=0` to fixed step 50, do not select the step-20 development peak, and
open the sealed enumerated `valid_unseen` endpoint only after checkpoint
selection is fixed.
