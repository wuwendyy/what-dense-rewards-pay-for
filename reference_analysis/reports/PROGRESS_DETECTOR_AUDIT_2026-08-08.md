# Progress detectors in agentic RL are unaudited. Here is the audit.

**Date:** 2026-08-08
**Instrument:** `harness/audit_progress_detectors.py`
**Tests:** `harness/test_audit_progress_detectors.py` (38 tests, all passing — verbatim output in §9)
**Machine-readable results:** `reports/progress_detector_audit_2026-08-08.json`
**Follows from:** `reports/BEACON_2605.06078_REPRODUCTION_PLAN_2026-08-08.md` §6.2,
`reports/SCOOP_CHECK_C1_C2_C3_2026-08-08.md`,
`reports/ALLFAIL_GROUP_POTENTIAL_SIGNAL_2026-08-08.md`
**GPU cost:** zero. Everything here runs offline over rollouts already on disk
(7 min 16 s to read the corpus, 16 min 57 s for two 10,000-replicate cluster
bootstraps, on one CPU).

```
python3 harness/audit_progress_detectors.py \
    --steps 1-150 --seeds 0,1,2 --arms parent,bg \
    --json reports/progress_detector_audit_2026-08-08.json
```

---

## 0. What this is

Every dense-credit method for long-horizon language agents rests on a **progress
detector** — a function deciding which steps deserve credit. ProGPO
(arXiv 2607.22724) uses first-visit observation novelty. BEACON (arXiv 2605.06078,
ICML 2026) describes an environment state-change detector in §3.1 and *ships*
fuzzy string matching against oracle expert walkthroughs. Others use LLM judges
or learned process reward models.

**Nobody measures how good these detectors are.** `coverage` and `precision`
appear **zero times** in BEACON, and no precision/recall number, regex list, or
detector code was produced during its review either, despite all four reviewers
raising Φ. GiGPO reports no detector quality for state recurrence. ProGPO
reports none for first-visit novelty. The reason is structural: on most
benchmarks there is no ground truth for "did this step actually make progress".

We have one. Every ALFWorld transition in the Gate-B2 training corpus carries an
**exact unit-cost planner distance `h*`** on both sides
(`env.alfworld.exact_regret=True`), with an explicit `exact`/`goal`/`timeout`
status. So

> `true_progress(t) := h*(s_t) − h*(s_{t+1}) > 0`

and precision, recall and mispayment of any detector are directly computable on
4.0 million real steps.

---

## 1. RESULTS

### 1.1 All steps — N = 4,032,989 steps / 115,200 trajectories / 1,945 game instances

Precision CIs are the **gamefile-level** cluster bootstrap (the conservative
one). `mispay` = fraction of flagged covered steps whose true progress is ≤ 0.
`back` = the subset of those that moved **away** from the goal.

| detector | fires | N flagged | N flagged & covered | precision (95% CI) | recall | F1 | mispay | back | lift over base rate |
|---|---|---|---|---|---|---|---|---|---|
| **our subgoal certificate** | 0.043 | 173,699 | 167,404 | **0.984** [0.980, 0.987] | 0.258 | 0.408 | 0.016 | 0.011 | **5.18×** |
| SG-ProGPO deployed score | 0.040 | 163,072 | 157,055 | 0.984 [0.981, 0.987] | 0.242 | 0.388 | 0.016 | 0.010 | 5.19× |
| **BEACON as shipped, thr 0.95** | 0.064 | 257,299 | 239,719 | **0.911** [0.906, 0.916] | 0.342 | 0.497 | 0.089 | 0.031 | 4.80× |
| BEACON as shipped, thr 0.85 | 0.083 | 333,048 | 302,356 | 0.831 [0.822, 0.840] | 0.393 | 0.534 | 0.169 | 0.038 | 4.38× |
| **BEACON as described (§3.1)** | 0.156 | 628,501 | 562,593 | **0.570** [0.561, 0.579] | 0.502 | 0.534 | **0.430** | **0.301** | 3.00× |
| **ProGPO first-visit novelty** | 0.417 | 1,680,014 | 1,394,999 | **0.307** [0.300, 0.315] | 0.671 | 0.421 | **0.693** | 0.116 | 1.62× |
| *control:* fire on everything | 1.000 | 4,032,989 | 3,366,618 | 0.190 [0.184, 0.196] | 1.000 | 0.319 | 0.810 | 0.090 | 1.00× |
| *control:* fire on nothing | 0.000 | 0 | 0 | undefined | 0.000 | undefined | undefined | undefined | — |
| *control:* random @ ProGPO's rate | 0.416 | 1,678,371 | — | 0.190 [0.184, 0.196] | 0.417 | 0.261 | 0.810 | 0.090 | 1.00× |
| *control:* random @ BEACON-described's rate | 0.156 | 627,348 | — | 0.190 [0.184, 0.196] | 0.156 | 0.171 | 0.810 | 0.090 | 1.00× |
| *control:* random @ BEACON-shipped's rate | 0.064 | 256,871 | — | 0.189 [0.183, 0.195] | 0.064 | 0.095 | 0.811 | 0.090 | 1.00× |
| *control:* random @ subgoal's rate | 0.043 | 174,220 | — | 0.189 [0.183, 0.195] | 0.043 | 0.070 | 0.811 | 0.090 | 1.00× |
| *(self-referential anchor)* BG planner certificate | 0.098 | 395,992 | 395,992 | 1.000 [1.000, 1.000] | 0.620 | 0.765 | 0.000 | 0.000 | 5.27× |

