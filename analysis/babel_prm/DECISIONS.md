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
