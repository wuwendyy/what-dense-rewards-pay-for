# Gate-C GiGPO fallback-trigger reconstruction audit

Timestamp: `2026-08-03T04:27:19Z`

## Finding

The legacy GiGPO/SG evidence validator reconstructs additive composition and
duplicate/action-length objective scaling, but it deliberately does not index
training outcome fields. It therefore did not independently prove that the
serialized SG candidate was generated only for binary all-fail prompt groups,
or that its global `q_fail` dose and trajectory-score normalization matched the
registered operator.

After the training-cell seals verify, each exact rollout snapshot is now
grouped by native prompt and trajectory identity. The postseal scanner requires
the repeated pre-penalty task outcome to be constant and exactly binary
`{0,1}`, reconstructs all-fail status for every prompt, recomputes global
`q_fail`, and then recomputes the candidate group advantage as zero outside an
active all-fail group or as
`0.3*q_fail*(score-mean)/(population_std+1e-6)` when the registered
`population_std >= 0.0001` threshold activates. Both the observational parent
and SG arm must match this reconstruction in every update. Contract:
`postseal_gigpo_parent_and_sg_candidate_group_advantages_exactly_reconstruct_binary_all_fail_prompt_gating_global_q_fail_and_registered_sg_score_normalization`.

The evaluation-analysis draft advances to schema 65 and the preprotocol to
schema 86. Both remain unfrozen, result-agnostic, and non-authorizing. The
whole-contract parity invariant now covers exactly 51 contracts.

## Boundary preservation

This reconstruction is outcome-derived and remains unreachable until all
training evidence seals pass. No frozen producer, runner, or smoke validator
changed. Only the prospective postseal summarizer, analyzer/protocol documents,
tests, and this audit were edited. No live rollout, log, mechanism result,
evaluation, reward, success, or validation content was opened. No frozen
manifest, Gate-B2 amendment, controller, worker assignment, endpoint, margin,
hierarchy, or decision threshold changed.

## Verification

A two-trajectory all-fail fixture reproduces the exact registered positive and
negative group advantages. Flipping one outcome to success makes the same
nonzero candidate fail, and a nonbinary outcome fails separately. A false
per-arm reconstruction flag also fails final mechanism integrity. The targeted
analyzer/mechanism-summary/preprotocol/final-seal set passes 61/61, and a fresh
full discovery run passes 612/612. The edited JSON documents parse, all harness
shell syntax passes, all harness/test Python modules compile, and
`git diff --check` passes.

The SG-v16 validator verifies all 480 frozen hashes and the Gate-C smoke
validator verifies all 19 frozen hashes without an outcome evaluation. The
Gate-B3 manifest groups, exact model snapshot, and MLX wrapper were also green
in this continuation.
