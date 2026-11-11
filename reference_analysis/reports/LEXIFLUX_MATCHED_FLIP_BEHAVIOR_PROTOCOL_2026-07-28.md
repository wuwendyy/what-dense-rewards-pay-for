# LexiFlux fixed-step matched flip-behavior protocol

Frozen: 2026-07-28 23:34 UTC, before the sampler-fixed seed-1 beta=0 arm
produced its step-50 rollout or validation artifact.  The candidate step-50
artifact already existed, so this is a **semi-prospective secondary mechanism
audit**, not an independent confirmatory endpoint.

## Motivation fixed from step 15

At the matched step-15 development checkpoint, LexiFlux used fewer episode
steps, more `go to` navigation actions, and fewer `look`/`examine`/`inventory`
actions than beta=0.  This is consistent with a shift from repeated
state-confirmation toward goal-directed movement.  It is an observed
behavioral association, not a causal mediation result.

## Fixed step-50 analysis

Once both same-node, same-seed formal arms complete:

1. require exactly 128 initial-state identity-matched occurrences;
2. report the four paired outcome classes: both fail, LexiFlux gain, LexiFlux
   loss, and both success;
3. report the overall LexiFlux-minus-beta0 mean for episode length,
   valid-action rate, distinct/revisited action rate, consecutive-repeat rate,
   navigation rate, and observation rate;
4. obtain 95% intervals by resampling the initial-state identity clusters
   100,000 times;
5. report first-action agreement and first action-sequence divergence, but do
   not interpret the first divergent action as causing the outcome;
6. treat all gain/loss-class summaries as post-treatment-selected descriptive
   quantities, never causal mediation estimates.

The frozen persistence questions are whether the step-15 directions remain at
step 50 for:

- navigation rate: LexiFlux higher;
- observation rate: LexiFlux lower;
- episode length: LexiFlux lower.

These mechanism questions do not replace the fixed step-50 efficacy comparison
or the sealed `valid_unseen` endpoint.  There is no alpha-spending claim, and a
directional persistence result cannot rescue a failed efficacy endpoint.

## Frozen implementation

- analyzer:
  `harness/analyze_alfworld_matched_flip_behavior.py`
- analyzer SHA-256:
  `640af2a47a14e5360a4add58108ba1b9c2549896cbecac80ef010d33190182f2`
- bootstrap seed: `20260728`
- bootstrap draws: `100000`

