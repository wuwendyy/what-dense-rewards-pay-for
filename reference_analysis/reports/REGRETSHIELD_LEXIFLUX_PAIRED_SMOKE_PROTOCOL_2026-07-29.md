# RegretShield--LexiFlux paired integration-smoke protocol

Frozen: 2026-07-29 00:40 UTC, before either smoke rollout exists.

Status: **implementation and signal test only; no performance claim**.

## Question

Does the opt-in RegretShield implementation execute through two real ALFWorld
GRPO updates, preserve its advertised algebra and cycle constraints, and
change process credit without changing the pre-update sampled behavior relative
to complete-trajectory LexiFlux?

This smoke cannot establish accuracy, non-inferiority, or superiority.  Eight
training tasks, eight development tasks, and two updates are deliberately too
small for those claims.

## Frozen pair

Both arms run sequentially on allowed worker `1011691`, only after the frozen
AMP-DRL final evaluation has released that worker.

| field | RegretShield | control |
|---|---|---|
| base model | Qwen2.5-3B-Instruct | same |
| algorithm | `progress_flux_global_regretshield` | `progress_flux_global_complete` |
| beta | 0.25 | 0.25 |
| data/environment seed | 3 | 3 |
| train / development tasks | 8 / 8 | 8 / 8 |
| sibling trajectories | 4 | 4 |
| maximum turns | 8 | 8 |
| optimizer updates | 2 | 2 |
| actor aggregation | global optimizer-mini-batch token mean | same |
| planner timeout | 5 seconds | same |
| per-request rollout seed | unset | unset |

The candidate runs first.  Sequential execution avoids GPU contention but
does not remove wall-clock or planner-runtime nuisance, so the exact behavior
pairing gate is reported separately from each arm's implementation gate.

## Frozen implementation hashes

- `agentic_regretshield_algo.py`:
  `6ac96de42b1f76ad56df0107190406c07af051ff3090880e0bf80378d5fdd18b`
- `agentic_regret_algo.py`:
  `dc7ce7e3a4f42e88d2d4df444368be846898b192f0047a339ecd61cd8782a16c`
- `main_ppo_regret.py`:
  `ad49eda54eacc8578c12bd084ad3423cb03d8993b192fa391af761e12fc3ff5e`
- `audit_exact_evidence.py`:
  `bd734137b23069bbd4675afa8ca1c821defc29578feb8c3e5a9809fb70befa12`
- `gate_regretshield_smoke.py`:
  `00d96e0d1d543ee226794da7ce81303028bc57622aed914a5f389bb1ec664a15`

Any mismatch stops this frozen attempt.

## Hard per-arm gates

Both jobs must finish with `rc=0`, retain both rollout files, use the corrected
global actor loss, have at least 0.70 exact-or-goal oracle coverage, and contain
nonzero process credit.

RegretShield additionally requires:

1. no positive process coefficient on an incomplete trajectory;
2. zero process coefficient on every unlabeled row;
3. exact fallback metadata and coefficient algebra;
4. no positive full- or core-state cycle mass;
5. zero complete-trajectory cycle mass;
6. planner wall time no greater than the frozen budget plus one-second audit
   tolerance.

The LexiFlux control must pass the existing bounded-flux evidence gate,
including complete-trajectory eligibility and zero full-state cycle mass.

## Pairing and support gates

At update 1, exact padding copies are collapsed and canonical trajectory
multisets are compared using actions, observations, rewards, state hashes,
planner statuses, and exact potentials.  A valid paired result requires:

1. exact equality of the pre-update behavior/evidence multiset;
2. at least one matched trajectory whose process-credit signature differs;
3. action diversity in at least 50% of prompt-turn sibling groups in each arm.

Planner timeout timing can make the strict behavior/evidence multiset differ
even when actions match.  If that happens, it is a failed pairing gate, not an
algorithm failure and not permission to weaken the frozen comparison after
seeing results.

## Decision

- Pass all gates: implementation is eligible for a separately preregistered,
  adequately powered same-node pilot with timeout/coverage non-inferiority as
  a hard safety endpoint.
- Pass both per-arm gates but fail pairing: implementation is validated, but
  this smoke supplies no paired mechanism evidence; diagnose and repeat under
  a new protocol.
- Fail a per-arm gate: stop before any larger run and localize the defect.

