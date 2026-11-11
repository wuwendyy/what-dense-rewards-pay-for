#!/usr/bin/env bash
# Frozen, endpoint-only ALFWorld OOD evaluation for the sampler-fixed seed-1
# LexiFlux comparison.  This file deliberately has no training mode.
#
# Do not run either arm until both update-50 endpoints exist.  Do not inspect
# the log or validation JSONL until both arms have written SEALED_COMPLETED.
set -euo pipefail

ROOT=/mnt/bn/themis/wyy/new_idea
SDAR=/mnt/bn/themis/yiyang/opd_exp/sdar
ENVDIR=$SDAR/sdarenv
COMPAT=/mnt/bn/themis/yiyang/gpu_run/openclaw/cuda129/compat
HARNESS=$ROOT/harness
SHADOW=$HARNESS/verl_shadow
PAIR=lexiflux_seed1_samplerfix_update50_20260728
MODEL=Qwen/Qwen2.5-3B-Instruct
NGPUS=8
RUN_SEED=1
TRAIN_N=16
# The raw valid_unseen directory has 255 ALFRED trajectory records, but the
# released TextWorld adapter filters unsupported/missing/unsolvable games and
# actually exposes 134.  fixed_eval_gamefiles assigns exactly one worker to
# each of those 134 gamefiles.
VAL_N=134
GROUP_N=8
GAMEFILE_MANIFEST_SHA256=f51bd929b4248a6cfd83fed3982ca87cc0f031bcb579a091d5fff6b6c77c11ec
FROZEN_SOURCES=(
  "d6cc09960673add75cc8bc27cd9ad0d1f50ca47a109ed33857e2b584ff1fa2ac harness/main_ppo_regret.py"
  "dd76d876a7e99731f20f9b6f29af271a43defb0023fe70803686f325c85024ee harness/agentic_evidence.py"
  "dc7ce7e3a4f42e88d2d4df444368be846898b192f0047a339ecd61cd8782a16c harness/agentic_regret_algo.py"
  "ec43fa86d766c999f5e2ac9f71c28507dc344c5727ebeae5ed607257241a588f harness/fixed_alfworld_eval.py"
  "947de0855ffc4c27c17d956ae60a3dc7cad70cdf4db007ff2971887226de16b7 harness/verl_shadow/agent_system/environments/env_package/alfworld/envs.py"
  "ba0b186a188a621675ded4c70db873f834767a2c7849e15827a8ed466aead3af harness/verl_shadow/agent_system/environments/env_manager.py"
  "8b92891a3236fdff9eecbd6d841ab3a694ecc3db4817fa1d58b9d6196d47a33a harness/verl_shadow/agent_system/multi_turn_rollout/rollout_loop.py"
  "07b4bde01f649a7348cc58ea4223d74fb820d35eb387afb40e6795ce482cdb97 harness/verl_shadow/agent_system/environments/env_package/alfworld/alfworld/agents/environment/alfred_tw_env.py"
)

CANDIDATE_RUN=agentic_alfworld_exactregret_progress_flux_global_complete_b025_q3i_full_n1018186_seed1_samplerfix_sequential_matched_pilot50_0728
CONTROL_RUN=agentic_alfworld_exactregret_progress_flux_global_complete_b0_q3i_full_n1018186_seed1_samplerfix_sequential_matched_pilot50_0728
CANDIDATE_CKPT=$ROOT/runs/$CANDIDATE_RUN/checkpoints/global_step_50
CONTROL_CKPT=$ROOT/runs/$CONTROL_RUN/checkpoints/global_step_50

usage() {
    echo "usage: SEALED_ACK=RUN_BOTH_ENDPOINTS_WITHOUT_READING_RESULTS $0 {candidate|control} CHECKPOINT_GLOBAL_STEP_50" >&2
    exit 64
}

