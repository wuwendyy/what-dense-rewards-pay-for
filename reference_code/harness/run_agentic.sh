#!/usr/bin/env bash
# AGENTIC RL runner -- AlfWorld / WebShop / Sokoban / Search via the sdar (verl-agent) repo.
#
# PROVENANCE, and why v1 of this file was thrown away:
#   This is a copy of `opd_exp/sdar/_run/run_sdar_alfworld.sh` -- the script that actually produced
#   FOUR finished 150-step AlfWorld runs in this workspace (wandb project `sdar-alfworld`,
#   2026-06-12..19; representative run val/success_rate 0.2031 -> 0.6953 in 13.77h on Qwen2.5-3B).
#   My own launcher, written from scratch on 07-21, failed 7 times.  Every one of its failures is
#   covered by an infra line that was already in this proven script:
#       VLLM_WORKER_MULTIPROC_METHOD=spawn      (env subprocesses must not fork after CUDA init)
#       VLLM_USE_V1=1
#       LD_LIBRARY_PATH -> sdarenv cudnn + cuda-compat
#       HF_HOME pointing at the shared cache that actually holds the model
#       ALFWORLD_DATA=$REPO/data/alfworld       (2.3 GB / 7080 games ALREADY on NAS -- I re-downloaded
#                                                the identical tree before finding this. Deleted.)
#       RAY_worker_register_timeout_seconds=600 + trainer.ray_wait_register_center_timeout=600
#   Note also: this proven script runs num_cpus_per_env_worker=0.1 and does NOT OOM, so my earlier
#   "0.1 spawns 786 workers and eats the RAM" diagnosis was wrong too.  Config is kept verbatim.
#
# THE ONLY DELIBERATE CHANGES vs the proven script:
#   1. hydra.run.dir + --local_dir moved under wyy/  -- yiyang/ is over its file quota (EDQUOT) now,
#      it was not in June, so the original would die writing outputs/.
#   2. ADV selects the advantage estimator (grpo | gigpo | gspo | rloo), so the same infra serves the
#      whole comparison matrix.  GiGPO (arXiv 2505.10978, NeurIPS 2025) is the published AlfWorld
#      method; grpo is its paper's own baseline.
set -uo pipefail

ROOT=/mnt/bn/themis/yiyang
REPO=$ROOT/opd_exp/sdar
ENVDIR=$REPO/sdarenv
COMPAT=$ROOT/gpu_run/openclaw/cuda129/compat
HARNESS=/mnt/bn/themis/wyy/new_idea/harness
SHADOW=$HARNESS/verl_shadow

ADV=${ADV:-gigpo}
ENVNAME=${ENVNAME:-alfworld/AlfredTWEnv}
MODEL=${AGENT_MODEL:-Qwen/Qwen2.5-3B-Instruct}
NGPUS=${NGPUS:-8}
TAG=${TAG:-agentic_${ADV}}
RUN_SEED=${RUN_SEED:-0}
ROLLOUT_REQUEST_SEED=${ROLLOUT_REQUEST_SEED:-}

LOGDIR=/mnt/bn/themis/wyy/new_idea/logs
mkdir -p "$LOGDIR"
LOG=$LOGDIR/${TAG}_$(date -u +%m%d_%H%M%S).log
exec >> "$LOG" 2>&1
echo "=== $TAG | adv=$ADV env=$ENVNAME model=$MODEL ngpus=$NGPUS seed=$RUN_SEED host=$(hostname) $(date -u) ==="

source "$ENVDIR/bin/activate" || { echo "REFUSE: no sdarenv"; exit 1; }
export LD_LIBRARY_PATH="$ENVDIR/lib/python3.12/site-packages/nvidia/cudnn/lib:$COMPAT:${LD_LIBRARY_PATH:-}"
export HF_HOME=${HF_HOME:-/mnt/bn/themis/cache}      # where Qwen2.5-3B-Instruct is actually cached
export ALFWORLD_DATA=$REPO/data/alfworld
export PYTHONUNBUFFERED=1
export VLLM_USE_V1=${VLLM_USE_V1:-1}
export VLLM_WORKER_MULTIPROC_METHOD=spawn
export TOKENIZERS_PARALLELISM=false
export RAY_worker_register_timeout_seconds=${RAY_worker_register_timeout_seconds:-600}
[ -f "$ROOT/gpu_run/.wandb_key" ] && export WANDB_API_KEY="$(cat "$ROOT/gpu_run/.wandb_key")"
export WANDB_MODE=${WANDB_MODE:-offline}

