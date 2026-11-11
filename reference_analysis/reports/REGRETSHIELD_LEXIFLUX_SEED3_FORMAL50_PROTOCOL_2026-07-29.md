# RegretShield–LexiFlux seed-3 matched formal-50 protocol

Frozen: 2026-07-29 09:07 UTC, before either formal arm was launched.

Status: **one-seed pilot; not an accepted algorithm or SOTA claim**.

## Question

Does RegretShield's exact, negative-only fallback on incompletely labeled
failed trajectories preserve or improve the validation performance of its
strong complete-trajectory LexiFlux parent, while increasing usable
task-grounded training signal without introducing positive intrinsic reward,
cycle reward, or missing-label credit?

## Fixed pair

Both arms run sequentially on user-authorized idle worker `1018192`. Reserved
workers `1018223`, `1018195`, `1018194`, and `1018193` are excluded.

| field | RegretShield | LexiFlux control |
|---|---|---|
| variant | `progress_flux_global_regretshield` | `progress_flux_global_complete` |
| beta / cost cap | 0.25 / 2.0 | 0.25 / 2.0 |
| model | Qwen2.5-3B-Instruct | same |
| data / environment seed | 3 | 3 |
| request seed | unset | unset |
| train / development tasks per update | 128 / 128 | same |
| sibling trajectories | 8 | 8 |
| maximum turns | 50 | 50 |
| optimizer updates | 50 | 50 |
| validation checkpoints | 0, then every 5 updates | same |
| actor aggregation | global optimizer-minibatch token mean | same |
| planner timeout | 5 seconds | same |

The candidate runs first. The formal queue cannot launch until the new
worker-1018186 matched smoke has passed all implementation, pairing, and
sampling-support gates.

## Frozen outcomes and decision

The **primary endpoint** is paired development success at fixed update 50.
The candidate is only pilot-promising if all conditions hold:

1. candidate point estimate is not below control;
2. the 95% task-cluster bootstrap lower bound for
   `candidate − control` is at least `−2.5 pp`;
3. both implementation/evidence gates pass;
4. update-1 behavior is exactly matched before learning;
5. RegretShield exercises at least one negative-only fallback row;
6. incomplete positive-process rows, missing-label process rows, positive
   full/core-state cycle mass, and reward-channel violations are all zero.

The `−2.5 pp` margin is an uncertainty gate, not permission to call a lower
point estimate “not worse.” If the point estimate is negative, the algorithm
does not meet the user's acceptance criterion even when the confidence
interval passes non-inferiority.

Secondary descriptive outcomes, fixed before results:

- paired success at every scheduled checkpoint;
- final mean episode length and true admissible-action rate;
- complete-label coverage, fallback coverage, and process-nonzero rate;
- mastery retention/acquisition from adjacent checkpoints;
- actual candidate-only/control-only flip trajectories;
- task-cluster bootstrap CI and exact McNemar test.

Best-checkpoint or area-under-curve results cannot replace a failed fixed-50
endpoint. They are diagnostic only.

Passing this one-seed pilot still does not accept RegretShield. Acceptance
requires additional independent seeds and sealed OOD evaluation with the same
non-worse rule. Published STAPO endpoints are an external SOTA reference, not
an apples-to-apples comparator, because official code/checkpoints are
currently unavailable.

## Frozen source hashes

- `agentic_regretshield_algo.py`: `6ac96de42b1f76ad56df0107190406c07af051ff3090880e0bf80378d5fdd18b`
- `agentic_regret_algo.py`: `dc7ce7e3a4f42e88d2d4df444368be846898b192f0047a339ecd61cd8782a16c`
- `main_ppo_regret.py`: `ad49eda54eacc8578c12bd084ad3423cb03d8993b192fa391af761e12fc3ff5e`
- `run_agentic.sh`: `3b6d88b76d4ee89abd7c89e919dd32d467c326567ea78c0a7a12db8d3e1a7afe`
- `run_agentic_nvjit.sh`: `c4469f9cb496b95cf4dd6685fe200ccff1516a861d2273d187d6e9ebea3f3304`
- `launch_agentic_regret.sh`: `cd06ec503d54845c413c369834aec99407cfcdfbec13ab66fd029cfc8db2b1bd`
- `audit_exact_evidence.py`: `bd734137b23069bbd4675afa8ca1c821defc29578feb8c3e5a9809fb70befa12`
- `gate_regretshield_smoke.py`: `00d96e0d1d543ee226794da7ce81303028bc57622aed914a5f389bb1ec664a15`
- `gate_bounded_smoke.py`: `767a0730c5ece8d861cfa2e2bda2f59c588d604aff1626999bbbff406ae2ab56`
- `audit_rollout_sampling_support.py`: `d25920f2d8366fc914e19391703d9870e2faab9be42416d5c3f6d844ac0a7657`
- `audit_online_reward_channels.py`: `a231cb1a4ccdae92111db99302ae605e523f5be83aca65de5249897e29fb14b4`
- `audit_matched_validation.py`: `cc750c2bc284fa10a7090a8ad49391827e116f2ba5aa9a607f9c35169876d1bc`
- `audit_preupdate_behavior_match.py`: `3a888bec3e7df713f7bf7b7f1bee86808f5187fcb1bd6acae7c7358ac9bb6982`

