# DECISIONS (teammate track)

Each entry: date · decision · reason · evidence path. Append only; to overturn an entry, add a new one that cites it.
Plan: `shared/specs/teammate/07_TRACK_PLAN_v1.md`. Main-line log: `analysis/babel/DECISIONS.md` (D-numbers there; P-numbers here).

---

## P1 · 2026-12-01 · Babel setup: a GPU host, because CPU-only jobs on `preempt` do not start

- **Two CPU-only host jobs on `preempt` / `preempt_cpu_qos` pended for 6+ hours**, with reason `Priority`, although
  the partition showed ~7,700 idle CPUs. One was 8 CPUs for 3 days, the other 4 CPUs for 8 hours. Each was the
  highest-priority pending CPU job in the partition (6,330).
- **Every running CPU-only job on that QoS had started on `babel-y9-29` or `babel-y9-30`**, and the most recent
  start was on 11/29. In practice CPU-only work there is confined to two full nodes. This is the same experience
  the main line had with its autopilot (D30), which it moved to its lab partition.
- **What we did instead:** a 1-GPU host on `preempt_qos` (`~/fluxpo_setup/host_gpu.sbatch`, 6 h). It runs the
  idempotent `~/fluxpo_setup/setup.sh`, stays up for inspection and submissions, and is cancelled as soon as that
  is done.
- **Not used:** this account's lab QoS (`r3lit_qos`, `r3lit_preempt_qos`). Using it is Hanyu's decision (plan B2).

## P2 · 2026-12-01 · WandB on Babel: one key under two hosts

- `wandb login` with the current CLI (0.31) stored the key under `api.forge.coreweave.com`. Older clients, and
  the job script's connectivity probe, use `api.wandb.ai`.
- Hanyu ran `wandb login --host https://api.wandb.ai` as well, so `~/.netrc` has both entries.
- Verified: `api.wandb.ai` accepts the key (entity `hanyuzho-carnegie-mellon-university`), and `healthz`
  returns 200.
- Runs log to project `fluxpo-prm-track`.

## P3 · 2026-12-01 · Critic offloaded to CPU by default in the PPO rungs

- With rollout and training sharing the GPUs, a 48 GB card already holds vLLM's 50% pool (~24 GB) plus the
  actor's sharded fp32 parameters, gradients and Adam state (~12 GB/GPU) plus the actor's peak logits. That is
  what forced the main line's 12,288-token cap (D9).
- A second trainable 1.5B model adds another ~12 GB/GPU, which cannot fit.
- So `critic.model.fsdp_config.param_offload=True` and `optimizer_offload=True` from the first launch, rather than
  spending a queue cycle discovering the OOM. The value head emits no vocabulary logits, so its activations are
  small. Cost: slower critic updates, which are never reported as a method cost (D29/D35/D51).

## P4 · 2026-12-01 · End-of-run evals queued behind each training job

- `src/prm_track/launch_track.sh` submits each run's `valid_seen` and train-probe evals with
  `--dependency=afterok:<training job>`.
- `run_arm.sbatch` requeues itself under the same job id on preemption and on crashes, so the dependency waits
  through those. A run that finally fails leaves its evals `DependencyNeverSatisfied`, which shows in `squeue`.
- This avoids the idle-results problem of the main line's D15 without a CPU autopilot job, which would face P1.
  Never a sealed eval (`05_RULES.md`).

## P5 · 2026-12-01 · TextWorld pinned to the main line's 1.7.0 before any run started

- `install_babel.sh` does not pin TextWorld, and on 12/1 it resolved to **1.8.0**. The main line's environment
  (`results/babel/env/versions.json`) has **1.7.0**.
- TextWorld is the engine underneath ALFWorld's observations and admissible commands, so a version change could make
  the track's runs incomparable with every main-line reference.
- The three training jobs were held (`scontrol hold`, which keeps queue priority) and 1.7.0 was installed. A smoke
  test loaded three random training games through `envs.alfworld_env.AlfworldTextEnv`: observations, admissible
  commands and h\* all came back. The jobs were then released. No run had started before the pin.
- Remaining recorded difference: pandas 3.1.1 → 3.1.2, analysis-only.
- `pip check` prints "textworld 1.7.0 is not supported on this platform", a wheel-tag message. It is the same
  version the main line runs on the same cluster, and the smoke test passes.
- Versions: `results/babel_prm/env/versions.json`.

## P6 · 2026-12-01 · First submission of the three screening runs