ENTRY=(python3 -m verl.trainer.main_ppo)
EXACT_REGRET_ARGS=()
GLOBAL_TOKEN_MEAN_REF_ARGS=()
ROLLOUT_SEED_ARGS=()
if [ "${EXACT_REGRET:-0}" = "1" ]; then
    export PYTHONPATH="$SHADOW:$HARNESS:$REPO:${PYTHONPATH:-}"
    export SDAR_HOME="$REPO"
    ENTRY=(python3 "$HARNESS/main_ppo_regret.py")
    EXACT_REGRET_ARGS=(
        +env.alfworld.exact_regret=True
        algorithm.norm_adv_by_std_in_grpo=False
    )
    echo "[run_agentic] exact-regret overlay variant=${REGRET_VARIANT:-rank_safe} beta=${REGRET_BETA:-0.25} planner_timeout_s=${REGRET_PLANNER_TIMEOUT_S:-5}"
fi
if [ "${REGRET_GLOBAL_TOKEN_MEAN:-0}" = "1" ]; then
    # DataParallelPPOActor also wraps the optimizer-free reference policy.
    # The shared SDAR tree is currently quota-locked, so provide the two
    # actor-only fields that its constructor validates.  Reference inference
    # never executes update_policy; the corrected denominator remains active
    # only on the optimizer-bearing actor.
    GLOBAL_TOKEN_MEAN_REF_ARGS=(
        +actor_rollout_ref.ref.loss_agg_mode=token-mean
        +actor_rollout_ref.ref.use_dynamic_bsz=False
    )
    echo "[run_agentic] reference-constructor compatibility for global token mean enabled"
fi
if [ -n "$ROLLOUT_REQUEST_SEED" ]; then
    # This is intentionally opt-in.  Passing RUN_SEED here makes vLLM copy
    # the same SamplingParams(seed=...) into every repeated request, which
    # clones the nominal GRPO rollout group for identical prompts.  The
    # default leaves SamplingParams.seed unset while vLLM's engine keeps its
    # own reproducible RNG stream.
    ROLLOUT_SEED_ARGS=(
        +actor_rollout_ref.rollout.seed="$ROLLOUT_REQUEST_SEED"
    )
    echo "[run_agentic] per-request rollout seed opt-in=$ROLLOUT_REQUEST_SEED"
else
    echo "[run_agentic] per-request rollout seed unset; engine RNG stream only"
fi

# SMOKE=1 -> validate the pipeline in ~1h instead of ~14h: no opening 128-game val, one epoch.
if [ "${SMOKE:-0}" = "1" ]; then VAL_BEFORE=False; TOTAL_EPOCHS=2; TEST_FREQ=999999
else VAL_BEFORE=${VAL_BEFORE:-True}; TOTAL_EPOCHS=${TOTAL_EPOCHS:-150}; TEST_FREQ=${TEST_FREQ:-5}; fi

WORKDIR=/mnt/bn/themis/wyy/new_idea/runs/$TAG
DATADIR=$WORKDIR/data
mkdir -p "$DATADIR" || exit 1

# The old reproductions deliberately saved nothing and therefore support only
# aggregate-log claims.  Retain auditable behavior for full exact-regret arms:
# raw train/validation generations plus two recent actor checkpoints.  Keep
# smoke tests and every non-regret run byte-for-byte compatible with the
# established launcher.
EVIDENCE_ARGS=(trainer.save_freq=-1)
export REGRET_EVIDENCE_ENABLED=0
if [ "${EXACT_REGRET:-0}" = "1" ] && \
   { [ "${SMOKE:-0}" != "1" ] || [ "${EVIDENCE_SMOKE:-0}" = "1" ]; }; then
    export REGRET_EVIDENCE_ENABLED=1
    mkdir -p "$WORKDIR/rollouts" "$WORKDIR/validation" || exit 1
    EVIDENCE_ARGS=(
        trainer.rollout_data_dir="$WORKDIR/rollouts"
        trainer.validation_data_dir="$WORKDIR/validation"
    )
    if [ "${SMOKE:-0}" != "1" ]; then
        mkdir -p "$WORKDIR/checkpoints" || exit 1
        EVIDENCE_ARGS+=(
            trainer.default_local_dir="$WORKDIR/checkpoints"
            trainer.save_freq="${SAVE_FREQ:-50}"
            trainer.max_actor_ckpt_to_keep="${MAX_ACTOR_CKPTS:-2}"
        )
        echo "[run_agentic] evidence retention: train+validation turns, state hashes, save_freq=${SAVE_FREQ:-50}, actor_ckpts<=${MAX_ACTOR_CKPTS:-2}"
    else
        EVIDENCE_ARGS+=(trainer.save_freq=-1)
        echo "[run_agentic] evidence smoke: train+validation turns and state hashes; checkpoints disabled"
    fi
fi

