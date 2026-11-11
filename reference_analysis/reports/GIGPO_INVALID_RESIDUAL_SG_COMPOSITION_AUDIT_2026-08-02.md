# GiGPO invalid-residual × SG composition audit

Date: 2026-08-02 UTC  
Status: **outcome-disclosed operator geometry; not an online result, not frozen,
and no launch authorization.**

## Why this audit was needed

The released ALFWorld GiGPO runner computes discounted task returns, then its
trainer subtracts the current action's `0.1` invalid penalty from both the
episode/action row reward and the step return. With `use_kl_in_reward=False`,
an all-fail prompt therefore need not have zero GiGPO advantage: valid rows
carry `0`, invalid rows carry `-0.1`, and both GiGPO normalizers turn that into
broad validity credit.

The question is not whether SG is nonzero in isolation. It is whether the
registered

```text
A = A_GiGPO + I(all-fail) * 0.3*q_fail*z_population(SG trajectory score)
```

still improves ordering among safe valid actions without undoing the invalid
penalty.

## Reconstruction contract

`harness/audit_gigpo_invalid_residual_sg_composition.py` reconstructs the
released scalar geometry on already-disclosed BG seed-0 data:

- raw rows, including 19,852 distributed padding copies, participate in the
  released GiGPO sample-std normalizers;
- episode channel groups all rows in a prompt;
- step channel groups exact raw observations inside the prompt;
- valid/invalid scalar rewards are `0/-0.1` in binary all-fail prompts;
- the two channels add with released weight 1;
- parent values are mapped back to 254,400 unique actions;
- the frozen SG-v3 certificate is recomputed, using update-level `q_fail`,
  population normalization, and each row's captured objective scale.

Safe comparison classes require exact/goal planner labels plus both
`action_valid=true` and `action_advertised=true`. The planner label is used
only for this disclosed audit, never by the candidate.

## Result

Corpus: 150 updates, 636 all-fail prompts, 260,730 raw / 254,400 unique
all-fail rows.

### Within-prompt progress ordering

There are 16,801 exact safe progress actions and 90,601 exact safe
non-progress actions across 558 prompts containing both classes.

| scalar | progress mean | non-progress mean | progress−nonprogress | pairwise concordance |
|---|---:|---:|---:|---:|
| released GiGPO invalid residue | 0.73239 | 0.78328 | -0.05090 | 45.82% |
| SG additive term only | +0.03770 | +0.00328 | +0.03442 | 56.86% |
| combined GiGPO+SG | 0.77009 | 0.78656 | -0.01647 | 49.45% |

Thus the SG term has the intended direction and closes about two thirds of the
parent's mean negative gap. Combined concordance improves by 3.63 points, but
the registered weight does not fully overcome the validity-only parent
geometry on this disclosed corpus.

Sign alone is uninformative here because every safe row begins positive:

- parent: 16,801/16,801 progress and 90,601/90,601 non-progress positive;
- combined: 6 progress and 81 non-progress rows flip from positive to negative;
- 16,795 progress and 90,520 non-progress rows remain positive.

The learning distinction is mostly relative magnitude, not positive versus
negative action classification.

### Invalid-action safety

All 45,632 invalid actions are negative under released GiGPO. SG gives a
positive additive term to 11,291 of them because trajectory fallback is shared
across the trajectory, but **none flips positive** after composition:

```text
invalid parent negative:   45,632 / 45,632
invalid combined negative: 45,632 / 45,632
mean parent:   -3.73255
mean SG delta: -0.00250
mean combined: -3.73505
```

The current composition therefore preserves the released invalid-action safety
direction on development data.

## Decision

```text
KEEP_REGISTERED_GIGPO_SG_COMPOSITION
NO_POSTHOC_LAMBDA_RETUNING
REQUIRE_VALID_ONLY_ORDERING_DIAGNOSTIC_IN_GATEC
REQUIRE_INVALID_SIGN_PRESERVATION_IN_GATEC
```

This audit does not justify changing `lambda_aux=.3`; doing so on the disclosed
development corpus would turn a diagnostic into tuning. It also does not
justify removing the matched invalid penalty, which would cease to be the
released ALFWorld parent reward contract.

If Gate-B3 passes and a GiGPO Gate-C is frozen, parent and composition evidence
must report at early/best/final checkpoints:

1. all-fail groups/rows with a nonzero GiGPO base;
2. invalid rows and invalid-containing groups;
3. SG-certificate vs non-certificate advantage geometry in the planner-free
   training evidence; and, on a separately registered **postseal shadow
   diagnostic evaluation that never updates the actor**, exact valid-progress
   vs valid-nonprogress mean margin and within-prompt pairwise concordance for
   parent, SG delta, and combined advantage;
4. invalid parent/combined sign flips, with any negative-to-positive flip an
   integrity failure;
5. the already required fixed OOD policy endpoint, length/cycle, and mechanism
   diagnostics.

Artifacts:

- `harness/audit_gigpo_invalid_residual_sg_composition.py`
- `tests/test_audit_gigpo_invalid_residual_sg_composition.py`
- `reports/gigpo_invalid_residual_sg_composition_seed0_disclosed_2026-08-02.json`
- `harness/smoke_gigpo_invalid_residual_differential.py`
- `reports/gigpo_invalid_residual_differential_2026-08-02.json`

Six focused tests pass, including the released episode-vs-step singleton
convention, sample-vs-population normalization,
all-valid zero support, two-channel invalid residue, padding-copy identity, and
tie-aware within-prompt concordance.

A real VERL `DataProto` smoke additionally invoked the pinned official
`gigpo.core_gigpo.compute_gigpo_outcome_advantage` with one `-0.1` invalid row,
observed a nonzero all-fail parent, preserved the invalid row's negative sign,
and verified exact base-plus-SG evidence additivity:

```text
REAL_VERL_DATAPROTO_GIGPO_INVALID_RESIDUAL=PASS
```

## Randomized released-operator differential

The scalar reconstruction was then checked row by row against the pinned
official `gigpo.core_gigpo.compute_gigpo_outcome_advantage`, rather than only
against the handcrafted `DataProto` example.  The deterministic smoke varied
prompt sizes, exact-anchor groupings, action validity, active response lengths,
and distributed padding copies.  It also forced a singleton invalid prompt,
for which the released episode channel uses mean zero/std one while the step
channel centers on the singleton and returns zero.

Across 64 randomized trials, 1,762 raw rows, 1,490 unique actions, and 272
padding copies, the largest absolute difference between the official operator
and offline reconstruction was `7.152557373046875e-07`:

```text
REAL_GIGPO_INVALID_RESIDUAL_DIFFERENTIAL=PASS
```

This validates the reconstruction fidelity; it does not add online evidence or
change the no-retuning decision above.
