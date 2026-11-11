# Gate-C GiGPO SG-score certificate replay audit

Timestamp: `2026-08-03T04:34:34Z`

## Finding

The all-fail trigger reconstruction proves that serialized candidate advantages
are the registered function of `audit_sg_progpo_score`, but the legacy evidence
validator only bounds that score to `[0,1]`. It did not prove that the score
itself came from the registered subgoal-prefix certificate.

After the training-cell seals verify, the postseal scanner now collapses
distributed copies through their self-pointing representatives, orders each
trajectory by its native turn, and independently replays the certificate from
the dumped decoded prompt, exact raw observation sequence, and native validity
and advertised-action booleans. Its compact local implementation separately
parses all six registered ALFWorld goal families, consumes the templated
environment feedback in prefix order with instance tracking, applies exact raw
observation novelty, and compares the resulting progress count divided by
trajectory length to the serialized score. Both GiGPO arms must match in every
update. Contract:
`postseal_gigpo_parent_and_sg_serialized_sg_scores_exactly_replay_the_registered_subgoal_prefix_certificate_from_dumped_prompt_and_raw_trajectory`.

The evaluation-analysis draft advances to schema 66 and the preprotocol to
schema 87. Both remain unfrozen, result-agnostic, and non-authorizing. The
whole-contract parity invariant now covers exactly 52 contracts.

## Frozen-closure preservation

The first implementation directly imported the online certificate module. The
existing exact transitive-closure regression correctly rejected that expanded
final-analysis import surface. The import was removed and replaced by the
independent local replay inside the already registered prospective summarizer;
the exact 17-test Gate-C worker/freeze closure suite then passed. No frozen
closure registry or mandatory hash set was edited.

This replay is outcome-derived and remains unreachable until all training
evidence seals pass. No frozen producer, runner, smoke validator, manifest,
controller, worker assignment, endpoint, margin, hierarchy, or decision
threshold changed. No live rollout, log, mechanism result, evaluation, reward,
success, or validation content was opened.

## Verification

A valid two-trajectory fixture reproduces scores 0 and 1 from the same clean-cup
goal. Changing only the raw progress observation makes the serialized score
fail certificate replay while leaving the downstream fallback formula intact.
A separate result-blind differential panel matches the online certificate for
all six registered ALFWorld goal families. A false per-arm replay flag also
fails final mechanism integrity. The targeted
analyzer/mechanism-summary/preprotocol/final-seal set passes 62/62, the exact
Gate-C closure suite passes 17/17, and a fresh full discovery run passes
613/613. The edited JSON documents parse, all harness shell syntax passes, all
harness/test Python modules compile, and `git diff --check` passes.

The SG-v16 validator verifies all 480 frozen hashes and the Gate-C smoke
validator verifies all 19 frozen hashes without an outcome evaluation. The
Gate-B3 manifest groups, exact model snapshot, and MLX wrapper were also green
in this continuation.