Base rate of true progress among covered steps: **0.1898** (638,901 / 3,366,618).

### 1.2 All-fail groups — N = 1,505,600 steps

The population credit assignment is supposed to rescue, and where every detector
is least constrained. Base rate here is **0.0995** — true progress is half as
common, so lift matters more than raw precision.

| detector | fires | N flagged | N flagged & covered | precision (95% CI) | recall | mispay | **back** | lift |
|---|---|---|---|---|---|---|---|---|
| our subgoal certificate | 0.012 | 17,760 | 16,094 | **0.975** [0.967, 0.982] | 0.142 | 0.025 | 0.017 | **9.80×** |
| SG-ProGPO deployed score | 0.011 | 15,841 | 14,307 | 0.975 [0.967, 0.983] | 0.126 | 0.025 | 0.017 | 9.80× |
| BEACON as shipped, thr 0.95 | 0.019 | 27,992 | 23,297 | 0.813 [0.798, 0.827] | 0.171 | 0.187 | 0.051 | 8.17× |
| BEACON as shipped, thr 0.85 | 0.033 | 49,343 | 37,442 | 0.622 [0.596, 0.647] | 0.211 | 0.378 | 0.060 | 6.25× |
| **BEACON as described (§3.1)** | 0.109 | 163,745 | 127,641 | **0.436** [0.422, 0.450] | 0.504 | **0.564** | **0.396** | 4.38× |
| ProGPO first-visit novelty | 0.359 | 540,297 | 382,498 | **0.160** [0.153, 0.167] | 0.554 | **0.840** | 0.121 | 1.61× |
| *control:* fire on everything | 1.000 | 1,505,600 | 1,110,733 | 0.100 [0.094, 0.105] | 1.000 | 0.900 | 0.080 | 1.00× |
| *control:* random @ each rate | — | — | — | 0.097–0.101 | = firing rate | ~0.900 | ~0.080 | 1.00× |

### 1.3 The single sharpest number

> **In all-fail groups, BEACON's Φ *as the paper describes it* pays for a step
> that moved AWAY from the goal in 39.6% of its firings, against 43.6% that
> moved toward it. Mean `Δh*` among its flagged steps is +0.028 — statistically
> indistinguishable from paying at random with respect to direction.**

The mechanism is visible in one line of evidence (§4): ALFWorld emits
`You pick up the X from the Y.` for *every* pick-up, and a pick-up of the wrong
object strictly increases `h*` because the agent must now put it down. A
detector defined as "object state change" cannot tell those apart.

### 1.4 Calibration — the full `Δh*` distribution among flagged steps

`Δh*` takes only the values {−3, −2, −1, 0, +1} in this corpus (638,901
progress steps are **all** exactly +1; the planner's action space is ALFWorld's
own high-level action space, so no single action can gain more than one step).

**All steps:**

| detector | `Δh* ≤ −2` | `Δh* = −1` | `Δh* = 0` | `Δh* = +1` | mean `Δh*` |
|---|---|---|---|---|---|
| subgoal certificate | 0.0000 | 0.0106 | 0.0058 | **0.9836** | **+0.973** |
| BEACON as shipped (0.95) | 0.0000 | 0.0309 | 0.0582 | 0.9108 | +0.880 |
| BEACON as shipped (0.85) | 0.0000 | 0.0376 | 0.1314 | 0.8310 | +0.793 |
| BEACON as described | 0.0073 | **0.2936** | 0.1289 | 0.5702 | +0.255 |
| ProGPO novelty | 0.0013 | 0.1144 | **0.5772** | 0.3072 | +0.189 |
| control: fire on everything | 0.0012 | 0.0889 | 0.7201 | 0.1898 | +0.097 |

**All-fail groups:**

| detector | `Δh* ≤ −2` | `Δh* = −1` | `Δh* = 0` | `Δh* = +1` | mean `Δh*` |
|---|---|---|---|---|---|
| subgoal certificate | 0.0000 | 0.0174 | 0.0077 | 0.9749 | +0.958 |
| BEACON as shipped (0.95) | 0.0000 | 0.0507 | 0.1361 | 0.8133 | +0.763 |
| BEACON as shipped (0.85) | 0.0000 | 0.0597 | 0.3184 | 0.6219 | +0.562 |
| **BEACON as described** | 0.0062 | **0.3896** | 0.1682 | 0.4360 | **+0.028** |
| ProGPO novelty | 0.0006 | 0.1203 | 0.7190 | 0.1601 | +0.038 |
| control: fire on everything | 0.0007 | 0.0791 | 0.8207 | 0.0995 | +0.018 |

