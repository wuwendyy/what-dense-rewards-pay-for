# RegretShield–LexiFlux paired smoke, worker 1018186

Frozen: 2026-07-29 09:07 UTC, before either new arm was launched.

Status: **implementation/pairing test only; no performance claim**.

This is a transport-equivalent rerun of the already frozen paired-smoke
protocol, moved from busy worker `1011691` to user-authorized idle worker
`1018186`. Workers `1018223`, `1018195`, `1018194`, and `1018193` are excluded.

## Pair

| field | candidate | control |
|---|---|---|
| algorithm | `progress_flux_global_regretshield` | `progress_flux_global_complete` |
| beta | 0.25 | 0.25 |
| model | Qwen2.5-3B-Instruct | same |
| seed | 3 | 3 |
| train / development tasks | 8 / 8 | 8 / 8 |
| sibling trajectories | 4 | 4 |
| maximum turns | 8 | 8 |
| updates | 2 | 2 |
| actor aggregation | global optimizer-minibatch token mean | same |
| request seed | unset | unset |
| worker | 1018186, sequential | same |

Candidate runs first. Both must finish, pass their exact-evidence gates, have
at least 70% oracle coverage and nonzero process credit, and use the corrected
actor-loss path. The candidate must have no positive process coefficient on
incomplete trajectories, no credit on missing labels, and no positive cycle
mass. The control must preserve complete-trajectory LexiFlux conservation.

At update 1, canonical actions, observations, rewards, state hashes, planner
statuses, and potentials must match exactly while at least one process-credit
signature differs. Each arm must have diverse sibling actions in at least 50%
of supported prompt-turn groups.

Passing authorizes the separately frozen 50-update seed-3 pilot on worker
`1018192`. Failing stops that pilot.

## Frozen source hashes

- `agentic_regretshield_algo.py`: `6ac96de42b1f76ad56df0107190406c07af051ff3090880e0bf80378d5fdd18b`
- `agentic_regret_algo.py`: `dc7ce7e3a4f42e88d2d4df444368be846898b192f0047a339ecd61cd8782a16c`
- `main_ppo_regret.py`: `ad49eda54eacc8578c12bd084ad3423cb03d8993b192fa391af761e12fc3ff5e`
- `run_agentic_nvjit.sh`: `c4469f9cb496b95cf4dd6685fe200ccff1516a861d2273d187d6e9ebea3f3304`
- `launch_agentic_regret.sh`: `cd06ec503d54845c413c369834aec99407cfcdfbec13ab66fd029cfc8db2b1bd`
- `audit_exact_evidence.py`: `bd734137b23069bbd4675afa8ca1c821defc29578feb8c3e5a9809fb70befa12`
- `gate_regretshield_smoke.py`: `00d96e0d1d543ee226794da7ce81303028bc57622aed914a5f389bb1ec664a15`
- `gate_bounded_smoke.py`: `767a0730c5ece8d861cfa2e2bda2f59c588d604aff1626999bbbff406ae2ab56`
- `audit_preupdate_behavior_match.py`: `3a888bec3e7df713f7bf7b7f1bee86808f5187fcb1bd6acae7c7358ac9bb6982`

