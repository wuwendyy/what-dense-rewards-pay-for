# 07 · Teammate track (Hanyu): plan v1 — learned value / critic, re-scoped after Stage 5

Date: 2026-12-01 (ET). Frozen on commit; any change → `07_TRACK_PLAN_v2.md`, and deviations during execution go to
`analysis/babel_prm/DECISIONS.md`.

**Precedence.** Where this file conflicts with `02_SCOPE.md` ("你的方向") or with items 1, 2 and 4 of
`06_DELIVERABLES.md`, **this file wins**. Everything else in `01`–`06` stands: setup, settings, logging, sealing and
collaboration rules, Babel pitfalls.

**Declared deviation from `05_RULES.md`.** `05` limits the teammate to the write areas listed in `02`/`03`, and
`shared/specs/` is not one of them. This file is nevertheless added here, as a **new** file with no existing file
changed, because the teammate goal prompt (`GOAL_PROMPT.md`) reads only `shared/specs/teammate/`. A plan stored
anywhere else would never reach the agent that executes it. The deviation is raised with Wendy in
`shared/requests/2026-12-01_prm_track_rescope.md`.

Deadlines: poster printed Wed 12/2 noon; poster session Thu 12/3; **report due Mon 12/7**.
Stage 5's deadline cut is now 12/5 00:00 ET (`PREREG_v3.md`).

---

## Part 0 — what this plan is for

What the track must deliver, in order of importance:
1. **P1 — evidence for the report due 12/7.** The project's headline is single-seed: wave 1 found a free anti-loop
   penalty is worth +.29 over C0, and that adding progress on top adds +.004. Its pre-registered multi-seed
   confirmation (wave 2) must reach step 50 before the 12/5 00:00 cut. As of 12/1 morning, 4 of its 9 runs were
   still queued, and Wendy's account had ~300 pending GPU jobs ahead of them
   (`shared/requests/2026-12-01_wave2_seed_shortfall.md`, D56–D57).
2. **P2 — a substantive, clearly owned contribution from Hanyu** that fills the gap a reader will ask about: *did you
   try a learned process reward or critic?* Today the report has only offline evidence (E6, E7 at placebo level).
3. **P3 — finished, analysed and honestly labelled by Sat 12/5 18:00 ET**, leaving two days for writing.

Part B is built against these three goals. Part C says why it serves them better than Part A.

---

## Part A — the original assignment (`02`–`06`, `TEAMMATE_TRACK_v1.md`, written 11/28)

**Question:** can a process reward model or critic learned online during training fix what the main line found
offline? E6 (ridge value) reached a partial correlation of .14 and E7 (frozen 3B judge) .18, both near placebo
level. And how accurate is the learned credit?

**Methods, in priority order:**
1. PRIME (implicit PRM; process reward = β·log(π_rm/π_ref)).
2. SPA-RL (a progress estimator that splits the outcome into per-step contributions, Σc_t ≈ R; r_t = α·c_t + β·g_t).
3. Turn-PPO (a learned critic on the turn-level MDP, GAE over turns).
4. If time allows: an RLAnything-style ±1 hindsight step reward model, or a SWEET-RL-style critic that sees privileged
   information.

**Not allowed:** main-line methods and their fusions, placebo or shuffle controls, models of 3B or larger, extra seeds
for methods that are not effective.

**Setup:** main-line hyperparameters; `p5_` run names; screen at seed 0 for 30 steps; validate at seeds 1–3 for
50 steps; WandB project `fluxpo-prm-track`; three copies of all dynamics.

**Suggested next steps, as written:**
1. Babel setup.
2. Implement each method with unit tests.
3. Screen every method: dev@10/20/30, valid_seen@30, train-probe@30, game-paired against seed-0 C0, E3·C1 and
   GiGPO(1).
4. Credit quality against h\* over training, compared with E6/E7 offline.
5. 3 seeds × 50 steps for effective methods, with Holm correction.
6. `PRM_TRACK_REPORT.md`, including the behaviour patterns of the effective methods.

---

## Part B — the track we will run

### B0. Lane 0 (standby): lend this account's queue to Stage 5 wave 2  **[needs Wendy]**