ProGPO's failure mode is different from BEACON-as-described's and worth naming
separately: it is not usually *wrong-direction*, it is **inert**. 57.7% of its
payments land on steps with `Δh* = 0` — a new observation string, no movement
toward the goal. This corroborates the earlier finding
(`PLANNER_FREE_CERTIFICATE_OFFLINE_2026-08-02.md`) that 86.7% of its rewards are
not progress under either certificate, and puts a direction on it.

### 1.5 Are the rankings stable under the controls?

**Yes, and under every stress we applied.**

1. **Every detector beats its own matched random control.** Each random control
   sits at the base rate (0.190 / 0.100) regardless of firing rate, exactly as
   it must. The smallest margin is ProGPO's, 0.307 vs 0.190 — real, but only
   1.62×.
2. **The ordering is identical in all three subsets** (all steps, all-fail
   groups, non-all-fail groups): subgoal ≻ shipped@0.95 ≻ shipped@0.85 ≻
   described ≻ ProGPO ≻ chance.
3. **The ordering survives the worst-case treatment of uncovered steps.**
   Assume *every* flagged step where the planner timed out is a mispayment;
   precision becomes `TP / all flagged`:
   subgoal 0.948, shipped@0.95 0.849, shipped@0.85 0.754, described 0.510,
   ProGPO 0.255, fire-everything 0.158. Same order.
4. **Both bootstrap clusterings agree.** Trajectory-level intervals are ~5×
   narrower than gamefile-level ones; no interval crosses another detector's.

### 1.6 The result that is not about anyone's paper

The **gold-free** detector (our subgoal certificate: task statement + the
environment's own templated messages, no planner, no simulator query, no expert
trajectory) is **more precise than the oracle-dependent one** (BEACON as
shipped, which needs a per-instance official expert walkthrough): **0.984 vs
0.911**, non-overlapping CIs, and 0.975 vs 0.813 inside all-fail groups. It pays
for the difference in recall (0.258 vs 0.342).

That reframes BEACON's §3.1 promise. The paper claims Φ "does not require
learned models or manual annotation"; the release's ALFWorld Φ does require a
gold walkthrough. This audit shows the promise was achievable — just not by the
detector that was shipped, and not by the detector that was described either.

---

## 2. Corpus and coverage — stated in full, nothing dropped

| quantity | value |
|---|---|
| rollout files read | **900 / 900 (100%)** — 6 arms (3 seeds × {parent, bg}) × steps 1..150 |
| JSON lines parsed | 4,152,064 |
| **malformed lines** | **0** |
| duplicate `(traj_uid, turn)` rows | 119,075 — **all exact repeats**, 0 conflicting |
| non-contiguous trajectories dropped | **0** |
| broken observation chains | **0** |
| trajectories | **115,200** |
| **steps (transitions)** | **4,032,989** |
| distinct ALFWorld game instances | **1,945** |
| `audit_exact_regret == 1 + h*_after − h*_before` checked / violated | 3,366,618 / **0** |
| planner-covered steps | **3,366,618 (83.48%)** |
| planner-uncovered steps (timeout / dead-end) | **666,371 (16.52%)** — reported, never dropped |
| BEACON walkthrough join | **115,200 / 115,200 trajectories (100.0%)** |
| goal-template parse failures | **0** (all six ALFWorld families parsed) |

Parsing splits on `"\n"` **only**, never `str.splitlines()`: these JSON strings
contain literal U+2028, and `splitlines()` tears one valid row into two bogus
"malformed" fragments. That exact bug already produced a retracted finding in
this workspace, and there is a unit test for it (§9).

**Two corrections to earlier reports, both in our favour and both stated
because they are corrections:**

- The BEACON reproduction plan recorded **63** distinct training gamefiles with
  a 63/63 walkthrough join. That was a small-slice measurement. Over the full
  900-file corpus there are **1,945** distinct game instances, and the join is
  **100.0%** on all of them. The independent-instance count behind these numbers
  is therefore 1,945, not 63.
- The all-fail audit recorded terminal-state planner coverage as 75.2% exact /
  24.7% timeout. That was **terminal** states. Over all transitions (both
  endpoints certified) coverage is **83.48%**.

### 2.1 Reconstruction fidelity — the harness checks itself

| check | result |
|---|---|
| reconstructed ProGPO score vs the trainer's logged `audit_parent_progpo_score` | **0 / 115,200 mismatches** |
| reconstructed BG score vs logged `audit_bg_progpo_score` | **0 / 115,200 mismatches** |
| self-referential BG detector's precision (must be exactly 1.000 or the harness is wrong) | **1.000** |

The first two are the important ones: the ProGPO detector scored here is not a
lookalike, it is bit-identical to the indicator the deployed runs used.

---

## 3. What each detector is, and how faithfully it was reconstructed

Every detector is a separate, named, documented function in
`harness/audit_progress_detectors.py`. **Nothing published was reimplemented
from prose.**

