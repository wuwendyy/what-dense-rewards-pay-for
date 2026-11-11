# RegretShield–LexiFlux seed-3 formal-50 retry-1 protocol

Frozen: 2026-07-29 09:14 UTC, before either retry-1 arm was launched.

This supersedes only the **worker transport** in
`REGRETSHIELD_LEXIFLUX_SEED3_FORMAL50_PROTOCOL_2026-07-29.md`.
The original `1018192` queue was stopped before any arm directory or rollout
existed because a read-only runtime preflight found `/proc/self` and `/dev/fd`
unusable. The marker
`REGRETSHIELD_LEXIFLUX_SEED3_FORMAL50_1018192_SUPERSEDED` records that refusal.

All algorithms, hashes, seeds, hyperparameters, checkpoints, endpoints,
statistics, non-inferiority margin, and decision rules remain unchanged.
Retry-1 changes only:

- worker: healthy user-authorized `1018186`;
- scheduling: wait for the worker-1018186 paired smoke completion marker,
  then run candidate and control sequentially on the same worker;
- add a hard runtime preflight requiring readable `/proc/self`, `/dev/fd`,
  the project Python environment, Ray import, Torch CUDA, and exactly 8 GPUs.

Reserved workers `1018223`, `1018195`, `1018194`, and `1018193` remain
excluded. A preflight or hash failure refuses the attempt before launch.

The retry-1 arm names are:

- candidate:
  `agentic_alfworld_exactregret_progress_flux_global_regretshield_b025_q3i_full_n1018186_regretshield_seed3_matched_formal50_retry1_n1018186_0729`;
- control:
  `agentic_alfworld_exactregret_progress_flux_global_complete_b025_q3i_full_n1018186_lexiflux_seed3_matched_formal50_retry1_n1018186_0729`.

This is still a one-seed pilot. Passing cannot establish SOTA or final
acceptance without independent seeds and sealed OOD evaluation.

The pre-result decision implementation is frozen as
`harness/gate_regretshield_formal.py`, SHA256
`4da4779b2a345f0b4b30cf80c3cd688177b7e139b7989d8e9f813557c3123ff8`.
Its five boundary tests pass, including explicit rejection of a negative
point estimate even when it lies inside the non-inferiority margin.