**Situation (12/1 ~03:00 ET).** Four wave-2 seeds are still queued: `s5_N4_C1L_s2`, `s5_N4_C1L_s3`, `s5_N7_C0L_s2`
and `s5_N7_C0L_s3`. Most of their 20 h at 0/50 was spent crash-looping on a faulty node, not waiting in the queue
(D56/D57). That node is now excluded, so they may well start without help.

**Measured priority on `preempt`:**
- Wendy's queued jobs: about 5,070, with ~300 pending GPU jobs ranked above them.
- This account: fair-share 0.76 against Wendy's 0.50, so a `preempt_qos` job would sit near 5,840, with ~12 pending
  GPU jobs ranked above it.

**Trigger:** Lane 0 runs only if Wendy agrees **and** a seed still has not started by **Wed 12/2 18:00 ET**. That
still leaves ~30 h of margin before the latest start (~12/4 03:00) that reaches `final_hf` by the 12/5 00:00 cut.
Running it earlier would only make duplicate runs and spend this account's queue priority for nothing.

**Procedure, if triggered:**
- **Re-check that it helps.** Compare `sprio` for this account against the waiting seeds; if it is not clearly
  higher, Lane 0 is dropped.
- **Same commit, same launcher, same names:** `ONLY=... SEEDS=... src/train/launch_stage5_wave2.sh`, settings
  unchanged.
- **No duplicate runs.** If both accounts have a copy queued, the first to reach RUNNING is kept, and the owner of
  the other copy cancels it at once. Each side cancels only its own jobs.
- **Handover.** Copy `final_hf/`, `fx/`, `launches.log` and the offline `wandb/` directory into the main line's work
  dir with **`rsync -a`, which preserves modification times**. The §6a cut is enforced on `final_hf`'s mtime (D52).
- **This account never runs a sealed eval and never touches a manifest.** Sealing, manifest and unsealing stay with
  the main line under `PREREG_v2`/`v3`.
- **Deadline:** each run needs ~20 h, so a run must start by about 12/4 03:00 ET to reach `final_hf` before the
  12/5 00:00 cut.

**Why it is kept:** these runs feed the pre-registered primary comparison of the project's headline (P1). If one of
them is still stuck by the trigger time, nothing in this track adds as much to the report per GPU-hour. It is not
research by Hanyu, so the track itself (B1–B5) still carries P2.

### B1. Track question

At 1.5B, 65–72% of GRPO groups fail on all 8 attempts, so outcome-only GRPO has a zero advantage on ~65% of turns.
Every method that wins in this project wins by telling trajectories apart inside those groups. The anti-loop penalty
does this for free and drives the zero-advantage rate to 0.

> **Can a value function learned online give that signal, and is it worth anything next to the free penalty?**

The arms form a ladder that separates three reasons a learned value could fail. It is a ladder, not a factorial
design: each rung changes one main thing.

| rung | arm | value model | what it adds over the rung below |
|---|---|---|---|
| 0 | E6, offline (Stage 0, done) | ridge on hashed text features; base-policy data | — (placebo level: partial correlation .14, C1 sign .34) |
| 1 | **`p5_E6C1_s0`** | the same ridge, **refit online every step** on the policy's own data, used as the potential in C1 | **on-policy data** as the policy improves |
| 2 | **`p5_PPO_s0`** | **1.5B LLM critic**; verl-agent's PPO unchanged (no bootstrapping across turns) | **model capacity** |
| 3 | **`p5_TurnPPO_s0`** | 1.5B LLM critic, **turn-level GAE** (TD bootstrapping over turns) | **temporal credit** |

Turn-level GAE with a learned V is potential-based shaping with a learned potential. That ties the track to the main
line's estimator × coupling question.

### B2. Arms (Qwen2.5-1.5B-Instruct, seed 0, 30 steps, main-line settings unless stated)

| run | how | code needed |
|---|---|---|
| `p5_E6C1_s0` | `EST=E6 COUPLING=C1 CKW="beta=0.25"`. E6 already fits online in the main-line patch: before step 1 it has no fit, so the run uses the outcome-only fallback; from step 1 on, each step uses only earlier steps' data. | **none**; 2-step smoke test |
| `p5_PPO_s0` | `ADV=gae COUPLING=native`, critic settings through `FX_EXTRA` (exact keys checked in the smoke test) | **none**; 2-step smoke test |
| `p5_TurnPPO_s0` | turn-level GAE hook (B3), `+fx.prm=turn_gae`, `COUPLING=native` | `src/prm_track/` |
| `p5_TurnPPO_L_s0` | Turn-PPO + anti-loop per-turn penalty (κ = .15) | **conditional:** [needs Wendy], since it reuses the main line's mechanism, **and** `p5_TurnPPO_s0` stable by Thu 12/3. Asks whether a learned critic adds anything once looping is penalised (the learned-signal analogue of N4 − N7) |