| detector | source | reconstruction |
|---|---|---|
| **ProGPO first-visit novelty** | arXiv 2607.22724 | **Reused, not reimplemented.** Calls `agentic_bg_progpo_algo.compute_bg_trajectory` and reads `parent_novelty_mask` — the exact function whose trajectory mean the deployed arms logged. Verified against the logged scalar, 0/115,200 mismatches. Note the deployed indicator is *pure* novelty; it is not gated on action validity, and there is a unit test pinning that. |
| **BEACON as described** | 2605.06078 §3.1 + App. D | **Reused** from `harness/probe_beacon_phi_alfworld.py`. ⚠️ **The pattern set is ours** — see §5. |
| **BEACON as shipped** | `migpo/core_migpo.py` @ `c88af457` | **The authors' own code is executed.** `are_similar` and `match_milestones` are lifted out of the released file's AST and run verbatim in a namespace containing only `SequenceMatcher` and `List`; the file's sha256 is recorded in the JSON (`f61f42be81fe…`). The walkthrough table is loaded exactly as `MilestoneLoader` does. Threshold 0.95 is the value `run_alfworld.sh` passes; 0.85 is the function default, reported separately because the paper states neither. |
| **Our subgoal certificate** | `harness/agentic_sg_progpo_algo.py` | **Reused** — `parse_goal` / `observation_facts` / `satisfied_prefix`, the authoritative module the online SG arm runs. This is the raw certificate (prefix strictly increases), the same object measured at 97.8% precision on one seed in `PLANNER_FREE_CERTIFICATE_OFFLINE_2026-08-02.md`; here it measures **98.4%** on 24× more data across all six arms. |
| **SG-ProGPO deployed score** | same module | The certificate ANDed with novelty and action safety — what the online arm would actually pay. Reported so the cost of that gate is visible (recall 0.258 → 0.242, precision unchanged). |
| **BG planner certificate** | `agentic_bg_progpo_algo` | ⚠️ **Self-referential and excluded from all rankings.** Its second conjunct *is* this audit's ground truth, so precision 1.000 is a tautology. Kept only as an upper anchor and as a harness self-test. |
| **Controls** | — | fire-on-everything, fire-on-nothing, and one i.i.d. Bernoulli control per detector matched to that detector's exact global firing rate. |

### 3.1 The one place BEACON-as-shipped's number needs a caveat

BEACON-as-shipped scores 0.911 precision **because it is an oracle**. It is paid
for emitting the next action of the official expert walkthrough at ≥0.95 string
similarity. Its precision is therefore mostly a measurement of *how optimal the
ALFWorld expert walkthroughs are* (answer: 91.1% of walkthrough-matching actions
are strictly `h*`-decreasing) and only secondarily a measurement of a detector's
ability to infer progress. Read next to the gold-free subgoal certificate's
0.984, it is not an impressive number — it is a detector with privileged access
being beaten by one without.

The 8.9% shortfall is itself interesting and reproducible from §4: the shipped
matcher's single forward pointer fires on a *navigation* action that textually
matches the expert's next move at a moment when the agent is somewhere else, so
the same string is on-path for the expert and off-path for the agent.

---

## 4. Auditable evidence — real strings from real trajectories

Sampled uniformly with a seeded reservoir (`BOOTSTRAP_SEED`-derived), so these
are not cherry-picked. Full samples of 120 per category are in the JSON under
`evidence`. Counts under each heading are exact category totals, not estimates.

### BEACON as described — true positives (n = 320,793)

```
[seed1_bg  step134 t6 ] h* 4.0 -> 3.0   act='use desklamp 1'
                                        obs='You turn on the desklamp 1.'
[seed0_bg  step126 t4 ] h* 7.0 -> 6.0   act='take dishsponge 1 from sinkbasin 2'
                                        obs='You pick up the dishsponge 1 from the sinkbasin 2.'
[seed2_bg  step108 t13] h* 1.0 -> 0.0   act='move spoon 1 to sidetable 1'
                                        obs='You move the spoon 1 to the sidetable 1.'
```

### BEACON as described — BACKWARD mispayments (n = 169,286)

This is the failure mode. The action is a textbook "object state change"; it
makes the task strictly harder.

```
[seed2_parent step123 t27] h* 4.0 -> 5.0  act='take spraybottle 1 from garbagecan 1'
                                          obs='You pick up the spraybottle 1 from the garbagecan 1.'
[seed2_parent step19  t15] h* 3.0 -> 4.0  act='take creditcard 1 from sidetable 1'
                                          obs='You pick up the creditcard 1 from the sidetable 1.'
[seed1_bg     step129 t8 ] h* 4.0 -> 5.0  act='take alarmclock 3 from dresser 1'
                                          obs='You pick up the alarmclock 3 from the dresser 1.'
```

### BEACON as described — neutral mispayments (n = 72,514)