From the host node, at commit 44e747d via `src/prm_track/launch_track.sh`. Job ids:

| run | training | valid_seen eval | train-probe eval |
|---|---|---|---|
| `p5_E6C1_s0` | 11351283 | 11351284 | 11351285 |
| `p5_PPO_s0` | 11351286 | 11351287 | 11351288 |
| `p5_TurnPPO_s0` | 11351289 | 11351290 | 11351291 |

Checked before submitting:
- Hydra composes the critic and Turn-PPO overrides: critic `Qwen/Qwen2.5-1.5B-Instruct`, lr 1e-5, CPU offload,
  16,384 tokens per GPU; `adv_estimator=gae` with verl's γ = λ = 1 for the shipped PPO; `fx.prm=turn_gae` with
  `fx.coupling=native`.
- WandB authenticates from the training environment.
- All 157 tests pass on Babel, including the three Turn-PPO verl glue tests that are skipped on the Mac.

## P7 · 2026-12-01 · verl-agent's critic does not import at the pinned commit; fixed in our clone only

- **What happened:** `p5_PPO_s0` and `p5_TurnPPO_s0` both died in `critic_init_model` (exit rc 138) on first start
  with `SyntaxError` at `verl/workers/critic/dp_critic.py:81`.
- **The cause:** at verl-agent 20bd331 that line is a broken line wrap, `position_ids_rmpad =` with its expression
  on the next line and no continuation. So `verl.workers.critic` cannot be imported, and every
  `adv_estimator=gae` run fails, whatever its configuration. The main line never builds a critic, so it never hit
  this. Turn-PPO's own hook had already installed correctly in the log before the crash
  (`[prm] installed turn-level GAE (gamma=0.99, lam=0.9)`).
- **What we did:**
  - Both jobs were held before they could crash-loop through their automatic retries.
  - `src/prm_track/fix_verl_agent.sh` (idempotent, keeps a `.orig`) rejoins the two lines in **our** verl-agent
    clone. The `git diff` is exactly that one line, and the expression is unchanged. It sits on the mrope branch
    (3-D position ids), which a text model never takes.
  - Every `.py` file under `verl/`, `agent_system/`, `recipe/` and `examples/` was then compiled: 0 syntax
    errors, and `verl.workers.critic.dp_critic` imports.
  - The jobs were released. No training step had run before the fix.
- **Guards added:**
  - `launch_track.sh` now refuses to submit a critic rung unless that import succeeds.
  - `src/prm_track/setup_babel.sh` records the full environment recipe: the main-line installer, the TextWorld pin
    (P5) and this fix.
- **Not changed:** any FluxPO main-line file, or the main line's own verl-agent clone. The bug only matters to code
  that builds a critic.

## P8 · 2026-12-01 · This account's queue priority was transient; the critic rungs now queue behind ~40 GPU jobs

**What changed.** At 03:00 ET this account's fair-share factor was **0.76** (priority ~5,840 on `preempt_qos`, ~12
pending GPU jobs ranked above). By 12:20 it was **0.26**, and the two critic runs had priority **3,816**, with 41
pending GPU jobs above them. Slurm's start estimate was 12/3 18:40; the main line found these estimates pessimistic
(D29).

**Why.** The account's normalised share is tiny (`RawShares 1`, `NormShares` ≈ .0028 of `mdiab`). This morning's
high priority only reflected no recent usage, and a few GPU-hours of our own runs used it up:
- the 1-GPU setup host;
- `p5_E6C1_s0` on 2 GPUs;
- the two crashed starts (P7).

The same mechanism will keep pulling priority down while our runs train.