cd "$REPO" || exit 1
echo "[run_agentic] $(python -c 'import torch,vllm;print("torch",torch.__version__,"vllm",vllm.__version__)' 2>/dev/null)"
echo "[run_agentic] ALFWORLD_DATA=$ALFWORLD_DATA ($(du -sh "$ALFWORLD_DATA" 2>/dev/null | cut -f1)) workdir=$WORKDIR"

train_data_size=${TRAIN_N:-16}
val_data_size=${VAL_N:-128}
group_size=${GROUP_N:-8}
num_cpus_per_env_worker=0.1          # verbatim from the proven script; it does NOT OOM

python3 -m examples.data_preprocess.prepare --mode 'text' --local_dir "$DATADIR" \
    --train_data_size $train_data_size --val_data_size $val_data_size || { echo "data prep FAILED"; exit 5; }

GIGPO_ARGS=()
if [ "$ADV" = "gigpo" ] || [ "$ADV" = "gigpo_dynamic" ]; then
    GIGPO_ARGS=( algorithm.gamma=0.95 algorithm.gigpo.step_advantage_w=1.0
                 algorithm.gigpo.mode=mean_std_norm )
fi

"${ENTRY[@]}" \
    hydra.run.dir="$WORKDIR/hydra" \
    algorithm.adv_estimator=$ADV \
    +data.seed=$RUN_SEED \
    data.train_files=$DATADIR/text/train.parquet \
    data.val_files=$DATADIR/text/test.parquet \
    data.train_batch_size=$train_data_size \
    data.val_batch_size=$val_data_size \
    data.max_prompt_length=2048 \
    data.max_response_length=512 \
    data.filter_overlong_prompts=True \
    data.truncation='error' \
    data.return_raw_chat=True \
    actor_rollout_ref.model.path=$MODEL \
    actor_rollout_ref.actor.optim.lr=1e-6 \
    actor_rollout_ref.model.use_remove_padding=True \
    actor_rollout_ref.actor.ppo_mini_batch_size=256 \
    actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu=${MICRO:-32} \
    actor_rollout_ref.actor.use_kl_loss=True \
    actor_rollout_ref.actor.kl_loss_coef=0.01 \
    actor_rollout_ref.actor.kl_loss_type=low_var_kl \
    actor_rollout_ref.model.enable_gradient_checkpointing=True \
    actor_rollout_ref.actor.fsdp_config.param_offload=${PARAM_OFFLOAD:-False} \
    actor_rollout_ref.actor.fsdp_config.optimizer_offload=${OPT_OFFLOAD:-False} \
    actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu=${MICRO:-32} \
    "${ROLLOUT_SEED_ARGS[@]}" \
    actor_rollout_ref.rollout.tensor_model_parallel_size=${TP:-2} \
    actor_rollout_ref.rollout.name=vllm \
    actor_rollout_ref.rollout.gpu_memory_utilization=${GPU_MEM:-0.6} \
    actor_rollout_ref.rollout.enable_chunked_prefill=False \
    actor_rollout_ref.rollout.enforce_eager=False \
    actor_rollout_ref.rollout.free_cache_engine=False \
    actor_rollout_ref.rollout.val_kwargs.temperature=0.4 \
    actor_rollout_ref.rollout.val_kwargs.do_sample=True \
    actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu=${MICRO:-32} \
    actor_rollout_ref.ref.fsdp_config.param_offload=True \
    actor_rollout_ref.actor.use_invalid_action_penalty=True \
    actor_rollout_ref.actor.invalid_action_penalty_coef=0.1 \
    algorithm.use_kl_in_reward=False \
    "${EXACT_REGRET_ARGS[@]}" \
    "${GLOBAL_TOKEN_MEAN_REF_ARGS[@]}" \
    "${GIGPO_ARGS[@]}" \
    env.env_name=$ENVNAME \
    env.seed=$RUN_SEED \
    env.max_steps=${MAX_STEPS:-50} \
    env.rollout.n=$group_size \
    env.resources_per_worker.num_cpus=$num_cpus_per_env_worker \
    trainer.critic_warmup=0 \
    trainer.logger=['console'] \
    trainer.project_name='wyy-agentic' \
    trainer.experiment_name=$TAG \
    trainer.n_gpus_per_node=$NGPUS \
    trainer.ray_wait_register_center_timeout=600 \
    trainer.nnodes=1 \
    "${EVIDENCE_ARGS[@]}" \
    trainer.test_freq=$TEST_FREQ \
    trainer.total_epochs=$TOTAL_EPOCHS \
    trainer.val_before_train=$VAL_BEFORE
entry_rc=$?

echo "=== $TAG DONE rc=$entry_rc $(date -u) ==="
exit "$entry_rc"