```
[seed2_parent step81 t32] h* 5.0 -> 5.0  act='cool potato 2 with fridge 1'
                                         obs='You cool the potato 2 using the fridge 1.'
[seed0_parent step52 t11] h* 1.0 -> 1.0  act='heat potato 1 with microwave 1'
                                         obs='You heat the potato 1 using the microwave 1.'
```

Re-cooling an already-cool object, or heating the wrong instance, is a
"successful heating completion" by §3.1's own words and a no-op by the planner.

### BEACON as described — false negatives (n = 318,108)

```
[seed1_bg step57 t26] h* 7.0 -> 6.0  act='go to cabinet 2'
[seed1_bg step43 t13] h* 2.0 -> 1.0  act='go to desk 1'
```

All milestone detectors share this: navigation toward the goal is real progress
and no state-change detector fires on it. This is a granularity difference, not
an error, and it is why recall tops out around 0.5.

### ProGPO first-visit novelty — inert payments (n = 805,133, `Δh* = 0`)

```
[seed1_bg step103 t2 ] h* 6.0 -> 6.0  act='go to cabinet 1'
                                      obs='You arrive at cabinet 1. The cabinet 1 is closed.'
[seed2_bg step124 t34] h* 2.0 -> 2.0  act='examine pillow 1'
                                      obs="There's nothing special about pillow 1."
```

### ProGPO first-visit novelty — backward payments (n = 161,348)

```
[seed0_parent step106 t7 ] h* 4.0 -> 5.0  act='move tomato 4 to fridge 1'
[seed0_parent step50  t6 ] h* 3.0 -> 4.0  act='take mug 1 from coffeemachine 1'
```

### BEACON as shipped @0.95 — backward payments (n = 7,415 of 239,719 covered)

```
[seed2_bg step111 t10] h* 5.0 -> 6.0  act='go to fridge 1'
[seed0_bg step71  t12] h* 5.0 -> 6.0  act='go to handtowelholder 1'
```

The expert's navigation string matched while the agent was elsewhere on the map.

### Our subgoal certificate — backward payments (n = 1,776 of 167,404 covered)

```
[seed0_bg step144 t43] h* 2.0 -> 3.0  act='move toiletpaper 2 to drawer 5'
[seed0_bg step85  t40] h* 2.0 -> 3.0  act='move toiletpaper 1 to drawer 2'
[seed0_bg step58  t39] h* 3.0 -> 4.0  act='move pencil 3 to drawer 1'
```

A real, nameable defect: the certificate matches the receptacle **type**
(`drawer`) from the goal statement but not the **instance**, so placing into the
wrong drawer scores. 1.1% of its firings. It is recorded here rather than fixed,
because fixing it after seeing the number would be tuning against the
measurement.

### Our subgoal certificate — neutral payments (n = 965)

```
[seed0_bg     step24 t9] h* 4.0 -> 4.0  act='take mug 1 from coffeemachine 1'
[seed1_parent step97 t1] h* 4.0 -> 4.0  act='take mug 1 from countertop 1'
```

---

## 5. What could NOT be faithfully reconstructed, and is therefore excluded

This is the rule that matters most here: we are publishing precision numbers
about other people's methods, and an unfair reconstruction would be both wrong
and unfair. These exclusions are machine-readable in the JSON under
`exclusions`.

1. **BEACON's Φ-as-described is a RECONSTRUCTION, and is labelled as one
   everywhere.** The paper says "pattern matching on environment responses"; the
   README says "object/state predicates". **No regex list, code excerpt, or
   detector specification was ever published, and none was produced during
   review** despite all four reviewers raising Φ. Our pattern set is eight
   templated ALFWorld success sentences (pick / put / move / heat / cool /
   clean / turn-on / slice). It is deliberately *charitable*: it fires on every
   templated success sentence ALFWorld emits, which maximises both its recall
   and its precision relative to any narrower reading. **We do not claim 0.570
   is "BEACON's number".** We claim it is the number obtained by the most
   natural reading of §3.1 and Appendix D, and that the paper does not contain
   enough information to obtain any other.

2. **BEACON-as-shipped on `valid_unseen`: not evaluable, and we say so rather
   than reporting a degenerate zero.** `migpo/alfworld.json` holds exactly the
   3,553 ALFWorld **training** walkthroughs; the join is 63/63 on training
   gamefiles and **0/134** on `valid_unseen`. On training data — the only place
   BEACON's shaping ever applies — the join here is 115,200/115,200 = 100%. A
   "BEACON-as-shipped precision on the validation split" number would be
   identically zero for a reason that has nothing to do with detector quality,
   so it is not reported.

3. **GiGPO (arXiv 2505.10978) anchor-state grouping: excluded, it is not a
   progress detector.** GiGPO groups repeated states across trajectories and
   computes a step-level grouped baseline. There is no function anywhere in it
   that answers "did this step make progress". Scoring its state-recurrence test
   as a progress detector would measure something the method never claims.

4. **LLM-judge process rewards: excluded.** Faithful reconstruction needs the
   exact judge model, prompt, and decoding parameters. No candidate paper
   releases all three for ALFWorld. A judge run with our own prompt would
   produce *our* precision number, not theirs.