**Submit order:** `p5_PPO_s0` and `p5_E6C1_s0` as soon as the environment works (no code) → `p5_TurnPPO_s0` after
B3 is implemented → the conditional arm. Lane 0 goes in whenever its trigger fires. GPU total ≤ 16 (Lane 0 8, track
8), within the 24-GPU per-user cap of `preempt_qos`. Never report wall-clock as a method cost (D29/D35/D51).

**Queue lane:** `preempt` / `preempt_qos` only. This account also has a lab QoS (`r3lit_qos`, `r3lit_preempt_qos`:
two shared A100 nodes, which were busy with lab members' jobs on 12/1). It is **not** used for this course project
unless Hanyu decides otherwise.

**Design of `p5_TurnPPO_s0`** (choices made here; deviations go to DECISIONS):
- **Critic:** Qwen2.5-1.5B-Instruct with a value head (verl's critic worker, created when `adv_estimator=gae`).
  - lr 1e-5, i.e. 10× the actor, as in Turn-PPO and verl-agent's own ALFWorld PPO example. No warmup.
- **Turn value:** v_h = the critic value at the first response position of turn h's row, i.e. the state before the
  action.
- **Reward and advantage:**
  - r_h = o · 1[h = T−1], with o ∈ {0, 1} (the main line's binary outcome); v_T = 0.
  - δ_h = r_h + γv_{h+1} − v_h; A_h = Σ_k (γλ)^k δ_{h+k}, with γ = .99 and λ = .9 (Turn-PPO's values).
  - A_h is broadcast to every response token of turn h and whitened over the batch, as verl's GAE does.
- **Critic target:** every response token of turn h gets the return A_h + v_h (before whitening), so verl's critic
  loss runs unchanged.
- **Everything else as the main line:** 16 × 8 per step; ≤50 turns; KL loss .01 low_var_kl;
  `seq-mean-token-sum-norm`; clip .2; rollout T = 1.0; dev of 128 games every 10 steps.

**How `p5_PPO_s0` differs** (verified in verl-agent @20bd331, 2026-12-01):
- `EpisodeRewardManager` writes the *whole episode reward* onto the last token of **every** turn's row.
- `compute_gae_advantage_return` runs the recursion within each row and never bootstraps across turns. With verl's
  defaults γ = λ = 1 (to be confirmed on Babel), every turn is pushed toward the final outcome against a learned
  baseline.
- Rung 3 − rung 2 therefore isolates temporal credit.

### B3. Implementation (only `src/prm_track/`; no main-line file changes)

- **`turn_gae.py`:** turn-level GAE in numpy on the trajectories `fluxpo_verl.patches.rows_to_groups(data)` already
  rebuilds. Writes advantages and returns back to the rows.
- **`main.py`:** `fluxpo_verl.main` plus a wrapper on the installed `compute_advantage`.
  - When `+fx.prm=turn_gae`, it computes turn-level GAE from `data.batch["values"]`, then calls the main line's
    `_diag_only`, so every fx diagnostic and trajectory dump is written as for any other run.
  - Runs use `fx.coupling=native`, so the main line's `install()` is untouched.
- **`run_arm_prm.sbatch`, `submit_prm.sh`:** copies of the main-line scripts with the entry module and `critic.*`
  overrides changed. They keep the slow-node excludes and the CKW guard (D42) and use
  `WANDB_PROJECT=fluxpo-prm-track`.
- **`test_turn_gae.py`:** known-answer GAE; δ = 0 for a perfect critic; rung-2 equivalence when λ = 1 and the value is
  constant; padding copies share one value.
  - Run with `cd src && python -m pytest -q tests prm_track`, so the main-line suite (131 tests) is checked in the
    same call.
- **Risks found while planning:**
  - **(a) Memory:** a second trainable 1.5B model on 2 × 48 GB cards. Fallbacks: critic parameter and optimiser
    offload, then `CONSTRAINT=A100_80GB`.
  - **(b) E6 refit time** [unmeasured]: ≤60k rows × 4,096 features × 5 bootstrap models, refit every step. It may run
    single-threaded inside the 1-CPU Ray task runner. Read `adv_time_s` in the smoke test. If it adds more than ~5
    min/step, register a lighter copy (fewer rows) from `src/prm_track/main.py`. Never edit `estimators/learned.py`.

### B4. Measurements (every arm; all three copies per `04_LOGGING.md`)

| # | question | measure | compared with |
|---|---|---|---|
| T1 | does the learned value supply gradient where GRPO has none? | zero-advantage rate, overall and in all-fail groups | C0 .64, E3·C1 .65, N7 .00 |
| T2 | how good is the learned value? | E6: in-vivo partial correlation and C1 sign agreement against h\*. Critics: V(s_0) against group success; explained variance of the returns. All over training | E6/E7 offline (STAGE0) |
| T3 | is the credit faithful to true progress? | share of h\*-progress turns with negative advantage, and of backward turns with positive advantage (`analysis.dynamics` reads `adv`/`adv_native`) | C0 .27, E3·C1 .30, C2/C5/C6 .43–.46 (Stage 2); N4/N7 .45–.49 (Stage 5) |
| T4 | does it rediscover anti-looping? | mean advantage on turns in each penalty category (no-op / information / genuine return / other), using `analysis.stage5_mechanism`'s categories | N7's penalty decomposition |
| T5 | does it train better? | dev@10/20/30, valid_seen@30, train-probe@30, game-paired bootstrap (10k) | C0, E3·C1, GiGPO(1) and **N7, N4, MVPO** seed 0 (all in `results/babel/eval_pergame/`, D52) |
| T6 | where does each rung land? | the ladder in B1, and E6·C1 on the Stage 3 quality–gain plot | E3·C1 and the E3/E1 shuffle placebos |
| T7 | what behaviour did it reinforce? (`06` item 6) | for any arm that beats C0: the `PATTERNS_STAGE2.md` families on games it solves and C0 does not | C0 |

Exports: `FX_RESULTS_DIR=results/babel_prm` for `analysis.dynamics extract` and `analysis.export_pergame`; reports go
in `analysis/babel_prm/`.

### B5. Seeds, sealing, decision gate

- **Default: a single-seed screen, reported as such.** No sealed eval, no `PREREG_v2_prm.md`.
- **Gate for seeds 1–3 × 50 steps:** a track arm beats **N7** on valid_seen with a game-paired lower bound > 0,
  **and** the runs can launch by Fri 12/4 12:00 ET. Then write `PREREG_v2_prm.md` first. Otherwise no extra seeds
  (`02`).
- **Sealing rule (from `05_RULES.md`; copy it verbatim into any sub-agent's prompt):** until this track has its own
  preregistration, read no sealed `valid_unseen` success, reward or validation number, and submit no `--sealed` eval.
  Design choices use only dev, `valid_seen` or train-probe. Lane 0 does not change this: its sealed evals are run by
  the main line.

**Expectation, stated in advance:**
- In verl-agent's own paper (GiGPO, 1.5B, ALFWorld, 150 iterations), PPO with a critic reached 54.4% against GRPO's
  72.8%.
- Turn-PPO was tested only on WebShop and Sokoban, at 100–200 steps.
- At 30 steps a critic is undertrained, and E6 was placebo-level offline.

**Nulls are the likely outcome.** With T1–T4 they are still a finding the report can use: at this competence and
budget, a learned value, however it is trained, does or does not substitute for a free hand-written penalty.

### B6. Timeline (ET)

| when | what |
|---|---|
| Tue 12/1 | Babel setup (`01_SETUP.md`); submit `p5_PPO_s0` and `p5_E6C1_s0` and watch their first steps; implement B3 (the numpy part is built and tested on the Mac) |
| Wed 12/2, by noon | smoke-test and submit `p5_TurnPPO_s0`; help print the poster |
| Wed 12/2 18:00 | Lane 0 trigger check: any wave-2 seed not started yet? |
| Thu 12/3 | poster session 3:30–4:50; decide on the conditional arm |
| Fri 12/4 | track runs finish; valid_seen and train-probe evals; dynamics extract; Lane 0 handover as each run finishes (all before 12/5 00:00) |
| Sat 12/5 18:00 | **track cut**: anything unfinished is reported as incomplete with its partial dev numbers |
| Sat 12/5 – Sun 12/6 | `PRM_TRACK_REPORT.md`; this track's section of the report, figures, the team-contribution text |
| Mon 12/7 | report due |

### B7. Depends on Wendy (`shared/requests/2026-12-01_prm_track_rescope.md`)

1. Lane 0 (B0). Default without an answer: not run.
2. The conditional arm `p5_TurnPPO_L_s0`. Default: not run.
3. Acknowledgement of this re-scope and of the `05` deviation.

(Push access is already in place: `alexiazh` has push rights on `wuwendyy/FluxPO`, checked 12/1.)

**Already being done by the main line:** splitting the anti-loop term ("genuine return only", `C1Lret`, run
`s5_X1_C1Lret_s0`, D55/D61). The track's T4 reads against it rather than duplicating it.

---

## Part C — what changed from Part A, and why

| change | reason (goal served) |
|---|---|
| **Lane 0 added, as a standby with a trigger** | The project's headline is single-seed, and its pre-registered confirmation depends on four queued seeds. This account ranks behind ~12 pending GPU jobs on `preempt` against ~300 for Wendy's: the one lever the main line does not have (P1). It is a standby rather than a default, because once the faulty node was excluded (D56/D57) the seeds may start without help, and duplicate runs would waste GPUs and this account's priority. |
| **Compare against N7, N4 and MVPO** | Wave 1 put the free anti-loop penalty at +.286 and MVPO at +.312 over C0, against GiGPO(1) +.066 and E3·C1 +.023 on the same split. A learned method that beats C0 by a few points means little without that bar. Their per-game files now exist (D52) (P2). |
| **Credit accuracy against h\* kept, but no longer the headline question** | The main line showed accuracy does not predict which method trains best: the anti-loop arms and C5/C6 give 45–49% of progress turns negative advantage and still beat C1, the only sign-faithful coupling. T1 and T4 are now the informative questions (P2). |
| **`p5_E6C1_s0` added** | It is the most direct test of Part A's own question (does online learning fix E6's offline failure?) and needs no new code, so the track has a result even if the critic work stalls (P2, P3). The main line skipped training E6 (D8) because offline it looked like noise; that judgement was made on base-policy data and is exactly what online refitting tests. |
| **Turn-PPO kept as the main method, with verl-agent's PPO as its control** | It fits the shared setup and the time. The critic already exists in verl-agent, the hook is contained, and the shipped PPO, which by our reading of the code does not bootstrap across turns, isolates what turn-level GAE adds. |
| **SPA-RL dropped** | Its reported gain (Llama-3.2-3B; 79.1 vs PPO 73.9 on ALFWorld) starts from a policy fine-tuned on expert demonstrations to **73.1%**, and its estimator is trained on that agent's rollouts. Our base succeeds 6–8% of the time, so Σc_t = R is 0 for ~94% of trajectories: the starved-data regime where E6 failed. Its grounding term (+.5 per executable action) overlaps what the anti-loop penalty does (32% of N7's penalised turns are "Nothing happens"), so a gain could not be attributed. A demonstration warm start would break comparability with every main-line run. Future work: B3 builds the PPO + critic base it would need. |
| **PRIME dropped** | Not in verl-agent (it is an upstream verl recipe). It needs a second trainable policy-sized model in the 2-GPU job, starts with zero reward and learns from the same scarce successes, and was validated on math with high base accuracy. Highest engineering risk in a 4-day window (P3). |
| **RLAnything / SWEET-RL dropped** | No time. A SWEET-RL critic that sees h\* would also overlap with the main line's exact-planner E1. |
| **3-seed validation and sealed eval made conditional (B5)** | A screen ends around 12/4 at the earliest. A 50-step × 3-seed confirmation plus its own preregistration and sealed eval fits only if the screen result is strong enough to justify it (P3). |
| **Track cut at Sat 12/5 18:00 ET** | Two days for writing; the course grades analysis and the report, not the number of runs (P3). |