**Consequences.**
- **Critic rungs.** At ~25–30 min/step [estimate: E6·C1's step plus a critic update], 30 steps take ~13–15 h. A start
  by 12/5 03:00 still meets the track cut (12/5 18:00). The estimated 12/3 18:40 start would finish around 12/4
  morning.
- **The lab queue is not a remedy now.** `r3lit-preempt` had 16/16 A100s in use and 5 lab-member jobs pending at
  ~11,200 on 12/1 12:20. Using it would put us behind lab members and compete with them. It stays unused unless
  Hanyu decides otherwise.
- **Lane 0's premise is weaker than plan B0 states.** The priority table in B0 and in
  `shared/requests/2026-12-01_prm_track_rescope.md` describes 12/1 03:00, not a stable property of this account.
  B0's procedure already re-checks `sprio` at the trigger time before doing anything. A correction for the main line
  is drafted, not yet sent.

**First steps of `p5_E6C1_s0`** (12/1 10:18 start, babel-s9-28; single seed, early, not a result):

| step | E6 adv time (s) | complete | zero-adv rate | invalid rate | train success |
|---|---|---|---|---|---|
| 0 | 457 (one-off) | 0 (E6 not fitted yet → outcome-only, as designed) | .65 | .15 | .109 |
| 2 | 63 | 1.0 | .19 | .29 | .117 |
| 3 | 82 | 1.0 | .22 | .30 | .063 |
| 4 | 100 | 1.0 | .19 | .44 | .086 |

- **E6's refit cost grows ~19 s per step** with its data, as expected, and should level off near 3–4 min at the
  60k-row cap. Feature extraction is ~0.4 s/batch and the ridge solves ~25 s at step-1 sizes. The 457 s at step 0
  is unexplained but did not recur.
- **The whole step takes ~1,070 s** (gen 378, update_actor 359, adv 100, old_log_prob 86, ref 84), so the run
  should finish around 20:00 ET on 12/1.
- **Zero-advantage rate .19–.22 against C0's .65 (T1).** The learned potential separates trajectories inside groups
  that all fail, as the shuffled placebos also did on the main line (Stage 1–2). What it does with that gradient is
  T3–T5.
- **Invalid-action rate .15 → .44 by step 4: watch it.** The main line found this rate noisy early on (C0 itself
  reached .31 at steps 3–4, D13). Not acted on.

## P9 · 2026-12-02 · Babel login refused from 00:20 ET; monitoring paused, jobs left to run unattended

- **What happened:** from ~00:20 ET on 12/2, both Babel login nodes answered SSH with the banner
  `Not allowed at this time` and closed the connection. Still the same at 06:22.
- **Cause not determined:** either a maintenance window or an access rate limit; the banner does not say which.
  The track's monitoring had made automated SSH connections every 1–5 minutes since 12/1 morning. After six hours
  of refusals, polling was cut to one attempt every 30 minutes, so that a possible rate limit is not prolonged.
- **What does not depend on login:**
  - running training jobs, and checkpoint resume after requeues (`run_arm.sbatch`);
  - the end-of-run evals, which are queued `afterok` behind their training jobs (P4).
- **Last state seen (12/1 18:30 ET):**
  - `p5_E6C1_s0` at step 24/30, about 20 min/step, so it was expected to finish ~20:40 ET;
  - both critic runs pending, with Slurm's start estimate on 12/2 morning.
- **When login returns:** run `~/fluxpo_setup/status.sh`, check the E6·C1 evals with `sacct -j 11351284,11351285`,
  then `FX_RESULTS_DIR=results/babel_prm python -m analysis.export_pergame --prefix p5_` and
  `python -m prm_track.screen`.

## P10 · 2026-12-02 · `p5_E6C1_s0` finished; its evals failed on a node and were resubmitted; dynamics extracted

**Run.** Completed 30/30 steps at 12/1 20:36 ET (10 h 18 min on babel-s9-28), and `final_hf` was merged. Dynamics
are in `results/babel_prm/dynamics/runs/p5_E6C1_s0.json` (`analysis.dynamics extract`, all sources present: console
30, fx 30, traj 30, gen 30, dev 3).

**Evals.**
- Both queued evals (11351284/5) started at 09:31 on 12/2 on `babel-v5-20`, as Babel came back from the overnight
  login outage (P9). Both were killed by signal 53 within 1–126 s, and no log file was ever created. That points to
  a node that was not ready (`/data` not mounted), not to the eval.
- Resubmitted as 11360401 (`valid_seen`) and 11360402 (train-probe), with `babel-v5-20` added to the exclude list.
  The four evals still waiting on the critic runs had it added in place.

**Late training** (mean of the last 10 steps; references are the main line's seed-0 30-step runs):

| | E6·C1 | C0 | E3·C1 | N7 |
|---|---|---|---|---|
| train success | .110 | .127 | .101 | .285 |
| invalid-action rate | **.388** | .193 | .215 | .138 |
| true-progress turns with negative advantage | .449 | .290 | .245 | .448 |
| backward turns with positive advantage | **.368** | .056 | .059 | .474 |
| zero-advantage rate | .195 | .644 | .647 | .000 |
| revisit rate | .771 | .750 | .769 | .196 |
| no-op rate | .472 | .383 | — | — |

**Dev success** (128 games × 1, T = 0.4) at steps 10/20/30: **.125 / .125 / .172**. C0's is .094 / .117 / .172,
so the pre-registered dev score is .149 against C0's .144.

**Reading [single seed; the valid_seen eval is still pending].**
- **Online refitting does not rescue E6.** The learned potential makes the gradient dense (zero-advantage rate .19
  against .64), but its credit is mis-signed about as often as the anti-loop arms', with none of their
  anti-looping. Dev success equals C0's.
- **One new signature:** the invalid-action rate rises steadily (.15 at step 0, .46 at step 30) and the no-op
  rate is above C0's.
- **Hypothesis [unverified]:** an action that changes nothing gets a progress term of exactly 0, while real moves
  often get a negative one, because a noisy learned value drops between states as often as it rises. So in
  all-fail groups doing nothing becomes the least-punished option. That is the Stage 3 "pays inert steps" failure,
  arising without any injected error.
- **Test (plan T4, from the trajectory dumps):** compare the mean progress term on no-op turns with that on valid
  moves, and track it over training.

## P11 · 2026-12-02 · E6·C1: the "doing nothing is least punished" hypothesis (P10) is rejected; its signal fails on direction, not size

`python -m prm_track.credit_by_kind p5_E6C1_s0` assigns each training turn one category (the main line's
state-key rules, plus validity and h\*). In **all-fail groups** the outcome advantage is exactly 0, so what a turn
receives there is E6's progress term alone:

| kind | share early → late | mean adv, all-fail groups, late |
|---|---|---|
| invalid | .283 → .389 | −.0000 |
| ineffective (no-op) | .276 → .247 | −.0008 |
| information | .190 → .139 | +.0001 |
| genuine return | .117 → .088 | +.0010 |
| progress (h\* down) | .028 → .032 | +.0032 |
| other move | .107 → .105 | +.0003 |

- **The P10 hypothesis is rejected.** Valid moves are not penalised more than no-ops or invalid actions: every
  category is within ±.003. So the rising invalid-action rate is **not** explained by E6's credit. With a progress
  term this small, the most likely explanation is ordinary drift; C0 itself is noisy on this metric (D13).
- **E6's signal is not small compared with E3's.** Late mean |progress term|, from `fx:progress_abs_mean_by_kind`:

  | | all-fail groups | mixed groups | progress/outcome ratio |
  |---|---|---|---|
  | E6·C1 | .0026 | .0026 | .027 |
  | E3·C1 seed 0 | .0013 | .0026 | .019 |
  | E3·C1 Stage 2 s1 | .0018 | .0039 | .020 |

- **The difference is direction.** In all-fail groups the sign of the whole advantage is the sign of the progress
  term. E6 gives negative advantage to 45% of true-progress turns and positive advantage to 37% of backward turns;
  E3·C1 gives 25% and 6%. That raises the "mis-signed" rates mechanically compared with C0, which gives exactly 0
  there.
- **So, so far, rung 1 reproduces the main line's Stage 2 content result with a learned signal:** a dense potential
  of the same size as E3's, but pointing the wrong way about half the time, trains like C0. Single seed, and the
  valid_seen eval is still pending.

Result file: `results/babel_prm/credit_by_kind/p5_E6C1_s0.json`.

**Critic rungs:** both finished step 1 on L40 46 GB cards with the critic offloaded, ~26 min/step (gen ~7.5 min,
update_critic ~6.3, update_actor ~7.4). No OOM. verl's `perf/max_memory_reserved_gb` reads 57.6, which is not
physical per-card memory: E6·C1 reported 64.5 on a 48 GB A6000 and finished. At step 1 the critic is untrained, as
expected (explained variance −0.9 / −48; Turn-PPO `turn_ev_vs_outcome` −4.2). Expected finish ~23:00 ET on 12/2.

## P12 · 2026-12-02 · Rung 1 screened: online-refit E6·C1 trains like outcome-only GRPO

The resubmitted evals (11360401/2) completed at 10:54 ET. Exported with
`FX_RESULTS_DIR=results/babel_prm python -m analysis.export_pergame --prefix p5_` (sealed files refused);
compared by `python -m prm_track.screen` (`analysis/babel_prm/SCREEN.md`, `results/babel_prm/screen_summary.json`).

| p5_E6C1_s0, seed 0, 30 steps | valid_seen (140×4) | train-probe (128×2) |
|---|---|---|
| success | .148 | .148 |
| vs C0 | +.009 [−.027, +.045] | +.023 [−.016, +.062] |
| vs E3·C1 | −.014 [−.052, +.023] | +.031 [−.012, +.074] |
| vs GiGPO(1) | **−.057 [−.095, −.021]** | **−.055 [−.105, −.004]** |
| vs N7 (anti-loop only) | **−.277 [−.329, −.227]** | **−.234 [−.301, −.168]** |
| vs N4 / MVPO | **−.280 / −.304** | **−.270 / −.328** |
| vs E3~shuffle / E1~shuffle placebos | **+.041 / +.052** | — |

**Reading (single seed: intervals cover games, not seeds; never a result on its own):**
- **The plan's first question, whether online learning fixes E6's offline failure, gets a no** at this budget.
  Refitting the same ridge value every step on the policy's own data gives a potential the same size as E3's
  (P11). It is mis-signed about half the time, and the policy ends level with C0 on both splits.
- **It is not harmful.** It sits above both shuffled placebos, which were below C0 on this split. So a wrong-half
  learned signal behaves like noise the C1 bound keeps small, not like an anti-signal.
- **It is far below the free anti-loop penalty**, which is the bar plan Part C set.
- The dev curve (.125 / .125 / .172) and the in-vivo credit numbers (P10, P11) agree with this.

Still to come: rungs 2–3 (PPO, Turn-PPO), expected to finish ~23:00 ET on 12/2, with their evals queued behind them.

## P13 · 2026-12-02 · Cause of the P9 outage: Babel-wide NAS fault, not a rate limit

- Per Hanyu, relaying the Babel notice: one of Babel's NAS devices failed overnight and made NFS mounts hang on
  the login nodes. The NAS was rebooted.
- The outage hit every user, so the "Not allowed at this time" refusals (P9) were not a response to this track's
  monitoring traffic.
- The same fault fits the 09:31 eval failures on `babel-v5-20` (P10): jobs killed within seconds and no log file
  created, which is what happens when `/data` is not mounted.

## P14 · 2026-12-02 · Run configs, host and status scripts committed; Lane 0 correction sent to the main line

**Run configs.** The three runs' `fx/config.json` are now in `results/babel_prm/configs/` (`04_LOGGING.md`).
- `run_arm.sbatch` rewrites the file at every launch. So the critic runs record commit **8ed3bef**, their restart
  after the verl-agent fix (P7), not 35b7979, their first submission.
- The Turn-PPO code they run (`src/prm_track/turn_gae.py`) is identical at both commits.
- No secrets in the files.

**Scripts.**
- `src/prm_track/host_gpu.sbatch` is the repo copy of the GPU setup host that P1 pointed to in `~/fluxpo_setup/`.
  It runs `setup_babel.sh`.
- `src/prm_track/status.sh` prints one status line per run (queue state, steps, errors since the latest launch,
  `final_hf`, eval files). It runs inside any job through `srun --overlap`.
- First run, 12/2 ~13:15:
  - `p5_E6C1_s0` completed, 30/30, evals 560/256 lines (= 140×4 / 128×2);
  - `p5_PPO_s0` and `p5_TurnPPO_s0` at 9/30, no errors.

**Lane 0.** `shared/requests/2026-12-01_lane0_correction.md` (revised 12/2):
- This account's fair-share moved 0.76 → 0.26 → 0.69 within a day, with its own usage. B0's priority table was a
  snapshot.
- The main line's four pending wave-2 seeds were estimated by Slurm to start ~12/3 08:00 and to finish before the
  12/5 cut, so Lane 0 is not needed as things stand.
- B0's own re-check at 12/2 18:00 still applies. The default stays: not run.

## P15 · 2026-12-03 · Rungs 2–3 screened: turn-level PPO is the one rung above C0; the B5 gate is not met

**Runs.** Both completed 30/30 steps; their four step-30 evals completed by 03:41 ET on 12/3. `p5_TurnPPO_s0` was
preempted and relaunched four times (five launches); the last resumed from the step-20 checkpoint, so its
`fx_steps.jsonl` has one duplicated row (31 for 30 steps) and the dynamics extract keeps 30. `p5_PPO_s0` has the
two launches of the 12/2 `dp_critic.py` fix (P2) and no errors since. Processed by a requeueable batch job
(`~/fluxpo_setup/prm_post.sbatch`: `analysis.dynamics extract`, `analysis.export_pergame --prefix p5_`,
`prm_track.screen`, `prm_track.credit_by_kind`), committed from the Babel clone as `13236da`.

**Screen** (seed 0, 30 steps; game-paired bootstrap; `analysis/babel_prm/SCREEN.md`):

| valid_seen (140×4) | success | vs C0 | vs E3·C1 | vs GiGPO(1) | vs N7 anti-loop | vs E3~shuffle / E1~shuffle |
|---|---|---|---|---|---|---|
| E6·C1 (rung 1) | .148 | +.009 [−.027, +.045] | −.014 | **−.057** | **−.277** | **+.041 / +.052** |
| PPO (rung 2) | .166 | +.027 [−.007, +.062] | +.004 | **−.039 [−.077, −.002]** | **−.259** | **+.059 / +.070** |
| **Turn-PPO (rung 3)** | **.216** | **+.077 [+.037, +.118]** | **+.054 [+.016, +.093]** | +.011 [−.027, +.050] | **−.209 [−.255, −.161]** | **+.109 / +.120** |

Train-probe (128×2): PPO .164, +.039 [−.012, +.094] vs C0; Turn-PPO .168, +.043 [−.004, +.090] vs C0, +.051
[+.000, +.102] vs E3·C1.

**In-training dev** (128×1, T = .4) at steps 10/20/30: PPO .117 / .141 / .188 (dev score .165); Turn-PPO .086 /
.102 / .180 (dev score .141); C0 .094 / .117 / .172 (.144). **The dev score does not agree with valid_seen for
Turn-PPO** (below C0 there, +.077 here): one seed, and dev is a single attempt per game.

**Late training** (mean of the last 10 steps):

| | PPO | Turn-PPO | reference |
|---|---|---|---|
| critic explained variance | .007 | .052 | — |
| turn-level value at the start: success / fail episodes | — | .062 / .060 | — |
| mean \|advantage\| in all-fail groups (turn-level) | — | .019 | — |
| invalid-action rate | **.418** | .295 | C0 .193, E3·C1 .215 |
| revisit rate | .778 | .753 | C0 .750 |
| no-op rate | .473 | .401 | C0 .383 |
| policy entropy loss | 1932 | 1128 | E6·C1 1661 |

**Credit by kind of turn** (`results/babel_prm/credit_by_kind/`), mean advantage inside all-fail groups:
- PPO: every kind gets −.19 to −.21 early and −.25 late, progress turns included. The episode-level critic gives a
  failing group a uniform push, with no step singled out.
- Turn-PPO, early: progress turns **+.179** and other moves +.148, against −.07 to −.10 for invalid, inert,
  information and genuine-return turns. Late: every kind −.17 to −.18. The early separation is gone by the end.

**Reading (single seed: intervals cover games, not seeds; a screen, never a result on its own):**
- **Turn-level GAE is the only rung above outcome-only GRPO on valid_seen**, by +.077, also above E3·C1 (+.054)
  and level with GiGPO(1). Its train-probe gain points the same way but its interval reaches zero, and the
  in-training dev score disagrees. Suggestive, not established.
- **The gain is not explained by a good value function.** The critic explains about 5% of return variance and
  values success and failure starts the same (.062 vs .060). The one place its credit was directional is early
  training, when progress turns in all-fail groups got positive advantage. Whether that early window is what
  helped is a hypothesis this run cannot test.
- **PPO with verl-agent's episode-level critic is level with C0** (+.027), its critic explains nothing (.007), and
  its invalid-action rate climbs to .42, the highest of the track. This matches the prior stated in B5 (PPO below
  GRPO at 150 steps in the GiGPO paper).
- **All three rungs sit above both shuffle placebos and far below the anti-loop arms** (−.21 to −.30). The free
  penalty that does not learn anything remains the bar no learned value reached.
- **B5 gate: not met.** No track arm beats N7 with a positive lower bound (best: Turn-PPO, −.209), so per plan
  there are no seeds 1–3, no `PREREG_v2_prm.md` and no sealed eval. The track reports three single-seed screens.

**Next:** `PRM_TRACK_REPORT.md` and this track's section of the report by the 12/5 18:00 cut (plan B6), with the
ladder (T6) and these credit-by-kind tables. For the main line: turn-level PPO landing level with GiGPO(1) on
valid_seen is one sentence in the learned-signal discussion, labelled single-seed.