5. **Learned process reward models (StepTool-style): excluded.** Requires
   released weights trained on this environment; none are public for ALFWorld.
   Retraining one measures our reproduction, not the published method.

6. **`core_state_hash` change as a Φ: excluded as a strawman.** It was tested
   (`BEACON_2605.06078_REPRODUCTION_PLAN_2026-08-08.md` §6.1) and fires on 56.3%
   of steps because navigation mutates the agent-location predicate, while
   missing heat/cool/turn-on entirely. It is nobody's published detector.

---

## 6. Statistics

- **Cluster bootstrap**, `BOOTSTRAP_SAMPLES = 10000`, `BOOTSTRAP_SEED =
  2026072901` — the convention already in
  `harness/analyze_bg_progpo_formal_gateb1.py`, matched exactly.
- **Two clusterings, both reported.** Steps inside a trajectory are strongly
  dependent (a novelty detector's later firings are conditioned on its earlier
  ones), so the step is not an independent unit. Trajectory-level resampling
  (115,200 clusters) fixes that. Game-level resampling (1,945 clusters) is the
  honest count of independent *problem instances* and gives intervals roughly
  5× wider; those are the ones quoted in §1.
- **One resampling, all statistics.** Precision, recall, mispayment and firing
  rate are derived from the *same* replicate, so they are jointly comparable.
- **Every number carries its N.** Precision on 17,760 flagged steps and
  precision on 1,680,014 flagged steps are both in the tables with their
  denominators.

---

## 7. Limitations of the instrument itself

Stated at full strength. Several of these bound how far the results can be
pushed.

1. **`h*` is an oracle, unavailable at training time.** This instrument can
   *audit* a detector; it cannot be one. Ng/Harada/Russell's own result is that
   `Φ = V*` is the best possible potential, so any method that used `h*` online
   would be making a statement about oracle access, not about a deployable
   signal. The planner also costs 0.28–1.04 s per transition at a 31–47%
   cache-hit rate.

2. **The planner abstains on 16.52% of steps, and the abstentions are NOT
   missing at random.** Coverage is 89.3% in non-all-fail groups but only
   **73.8% in all-fail groups** — the planner is weakest in exactly the
   population the audit most cares about. Worse, detectors differ in how often
   they fire on uncovered steps: 3.6% for the subgoal certificate, 6.8% for
   BEACON-as-shipped, 10.5% for BEACON-as-described, 17.0% for ProGPO (base rate
   16.5%). If timeouts concentrate on hard states where detectors are more often
   wrong, the sharper detectors' precision is optimistically biased. §1.5's
   worst-case bound is the guard: assume every uncovered flagged step is a
   mispayment and the ranking survives, but the *levels* drop
   (subgoal 0.984 → 0.948, ProGPO 0.307 → 0.255).

3. **`h*` is stricter than "completed a subgoal".** Picking up the wrong object
   *is* a semantic subgoal completion and *is* off the optimal path. So a low
   precision against `h*` is not proof that a detector is doing what its authors
   did not intend — it is proof that it does not track optimal progress. Where
   that distinction is load-bearing (BEACON-as-described), §4 shows the actual
   strings so a reader can judge for themselves whether "pick up an object you
   do not need" should be paid.

4. **One environment, one model, one protocol.** ALFWorld, Qwen2.5-1.5B-Instruct,
   T = 50, K = 8, train = 16, 150 steps, 6 arms. Nothing here transfers to
   WebShop, ScienceWorld, or other model scales without being re-measured. The
   1,945 distinct games are drawn from ALFWorld's 3,321 training games.

5. **The corpus is on-policy for two specific algorithms** (ProGPO-parent and
   BG-ProGPO). Detector precision is a property of the *detector × state
   distribution* pair. A policy that wanders more would give ProGPO's novelty
   detector an even lower precision; one that is near-optimal would raise
   everyone's. These numbers describe detectors on the trajectories this
   family's policies actually produce, which is the distribution that matters
   for credit assignment during training, but it is not a policy-free number.

6. **Detector quality is not shown to cause task success.** This audit measures
   detectors. It does not establish that a more precise detector trains a better
   policy — and the local evidence cuts the other way
   (`ALLFAIL_GROUP_POTENTIAL_SIGNAL_2026-08-08.md`: BG's sharper certificate did
   *not* beat ProGPO's noisy one at Gate-B2; BEACON's own Figure 6(a) reports
   credit concentration *anti*-correlated with success). Anyone quoting these
   precision numbers as a reason to prefer a detector is quoting them beyond
   what they support. Closing that gap needs matched online arms, which is GPU
   work and is not in this report.

7. **Trajectory-level "all-fail" is determined post hoc** from
   `audit_outcome` within a prompt group, the same convention the deployed
   trainer used. No issue found, but the subset is defined by outcome, so its
   base rate (0.0995 vs 0.1898) differs by construction and precision must be
   compared via lift, not raw value.

---

