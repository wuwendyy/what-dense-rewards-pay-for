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
