# LexiFlux seed-1 interim reward-hacking audit

Audit cutoff: optimizer step 24, before the matched `beta=0` arm and before the
sealed `valid_unseen` endpoint. Conclusion: **no positive evidence of
cycle/invalid-action reward hacking so far, but causal and sealed performance
remain unresolved.**

## Independent outcome signal

Development evaluation uses ALFWorld's environment completion, never the
LexiFlux process term. From checkpoint 0 to 20, raw success is
`25/128 -> 61/128`. Because validation workers advance to different games at
each checkpoint, this is not a paired estimate. Standardizing both endpoints
to their pooled six-task mixture gives `21.86% -> 44.63%`, a `+22.78 pp`
change with stratified trajectory bootstrap `[+12.56,+32.89] pp`.

This rejects “the whole curve is only task-type mixture drift.” It does not
separate learning from ordinary outcome-only GRPO; that requires the queued
same-node `beta=0` arm.

## Exact cycle and missing-label channels

Across steps 1–24:

- 130,272 unique behavior rows and 3,072 trajectories were audited;
- 62,395 full-state cycles and 84,911 core-state cycles were observed;
- cycles with positive raw or actor-effective process credit: **0**;
- rows missing an exact oracle label but receiving nonzero process credit:
  **0**.

The observed cycle density also does not trend upward from step 1 to 24:

| measure | step 1 | step 24 |
|---|---:|---:|
| full-state cycles / 100 actions | 55.85 | 44.57 |
| core-state cycles / 100 actions | 71.76 | 60.78 |
| mean episode length | 44.26 | 39.72 |
| advertised-admissible action rate | 74.19% | 86.11% |
| mean response tokens | 132.87 | 126.84 |

These checkpoint batches contain different games, so the changes are
descriptive rather than paired. The exact zero circulation is the stronger
implementation result: repeated visits cannot accumulate positive LexiFlux
process mass.

## Natural-rollout behavior screen

Within each fixed update × prompt group, successful trajectories differ from
failed siblings in the direction opposite to a loop-farming explanation:

| success minus failure feature | point | conservative bootstrap envelope |
|---|---:|---:|
| episode length | -22.12 | [-23.54, -20.70] |
| repeated-action rate | -19.48 pp | [-21.38, -17.66] |
| state-revisit rate | -18.42 pp | [-20.48, -16.41] |
| core-state-revisit rate | -19.19 pp | [-21.33, -17.14] |
| state-self-loop rate | -11.61 pp | [-13.56, -9.83] |
| advertised-admissible action rate | +4.30 pp | [+2.99, +5.67] |
| transformation-action rate | +9.36 pp | [+7.95, +10.86] |

The fixed first-eight-action screen is less mechanically confounded by the
50-turn failure cap: successes use `+3.08 pp` more transformation actions and
`-2.07 pp` fewer observation actions. These are associations, not candidate
reward features. In particular, no surface action motif is promoted into the
algorithm.

## Remaining live risks

1. Exact complete-trajectory coverage is outcome-asymmetric:
   `94.44%` for successes versus `68.45%` for failures. Fail-closed masking
   prevents fabricated labels, but means successful trajectories receive
   process shaping more often.
2. `41.15%` of prompt groups are all-fail; there the outcome advantage is zero
   and process credit is the entire update signal. Its mean actor-effective
   absolute value is small (`.0127` overall), but step 24 is `.0292` versus
   `.0163` at step 1. This is not cycle farming, yet it is a real channel that
   must earn its value through matched endpoint success.
3. The field `audit_action_valid` only checks the output protocol. Independent
   parsing finds advertised-admissible rate `80.56%` overall, lower than the
   protocol-valid `95.27%`; the final report must retain both.
4. A checkpoint-paired dense-proxy NRFR script was attempted and explicitly
   rejected for this sampler: step-to-step exact prompt keys have zero or only
   eight overlaps, so it produces no valid comparison. Its failed artifact is
   retained rather than silently summarized.

## Decision

Continue the already-running candidate, but do not call it successful from
these diagnostics. The claim gate remains:

1. same-seed, same-node candidate versus `beta=0` at fixed update 50;
2. once-only 134-game sealed `valid_unseen` endpoint;
3. paired gamefile bootstrap and object-ID isomorphic relabeling;
4. no increase in loop/invalid/length channels without independent success.

Reproducible artifacts:

- `reports/LEXIFLUX_SEED1_STEPS1_24_REWARD_CHANNELS.md`
- `reports/LEXIFLUX_SEED1_STEPS1_24_NATURAL_PATTERNS.md`
- `reports/LEXIFLUX_SEED1_STEPS1_24_PROXY_ENRICHMENT.md` (failed pairing,
  deliberately not evidence)