## 8. Reproduction

```
# results (zero GPU; ~7 min read + ~17 min bootstrap on one CPU)
python3 harness/audit_progress_detectors.py \
    --steps 1-150 --seeds 0,1,2 --arms parent,bg \
    --json reports/progress_detector_audit_2026-08-08.json

# fast smoke
python3 harness/audit_progress_detectors.py --steps 1-3 --bootstrap-samples 200

# tests
python3 harness/test_audit_progress_detectors.py
```

Vendored inputs (Apache-2.0, unmodified, from `github.com/ZJU-REAL/BEACON`
@ `c88af457`), under the gitignored `third_party/` tree:

| file | sha256 |
|---|---|
| `third_party/BEACON/migpo/core_migpo.py` | `f61f42be81fed0904119d9b16c6a3a5006daf80984470169ed488feaccd3c97d` |
| `third_party/BEACON/migpo/alfworld.json` | `7aefe53bbcdc8d3a95ec72ddef01fe75f131db37cc51b57e8abac3062c732b6c` |

**Known cost:** the bootstrap builds ~126 full-length float64 indicator vectors
(≈4 GB peak RSS) before reducing them per cluster. It completes on this box; it
is the obvious thing to optimise if the corpus grows.

---

## 9. Test output, verbatim

```
$ python3 harness/test_audit_progress_detectors.py
test_fires_on_templated_success_sentences (__main__.BeaconDescribedTests.test_fires_on_templated_success_sentences) ... ok
test_detector_needs_the_walkthrough_and_abstains_without_it (__main__.BeaconShippedTests.test_detector_needs_the_walkthrough_and_abstains_without_it) ... ok
test_functions_come_from_the_release_not_a_paraphrase (__main__.BeaconShippedTests.test_functions_come_from_the_release_not_a_paraphrase) ... ok
test_memoised_are_similar_agrees_with_the_raw_function (__main__.BeaconShippedTests.test_memoised_are_similar_agrees_with_the_raw_function) ... ok
test_sequential_pointer_and_unmatched_padding (__main__.BeaconShippedTests.test_sequential_pointer_and_unmatched_padding) ... ok
test_trial_id_key_derivation (__main__.BeaconShippedTests.test_trial_id_key_derivation) ... ok
test_walkthrough_table_is_training_only (__main__.BeaconShippedTests.test_walkthrough_table_is_training_only) ... ok
test_degenerate_single_cluster_gives_zero_width (__main__.BootstrapTests.test_degenerate_single_cluster_gives_zero_width) ... ok
test_is_deterministic_under_the_seed (__main__.BootstrapTests.test_is_deterministic_under_the_seed) ... ok
test_replicate_totals_match_the_cluster_count (__main__.BootstrapTests.test_replicate_totals_match_the_cluster_count) ... ok
test_calibration_buckets (__main__.ConfusionArithmeticTests.test_calibration_buckets) ... ok
test_hand_computed_metrics (__main__.ConfusionArithmeticTests.test_hand_computed_metrics) ... ok
test_mispayment_is_exactly_one_minus_precision (__main__.ConfusionArithmeticTests.test_mispayment_is_exactly_one_minus_precision) ... ok
test_every_detector_is_documented (__main__.DetectorContractTests.test_every_detector_is_documented) ... ok
test_every_detector_returns_one_flag_per_step (__main__.DetectorContractTests.test_every_detector_returns_one_flag_per_step) ... ok
test_exclusions_are_recorded_with_reasons (__main__.DetectorContractTests.test_exclusions_are_recorded_with_reasons) ... ok
test_covered_and_dh (__main__.GroundTruthTests.test_covered_and_dh) ... ok
test_uncovered_endpoint_on_either_side_kills_coverage (__main__.GroundTruthTests.test_uncovered_endpoint_on_either_side_kills_coverage) ... ok
test_uncovered_step_is_a_bucket_not_a_deletion (__main__.GroundTruthTests.test_uncovered_step_is_a_bucket_not_a_deletion) ... ok
test_conflicting_duplicate_is_flagged (__main__.ParsingTests.test_conflicting_duplicate_is_flagged) ... ok
test_duplicate_rows_are_deduplicated_not_double_counted (__main__.ParsingTests.test_duplicate_rows_are_deduplicated_not_double_counted) ... ok
test_noncontiguous_turns_are_dropped_and_counted (__main__.ParsingTests.test_noncontiguous_turns_are_dropped_and_counted) ... ok
test_regret_identity_is_checked (__main__.ParsingTests.test_regret_identity_is_checked) ... ok
test_u2028_inside_a_string_does_not_split_the_row (__main__.ParsingTests.test_u2028_inside_a_string_does_not_split_the_row) ... ok
test_first_visit_only (__main__.ProGPONoveltyTests.test_first_visit_only) ... ok
test_initial_observation_counts_as_seen (__main__.ProGPONoveltyTests.test_initial_observation_counts_as_seen) ... ok
test_novelty_is_not_gated_on_action_validity (__main__.ProGPONoveltyTests.test_novelty_is_not_gated_on_action_validity)
The deployed parent indicator is pure novelty; keep it that way. ... ok
test_is_deterministic (__main__.ReservoirTests.test_is_deterministic) ... ok
test_keeps_at_most_k_and_counts_everything (__main__.ReservoirTests.test_keeps_at_most_k_and_counts_everything) ... ok
test_short_stream_keeps_everything (__main__.ReservoirTests.test_short_stream_keeps_everything) ... ok
test_bg_certificate_has_precision_one_by_construction (__main__.SelfReferentialDetectorTests.test_bg_certificate_has_precision_one_by_construction)
If this ever fails, the harness -- not the detector -- is wrong. ... ok
test_it_is_declared_self_referential (__main__.SelfReferentialDetectorTests.test_it_is_declared_self_referential) ... ok
test_out_of_order_confirmation_does_not_score (__main__.SubgoalCertificateTests.test_out_of_order_confirmation_does_not_score)
Cleaning something you never picked up cannot advance the prefix. ... ok
test_prefix_increase_fires_in_order (__main__.SubgoalCertificateTests.test_prefix_increase_fires_in_order) ... ok
test_unparsed_goal_is_fail_closed (__main__.SubgoalCertificateTests.test_unparsed_goal_is_fail_closed) ... ok
test_always_fire_precision_is_the_base_rate (__main__.TrivialDetectorTests.test_always_fire_precision_is_the_base_rate) ... ok
test_always_fire_recall_is_free (__main__.TrivialDetectorTests.test_always_fire_recall_is_free)
The point of reporting firing rate: recall 1.0 costs no skill. ... ok
test_never_fire (__main__.TrivialDetectorTests.test_never_fire) ... ok

----------------------------------------------------------------------
Ran 38 tests in 0.121s

OK
```

