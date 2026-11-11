# Gate-C mechanism-smoke freeze audit

Date: 2026-08-02 UTC  
Status: **contract frozen before Gate-B3 outcome; execution not authorized**

## Outcome

The Gate-C full-stack preflight is now an immutable, mechanism-only three-arm
smoke. Its contract is
`reports/GIGPO_ECPO_GATEC_SMOKE_FROZEN_2026-08-02.json`; all 19 pinned hashes
currently validate.

Each arm uses training seed 0, 8 prompt groups, 4 rollouts per group, 8 maximum
actions, and exactly two updates on eight GPUs. The arms are the observational
GiGPO parent, GiGPO+SG-v3, and the independent ECPO reproduction. There is one
attempt per arm and a deterministic infrastructure-only worker order
`1027709, 1027710, 1027712`; reserved workers remain forbidden.

The pre-freeze audit found that the earlier generic smoke geometry used
`test_freq=1`, which would have run validation after every update. This was
corrected before the hash freeze. The frozen smoke has
`val_before_train=false`, `test_freq=-1`, and `save_freq=-1`. Its validator
also rejects any validation JSONL, so no evaluation outcome is produced.

After both updates finish, the smoke validator may reconstruct training
evidence because this is an explicitly post-smoke mechanism check. It validates
the exact Hydra geometry, planner absence, serialized transition/copy/anchor
geometry, additive GiGPO+SG identity or independent ECPO equations, exactly two
matching runtime diagnostics, absence of fatal patterns, and a clean runner
exit. SG must have nonzero candidate and applied evidence; ECPO must have at
least one strict-valid and process-active anchor. The validator reports only
mechanism/accounting summaries, not a performance estimate.

## Authorization boundary

`harness/authorize_gigpo_ecpo_gatec_smoke_candidate.py` accepts only a fully
hashed `SG_PROGPO_GATEB3_FORMAL_ANALYSIS_COMPLETE` whose sealed analysis passes
nested Gate-B2/Gate-B3 integrity and says
`AUTHORIZE_GIGPO_GATEC_PROTOCOL`. Otherwise it emits a veto decision and no
smoke launches.

The guarded controller selects the first frozen candidate that passes the
read-only eight-device/model probe, authorizes only the three no-evaluation
smokes, runs them sequentially on that worker, and stops at the first failed
mechanism seal. It creates the global smoke-complete marker only after all
three per-arm seals exist. The future formal-training freeze is required to
hash both the Gate-B3 completion marker and this smoke-complete marker.

Focused tests cover exact authorization, vetoes, hash tampering, unsealed
analysis, smoke-contract drift, worker-order drift, missing mandatory hashes,
no-validation enforcement, unexercised candidate mechanisms, diagnostic and
fatal-log failures, shell syntax, and refusal before a sealed Gate-B3 result.