[[ $# -eq 2 ]] || usage
ARM=$1
SUPPLIED_CKPT=$2
[[ "${SEALED_ACK:-}" == RUN_BOTH_ENDPOINTS_WITHOUT_READING_RESULTS ]] || {
    echo "REFUSE: sealed acknowledgement missing" >&2
    usage
}

case "$ARM" in
    candidate)
        EXPECTED_RUN=$CANDIDATE_RUN
        REGRET_BETA=0.25
        ;;
    control)
        EXPECTED_RUN=$CONTROL_RUN
        REGRET_BETA=0
        ;;
    *)
        usage
        ;;
esac

for frozen_source in "${FROZEN_SOURCES[@]}"; do
    expected_sha=${frozen_source%% *}
    relative_path=${frozen_source#* }
    actual_sha=$(sha256sum "$ROOT/$relative_path" | cut -d' ' -f1)
    [[ "$actual_sha" == "$expected_sha" ]] || {
        echo "REFUSE: frozen evaluation source changed: $relative_path" >&2
        echo "expected=$expected_sha actual=$actual_sha" >&2
        exit 73
    }
done

for paired_endpoint in "$CANDIDATE_CKPT" "$CONTROL_CKPT"; do
    [[ -d "$paired_endpoint" ]] || {
        echo "REFUSE: both frozen endpoints must exist before either sealed run" >&2
        echo "missing=$paired_endpoint" >&2
        exit 65
    }
done
EXPECTED_CKPT=$ROOT/runs/$EXPECTED_RUN/checkpoints/global_step_50
[[ -d "$EXPECTED_CKPT" ]] || {
    echo "REFUSE: frozen endpoint does not exist: $EXPECTED_CKPT" >&2
    exit 66
}
CKPT=$(realpath -e "$SUPPLIED_CKPT")
EXPECTED_CKPT=$(realpath -e "$EXPECTED_CKPT")
[[ "$CKPT" == "$EXPECTED_CKPT" ]] || {
    echo "REFUSE: checkpoint is not the preregistered $ARM endpoint" >&2
    echo "expected=$EXPECTED_CKPT" >&2
    echo "supplied=$CKPT" >&2
    exit 67
}
[[ "$(basename "$CKPT")" == global_step_50 ]] || {
    echo "REFUSE: endpoint must be global_step_50" >&2
    exit 68
}
[[ -f "$CKPT/data.pt" ]] || {
    echo "REFUSE: checkpoint dataloader state missing" >&2
    exit 69
}
for rank in $(seq 0 7); do
    [[ -f "$CKPT/actor/model_world_size_8_rank_${rank}.pt" ]] || {
        echo "REFUSE: actor rank $rank missing" >&2
        exit 70
    }
done

OUTROOT=$ROOT/runs/sealed_eval/$PAIR
WORKDIR=$OUTROOT/$ARM
if ! mkdir -p "$OUTROOT" || ! mkdir "$WORKDIR"; then
    echo "REFUSE: sealed arm directory already exists: $WORKDIR" >&2
    exit 71
fi
DATADIR=$WORKDIR/data
VALIDATION_DIR=$WORKDIR/validation_DO_NOT_READ_UNTIL_PAIR_COMPLETE
mkdir -p "$DATADIR" "$VALIDATION_DIR"
LOG=$WORKDIR/run_DO_NOT_READ_UNTIL_PAIR_COMPLETE.log
exec >"$LOG" 2>&1

echo "SEALED_EVAL_START arm=$ARM pair=$PAIR utc=$(date -u +%FT%TZ)"
echo "checkpoint=$CKPT"
echo "checkpoint_step=50 model=$MODEL seed=$RUN_SEED val_n=$VAL_N"
echo "eval_dataset=eval_out_of_distribution deterministic=true max_steps=50"
echo "script_sha256=$(sha256sum "$0" | cut -d' ' -f1)"
printf '%s\n' "${FROZEN_SOURCES[@]}" >"$WORKDIR/frozen_source_sha256.txt"
find "$CKPT/actor" -maxdepth 1 -type f -name 'model_world_size_8_rank_*.pt' \
    -print0 | sort -z | xargs -0 sha256sum >"$WORKDIR/actor_model_sha256.txt"

source "$ENVDIR/bin/activate"
export LD_LIBRARY_PATH="$ENVDIR/lib/python3.12/site-packages/nvidia/cudnn/lib:$COMPAT:${LD_LIBRARY_PATH:-}"
export HF_HOME=${HF_HOME:-/mnt/bn/themis/cache}
export ALFWORLD_DATA=$SDAR/data/alfworld
export PYTHONUNBUFFERED=1
export VLLM_USE_V1=1
export VLLM_WORKER_MULTIPROC_METHOD=spawn
export TOKENIZERS_PARALLELISM=false
export RAY_worker_register_timeout_seconds=600
export WANDB_MODE=offline
export PYTHONPATH="$SHADOW:$HARNESS:$SDAR:${PYTHONPATH:-}"
export SDAR_HOME=$SDAR
export REGRET_EVIDENCE_ENABLED=1
export REGRET_GLOBAL_TOKEN_MEAN=1
export REGRET_VARIANT=progress_flux_global_complete
export REGRET_BETA
export REGRET_PLANNER_TIMEOUT_S=5
export ALFWORLD_FIXED_EVAL_MANIFEST_SHA256=$GAMEFILE_MANIFEST_SHA256

cd "$SDAR"

# The train parquet is never consumed by val_only, but must match the original
# 16-example/seed-1 loader so restoring data.pt cannot introduce a mismatch.
python3 -m examples.data_preprocess.prepare \
    --mode text --local_dir "$DATADIR" \
    --train_data_size "$TRAIN_N" --val_data_size "$VAL_N"

python3 "$HARNESS/main_ppo_regret.py" \
    hydra.run.dir="$WORKDIR/hydra" \
    algorithm.adv_estimator=grpo \
    algorithm.norm_adv_by_std_in_grpo=False \
    algorithm.use_kl_in_reward=False \
    +data.seed="$RUN_SEED" \
    data.train_files="$DATADIR/text/train.parquet" \
    data.val_files="$DATADIR/text/test.parquet" \
    data.train_batch_size="$TRAIN_N" \
    data.val_batch_size="$VAL_N" \
    data.max_prompt_length=2048 \
    data.max_response_length=512 \
    data.filter_overlong_prompts=True \
    data.truncation=error \
    data.return_raw_chat=True \
    actor_rollout_ref.model.path="$MODEL" \
    actor_rollout_ref.model.use_remove_padding=True \
    actor_rollout_ref.model.enable_gradient_checkpointing=True \
    actor_rollout_ref.actor.optim.lr=1e-6 \
    actor_rollout_ref.actor.ppo_mini_batch_size=256 \
    actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu=32 \
    actor_rollout_ref.actor.use_dynamic_bsz=False \
    actor_rollout_ref.actor.loss_agg_mode=token-mean \
    actor_rollout_ref.actor.use_kl_loss=True \
    actor_rollout_ref.actor.kl_loss_coef=0.01 \
    actor_rollout_ref.actor.kl_loss_type=low_var_kl \
    actor_rollout_ref.actor.fsdp_config.param_offload=False \
    actor_rollout_ref.actor.fsdp_config.optimizer_offload=False \
    actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu=32 \
    actor_rollout_ref.rollout.tensor_model_parallel_size=2 \
    actor_rollout_ref.rollout.name=vllm \
    actor_rollout_ref.rollout.gpu_memory_utilization=0.6 \
    actor_rollout_ref.rollout.enable_chunked_prefill=False \
    actor_rollout_ref.rollout.enforce_eager=False \
    actor_rollout_ref.rollout.free_cache_engine=False \
    actor_rollout_ref.rollout.val_kwargs.n=1 \
    actor_rollout_ref.rollout.val_kwargs.temperature=0.0 \
    actor_rollout_ref.rollout.val_kwargs.top_k=-1 \
    actor_rollout_ref.rollout.val_kwargs.top_p=1.0 \
    actor_rollout_ref.rollout.val_kwargs.do_sample=False \
    actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu=32 \
    actor_rollout_ref.ref.fsdp_config.param_offload=True \
    +actor_rollout_ref.ref.loss_agg_mode=token-mean \
    +actor_rollout_ref.ref.use_dynamic_bsz=False \
    actor_rollout_ref.actor.use_invalid_action_penalty=True \
    actor_rollout_ref.actor.invalid_action_penalty_coef=0.1 \
    env.env_name=alfworld/AlfredTWEnv \
    env.seed="$RUN_SEED" \
    env.max_steps=50 \
    env.rollout.n="$GROUP_N" \
    env.resources_per_worker.num_cpus=0.1 \
    +env.alfworld.exact_regret=True \
    +env.alfworld.fixed_eval_gamefiles=True \
    env.alfworld.eval_dataset=eval_out_of_distribution \
    trainer.critic_warmup=0 \
    trainer.logger=['console'] \
    trainer.project_name=wyy-agentic-sealed \
    trainer.experiment_name="${PAIR}_${ARM}" \
    trainer.n_gpus_per_node="$NGPUS" \
    trainer.nnodes=1 \
    trainer.ray_wait_register_center_timeout=600 \
    trainer.validation_data_dir="$VALIDATION_DIR" \
    trainer.rollout_data_dir=null \
    trainer.default_local_dir="$WORKDIR/checkpoints_unused" \
    trainer.save_freq=-1 \
    trainer.test_freq=-1 \
    trainer.total_epochs=1 \
    trainer.resume_mode=resume_path \
    trainer.resume_from_path="$CKPT" \
    trainer.del_local_ckpt_after_load=False \
    trainer.val_before_train=True \
    trainer.val_only=True

validation_files=("$VALIDATION_DIR"/50_*.jsonl)
[[ -e "${validation_files[0]}" ]] || {
    echo "REFUSE_COMPLETE: no validation evidence emitted" >&2
    exit 72
}
python3 - "$VALIDATION_DIR" "$VAL_N" "$GAMEFILE_MANIFEST_SHA256" <<'PY'
import hashlib
import json
import sys
from pathlib import Path

validation_dir = Path(sys.argv[1])
expected_count = int(sys.argv[2])
expected_sha256 = sys.argv[3]
trajectories = {}
for path in sorted(validation_dir.glob("50_*.jsonl")):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            trajectory = str(row["audit_trajectory_uid"])
            gamefile = row.get("audit_gamefile")
            if not gamefile:
                raise SystemExit(
                    "REFUSE_COMPLETE: audit_gamefile is absent"
                )
            prior = trajectories.setdefault(trajectory, str(gamefile))
            if prior != str(gamefile):
                raise SystemExit(
                    "REFUSE_COMPLETE: trajectory changed gamefile"
                )

gamefiles = sorted(trajectories.values())
if len(trajectories) != expected_count:
    raise SystemExit(
        "REFUSE_COMPLETE: trajectory count "
        f"{len(trajectories)} != {expected_count}"
    )
if len(set(gamefiles)) != expected_count:
    raise SystemExit(
        "REFUSE_COMPLETE: evaluation did not cover each game exactly once"
    )
payload = "".join(f"{path}\n" for path in gamefiles).encode("utf-8")
actual_sha256 = hashlib.sha256(payload).hexdigest()
if actual_sha256 != expected_sha256:
    raise SystemExit(
        "REFUSE_COMPLETE: gamefile manifest hash "
        f"{actual_sha256} != {expected_sha256}"
    )
(validation_dir.parent / "gamefile_manifest_sha256.txt").write_text(
    f"{actual_sha256}  valid_unseen_textworld_134_sorted_gamefiles\n",
    encoding="utf-8",
)
PY
{
    echo "arm=$ARM"
    echo "pair=$PAIR"
    echo "checkpoint=$CKPT"
    echo "checkpoint_step=50"
    echo "gamefiles=$VAL_N"
    echo "gamefile_manifest_sha256=$GAMEFILE_MANIFEST_SHA256"
    echo "script_sha256=$(sha256sum "$0" | cut -d' ' -f1)"
    echo "completed_utc=$(date -u +%FT%TZ)"
    echo "results_sealed_until_both_markers_exist=true"
} >"$WORKDIR/SEALED_COMPLETED"
echo "SEALED_EVAL_COMPLETE arm=$ARM utc=$(date -u +%FT%TZ)"