---

## 10. Honest assessment: main track or workshop?

**Main-track *material*, on the strength of the instrument and one non-obvious
result — but not yet a main-track *paper*, because the missing piece is
causal and costs GPU.**

What is genuinely main-track here:

- **The instrument is the contribution, and it is reusable.** An exact-oracle
  progress-detector audit with 4.0M labelled ALFWorld transitions, five
  reconstructed detectors under one protocol, controls, cluster bootstraps, and
  a stated exclusion list. Nobody in this literature has published anything of
  this shape; `coverage` and `precision` appear zero times in the incumbent.
- **One result is genuinely surprising and would survive review**: the
  **gold-free** detector beats the **oracle-walkthrough** detector on precision
  (0.984 vs 0.911, non-overlapping CIs), while the detector the field's flagship
  paper *describes* pays for backward movement in 39.6% of its all-fail firings
  with a mean `Δh*` of +0.028. That is not a replication note; it is a
  measurement of the field's measurement layer.
- **The reconstruction discipline is defensible under adversarial review.** The
  BEACON-as-shipped numbers come from executing the authors' own functions, with
  a recorded sha256. The one reconstructed detector is flagged as such, three
  times, and the charitable direction of the reconstruction is stated.

What is not, and I will not dress it up:

- **The numbers are directionally unsurprising to anyone who thinks about it for
  ten minutes.** "Novelty is a poor progress signal" and "expert-walkthrough
  matching is a good one" are what you would guess. The value is that they are
  now *measured*, with CIs and N, instead of assumed — but a reviewer who wants
  a surprise will find only one (§1.6), not a table full.
- **The causal link is missing and it is the link the field cares about.**
  Detector precision → task success is untested here, and the local evidence is
  a null (Gate-B2) while BEACON's own Figure 6(a) reports an inversion. A paper
  that reports "here are precisions" and cannot say whether precision matters is
  a diagnostics paper, and diagnostics papers land at TMLR or a
  reproducibility/evaluation track unless the diagnostic changes a decision.
- **One environment.** An instrument paper with a single benchmark is a
  case study with good tooling. ALFWorld happens to be the only environment
  where we have `h*`; that is an honest reason and not an excuse a reviewer has
  to accept.
- **The oracle is not deployable.** The obvious reviewer question — "so what do
  I do at training time?" — has no answer from this artifact alone.

**Concretely:** as it stands, this clears TMLR or an ICLR/NeurIPS
datasets-and-benchmarks / evaluation track comfortably, and would be a strong
workshop paper today. It becomes a main-track submission if one of two things is
added: (a) **a second environment with a ground-truth progress oracle**, turning
a case study into an instrument; or (b) **matched online arms that vary detector
precision while holding everything else fixed**, turning "here are the
precisions" into "here is what precision buys" — which, given the Gate-B2 null,
is at least as likely to be a well-measured negative result as a positive one.
A well-measured negative on that question, with this instrument behind it, is
itself main-track material — but it is not what this report contains.

The strongest one-sentence framing available today is not "we audited BEACON".
It is: **the detector that needs an oracle expert trajectory is less accurate
than the one that needs only the task statement, and the detector the literature
describes is close to direction-free in exactly the population it was built
for.**
