# GiGPO + SG trajectory-fallback composition prototype

Status: **CPU-validated implementation research; not frozen and not authorized
for online launch**.

The academic parent is the released GiGPO operator (NeurIPS 2025), pinned in
the parent audit to commit `20bd331bdbc9026a5668e11362178e10ab7400c8`.
The shared checkout's `gigpo/core_gigpo.py` remains untouched.

## Composition

The shared adapter first executes the released GiGPO dispatch unchanged. Its
observational parent branch preserves the official advantages and returns
bit-exactly while capturing matched SG-candidate evidence. Its composition
branch then adds the existing planner-free SG-v3 trajectory fallback only for
binary all-fail prompt groups:

```text
A = A_GiGPO + 1[all-fail] * 0.3*q_fail*z_population(SG trajectory score)
```

It inherits the frozen ProGPO values `tau_progress=1e-4`,
`lambda_aux=0.3`, and `epsilon=1e-6`; it introduces no tuned scalar. The SG
term also inherits the deployed duplicate and action-length correction, so one
trajectory contributes one fallback vote even when trajectories have unequal
numbers of action rows or distributed padding copies.

The installer now fails before installing any metadata or advantage hook if
`BG_PROGPO_TAU_PROGRESS`, `BG_PROGPO_LAMBDA_AUX`, or
`BG_PROGPO_EPSILON` attempts to override those registered values. Direct
operator parameters remain available only for unit-level mechanism tests; the
prospective runtime cannot drift them silently.

The runtime contract is planner-free and requires released ALFWorld GiGPO
geometry:

```text
algorithm.adv_estimator=gigpo
algorithm.gamma=0.95
algorithm.gigpo.step_advantage_w=1.0
algorithm.gigpo.mode=mean_std_norm
algorithm.use_kl_in_reward=False
algorithm.filter_groups.enable=False
env.alfworld.exact_regret=False
actor.use_invalid_action_penalty=True
actor.invalid_action_penalty_coef=0.1
actor.loss_agg_mode=seq-mean-token-sum
```

## Validated invariants

- the observational parent preserves both official `advantages` and `returns`
  bit-exactly while recording the supported SG candidate without applying it;
- the composition checks the released GiGPO `returns == advantages` contract
  and fails closed if an upstream implementation ever violates it;
- mixed/success groups preserve the precomputed GiGPO tensor bit-exactly;
- an all-fail group with informative SG scores receives the expected
  `+/-0.2999994` fallback at `q_fail=1`;
- all-fail task outcomes may retain a nonzero released-parent tensor from the
  matched `-0.1` invalid-action penalty; composition preserves that tensor and
  separately reports invalid rows, invalid-containing groups, nonzero-parent
  groups, and the all-fail parent absolute maximum;
- a two-prompt batch with one all-fail group applies `q_fail=0.5` only to that
  group and leaves the mixed/success group exactly at the released parent;
- nonbinary episode outcomes fail closed rather than being silently treated as
  a mixed group;
- degenerate or unparsed SG groups add exact zero;
- unequal action lengths receive equal trajectory-level fallback votes after
  objective correction;
- uneven distributed padding copies leave total trajectory votes unchanged;
- multi-turn fallback is written only on exact `loss_mask` response positions;
- temporary `not_requested` planner placeholders are removed immediately;
- evidence identifies the arm as `gigpo_sg_v3` and separately records the
  released GiGPO base, dtype-cast SG fallback candidate, SG fallback actually
  applied, and combined sequence advantages; the parent records a zero applied
  term;
- evidence also records pre-objective group advantage, objective scale, and
  copy representative, so the validator independently reconstructs each
  update's duplicate/action-length correction and equal trajectory vote.

Eighteen focused unit tests pass. The trainer installer requires an explicit
`GIGPO_SG_VARIANT=parent|sg`, dispatches only GiGPO calls to that arm, leaves
other estimators untouched, and refuses an in-process arm rebind. A real VERL
`DataProto` smoke invoked the official
`gigpo.core_gigpo.compute_gigpo_outcome_advantage`, observed exact-zero GiGPO
advantages on a synthetic all-valid all-fail group, verified the matched observational parent,
then exercised the SG branch with no planner fields:

```text
REAL_VERL_DATAPROTO_GIGPO_PARENT_OBSERVATION=PASS
REAL_VERL_DATAPROTO_GIGPO_SG_SMOKE=PASS
REAL_VERL_DATAPROTO_GIGPO_INVALID_RESIDUAL=PASS
REAL_VERL_DATAPROTO_GIGPO_EVIDENCE_VALIDATOR=PASS
```

The eleven-test mechanism evidence validator requires schema-v4 training
identity and raw transition fields, and rejects arm-identity masquerades,
planner values, parent fallback application, compatibility-alias drift,
nonadditive SG composition, candidate-factorization drift, malformed copy
groups, incorrect objective scales, and unequal trajectory votes. The real
`DataProto` smoke now runs this whole-update reconstruction for the parent, SG,
and invalid-residual cases. It does not index or summarize reward/outcome
fields, but its candidate/application support is still outcome-derived. The
CLI therefore requires `--postseal-or-smoke`; it is not an authorized preseal
health check.

Implementation artifacts:

- `harness/agentic_gigpo_sg_candidate.py`
- `harness/smoke_gigpo_sg_real_dataproto.py`
- `harness/validate_gigpo_sg_evidence.py`
- `harness/validate_gigpo_sg_arm_structure.py`
- `tests/test_agentic_gigpo_sg_candidate.py`
- `tests/test_validate_gigpo_sg_evidence.py`
- `tests/test_validate_gigpo_sg_arm_structure.py`

## Outcome-blind structure prototype

The pre-freeze arm-structure validator composes the existing 150-update,
50/100/150-checkpoint, and fixed 134-game-manifest validator with prospective
GiGPO-specific checks:

- exact Hydra identity for the released GiGPO reward/operator and matched
  training/evaluation settings;
- explicit `gigpo_parent` versus `gigpo_sg_v3` row identity;
- planner values absent and statuses exactly `not_requested`;
- complete raw-transition and mechanism-field schema;
- semantic padding-copy identity, self-pointing representatives, and exact
  `rows/(trajectories * actions * copies)` objective scale.

It deliberately does not index rewards, outcomes, SG scores, GiGPO bases,
fallback support, or combined advantages. A guarded-dictionary test turns that
anti-peek promise into an executable failure if any such field is accessed.
Six focused tests pass, and the real VERL smoke validates parent, SG, and
invalid-residual evidence batches through this structure path as well as the
postseal mechanism path.

The disclosed invalid-residual composition audit is recorded separately in
`reports/GIGPO_INVALID_RESIDUAL_SG_COMPOSITION_AUDIT_2026-08-02.md`. It finds
that SG improves safe progress ordering relative to the validity-only parent
while preserving a negative combined advantage for every disclosed invalid
action. It does not authorize retuning the inherited `0.3` scale.

## Boundary and next gate

This prototype cannot be launched from the current Gate-B2/Gate-B3 chain. A
Gate-B3 pass may authorize freezing a new strong-parent protocol with a
released GiGPO parent arm and a GiGPO+SG composition arm under identical data,
model, inference, and evaluation settings. Before that freeze, the composition
still needs a full Ray/GPU mechanism smoke. Its outcome-blind structure and
postseal mechanism-evidence validators are implemented and CPU-validated, but
the structure validator must still be reviewed, hash-frozen, and exercised on
the full Ray/GPU smoke artifacts after Gate-B3 authorization. Neither should be
used to reinterpret a failed SG-v3 Gate-B3 result.
