#!/usr/bin/env bash
# GENERATED for the teammate track from src/train/run_arm.sbatch at commit 922c659. Three changes only:
#   1. entry module fluxpo_verl.main -> prm_track.main (main-line patches + the track's hooks),
#   2. default WandB project fluxpo-babel -> fluxpo-prm-track,
#   3. verl-agent's invalid-action penalty is settable (IAP=True IAP_COEF=0.1); off by default, as on the main
#      line. It only acts for coupling=native: fx couplings never read token_level_scores (prm_track/inv_penalty.py).
# Regenerate after main-line fixes to run_arm.sbatch:  bash src/prm_track/regen_scripts.sh
#SBATCH --job-name=fx_arm
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --signal=B:USR1@120
#SBATCH --output=/data/user_data/%u/fluxpo_work/logs/arm_%x_%j.out
# One job = one arm x seed (no arrays).  Resumable: checkpoints in $RUN/ckpt, trainer.resume_mode=auto.
# Required env: RUN_ID MODEL EST COUPLING [CKW="beta=0.25"] SEED STEPS NGPU [TP] [MICRO] [SAVE_FREQ] [TRAIN_N] [GROUP_N] [MAX_STEPS] [VAL_N] [TEST_FREQ]
set -o pipefail
U=$USER; W=/data/user_data/$U/fluxpo_work; SRC=/data/user_data/$U/FluxPO/src
RUN=$W/runs/$RUN_ID; mkdir -p $RUN/ckpt $RUN/fx $RUN/data
echo "[launch] $(date -Is) job=$SLURM_JOB_ID restart=${SLURM_RESTART_COUNT:-0} node=$(hostname) run=$RUN_ID" | tee -a $RUN/launches.log
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | tee -a $RUN/launches.log
python3 -c "import json,os,sys; ks='RUN_ID MODEL EST COUPLING CKW SEED STEPS NGPU ADV GIGPO_W MAXTOK DYN GPU_MEM VAL_N TEST_FREQ SAVE_FREQ ENV_NAME CONDA_ENV MAX_STEPS PROMPT_LEN FX_EXTRA AGG CLIP_LOW CLIP_HIGH IAP IAP_COEF'.split(); d={k:os.environ.get(k) for k in ks}; d['git']=sys.argv[1]; d['job']=os.environ.get('SLURM_JOB_ID'); json.dump(d,open(sys.argv[2],'w'),indent=1)" "$(git -C $SRC rev-parse HEAD 2>/dev/null)" $RUN/fx/config.json
source /data/user_data/$U/miniconda3/etc/profile.d/conda.sh && conda activate ${CONDA_ENV:-fluxpo}
export ALFWORLD_DATA=$W/alfworld_data HF_HOME=/data/user_data/$U/hf_home PYTHONPATH=$SRC:$PYTHONPATH
export VLLM_WORKER_MULTIPROC_METHOD=spawn VLLM_USE_V1=1 TOKENIZERS_PARALLELISM=false PYTHONUNBUFFERED=1
export RAY_worker_register_timeout_seconds=600 RAY_TMPDIR=/tmp/ray_$SLURM_JOB_ID
# D29/D37: a full node /tmp killed s5_N6 (fast_downward extracts libdownward.so into TMPDIR), but putting
# TMPDIR on /data (NFS) is WORSE: datasets' multiprocess workers rmtree their temp dirs and NFS leaves
# .nfsXXXX silly-rename entries behind, so the cleanup raises OSError Errno 39 "Directory not empty", which
# propagates as a fatal RayTaskError and kills the run. So: prefer node-LOCAL disk, and only fall back to
# /data if no local filesystem has room. Never make /data the first choice.
_fx_pick_tmp() {
  local d free
  for d in "/scratch/$USER" /scratch /tmp /var/tmp; do
    [ -d "$d" ] && [ -w "$d" ] || continue
    free=$(df -Pk "$d" 2>/dev/null | awk 'NR==2{print int($4/1048576)}')
    [ -n "$free" ] && [ "$free" -ge 20 ] && { echo "$d/fx_${SLURM_JOB_ID}"; return 0; }
  done
  echo "/data/user_data/$USER/fluxpo_work/tmp/job_$SLURM_JOB_ID"
}
export TMPDIR=${FX_TMPDIR:-$(_fx_pick_tmp)}
mkdir -p "$TMPDIR" && trap 'rm -rf "$TMPDIR" 2>/dev/null || true' EXIT
df -h "$TMPDIR" | tail -1 | sed 's/^/[launch] TMPDIR /'; echo "[launch] TMPDIR=$TMPDIR"
# WandB (D21): every run logs everything to project fluxpo-babel; run id = run name, so requeues resume the same run.
# Online if the node reaches api.wandb.ai, otherwise offline files under $RUN/wandb, synced later from a login node.
export WANDB_PROJECT=${WANDB_PROJECT:-fluxpo-prm-track} WANDB_RUN_ID=$(printf '%s' "$RUN_ID" | tr -c 'A-Za-z0-9_-' '_') \
       WANDB_RESUME=allow WANDB_DIR=$RUN WANDB_RUN_GROUP=${RUN_ID%%_*} WANDB_TAGS="${RUN_ID%%_*},gpu:$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1 | tr ' ,' '__')"
if curl -s -o /dev/null --max-time 15 https://api.wandb.ai/healthz; then export WANDB_MODE=online; else export WANDB_MODE=offline; fi
echo "[launch] wandb mode=$WANDB_MODE id=$WANDB_RUN_ID" | tee -a $RUN/launches.log
export NCCL_P2P_DISABLE=1  # DDP-init BROADCAST hung 30 min on some L40S pairs (D12)
# NOTE: never `ray stop --force` here: it kills every Ray instance of this user on the node (other arms' jobs).
TRAIN_N=${TRAIN_N:-16}; GROUP_N=${GROUP_N:-8}; VAL_N=${VAL_N:-64}
cd $W/verl-agent
python3 -m examples.data_preprocess.prepare --mode text --local_dir $RUN/data --train_data_size $TRAIN_N --val_data_size $VAL_N >/dev/null
GIGPO_ARGS=(); [ "${ADV:-grpo}" = "gigpo" ] && GIGPO_ARGS=(algorithm.gamma=0.95 algorithm.gigpo.step_advantage_w=${GIGPO_W:-1.0} algorithm.gigpo.mode=mean_std_norm)
CKW_ARGS=(); IFS=',' read -ra kv <<< "${CKW:-}"; for x in "${kv[@]}"; do [ -n "$x" ] && CKW_ARGS+=("+fx.coupling_kwargs.$x"); done
echo "[launch] t_pre_python=$(date +%s)" >> $RUN/launches.log
python3 -m prm_track.main \
  algorithm.adv_estimator=${ADV:-grpo} algorithm.use_kl_in_reward=False "${GIGPO_ARGS[@]}" \
  data.train_files=$RUN/data/text/train.parquet data.val_files=$RUN/data/text/test.parquet \
  data.train_batch_size=$TRAIN_N data.val_batch_size=$VAL_N \
  data.max_prompt_length=${PROMPT_LEN:-2048} data.max_response_length=512 data.filter_overlong_prompts=True \
  data.truncation=error data.return_raw_chat=True +data.seed=$SEED \
  actor_rollout_ref.model.path=$MODEL actor_rollout_ref.actor.optim.lr=${LR:-1e-6} \
  actor_rollout_ref.model.use_remove_padding=True actor_rollout_ref.model.enable_gradient_checkpointing=True \
  actor_rollout_ref.actor.ppo_mini_batch_size=${MINI:-256} actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu=${MICRO:-16} \
  actor_rollout_ref.actor.use_kl_loss=True actor_rollout_ref.actor.kl_loss_coef=0.01 actor_rollout_ref.actor.kl_loss_type=low_var_kl \
  actor_rollout_ref.actor.loss_agg_mode=${AGG:-seq-mean-token-sum-norm} \
  actor_rollout_ref.actor.clip_ratio_low=${CLIP_LOW:-0.2} actor_rollout_ref.actor.clip_ratio_high=${CLIP_HIGH:-0.2} \
  actor_rollout_ref.actor.use_dynamic_bsz=${DYN:-True} actor_rollout_ref.actor.ppo_max_token_len_per_gpu=${MAXTOK:-12288} \
  actor_rollout_ref.rollout.log_prob_use_dynamic_bsz=${DYN:-True} actor_rollout_ref.rollout.log_prob_max_token_len_per_gpu=${MAXTOK:-12288} \
  actor_rollout_ref.ref.log_prob_use_dynamic_bsz=${DYN:-True} actor_rollout_ref.ref.log_prob_max_token_len_per_gpu=${MAXTOK:-12288} \
  actor_rollout_ref.actor.fsdp_config.param_offload=${PARAM_OFF:-False} actor_rollout_ref.actor.fsdp_config.optimizer_offload=${OPT_OFF:-False} \
  actor_rollout_ref.actor.use_invalid_action_penalty=${IAP:-False} actor_rollout_ref.actor.invalid_action_penalty_coef=${IAP_COEF:-0.1} \
  actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu=${MICRO:-16} actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu=${MICRO:-16} \
  actor_rollout_ref.rollout.tensor_model_parallel_size=${TP:-1} actor_rollout_ref.rollout.name=vllm \
  actor_rollout_ref.rollout.gpu_memory_utilization=${GPU_MEM:-0.5} actor_rollout_ref.rollout.enable_chunked_prefill=False \
  actor_rollout_ref.rollout.enforce_eager=False actor_rollout_ref.rollout.free_cache_engine=False \
  actor_rollout_ref.rollout.val_kwargs.temperature=0.4 actor_rollout_ref.rollout.val_kwargs.do_sample=True \
  actor_rollout_ref.ref.fsdp_config.param_offload=True \
  env.env_name=${ENV_NAME:-alfworld/AlfredTWEnv} env.seed=$SEED env.max_steps=${MAX_STEPS:-50} env.rollout.n=$GROUP_N \
  env.resources_per_worker.num_cpus=${ENV_CPU:-0.1} \
  ray_init.num_cpus=${RAY_CPUS:-48} \
  trainer.critic_warmup=0 "trainer.logger=['console','wandb']" trainer.project_name=$WANDB_PROJECT trainer.experiment_name=$RUN_ID \
  trainer.n_gpus_per_node=$NGPU trainer.nnodes=1 trainer.val_before_train=${VAL_BEFORE:-False} \
  trainer.test_freq=${TEST_FREQ:-10} trainer.total_training_steps=$STEPS trainer.total_epochs=1000 \
  trainer.save_freq=${SAVE_FREQ:-5} trainer.default_local_dir=$RUN/ckpt trainer.resume_mode=auto \
  trainer.max_actor_ckpt_to_keep=1 trainer.rollout_data_dir=$RUN/rollouts \
  +fx.src_path=$SRC +fx.log_dir=$RUN/fx "+fx.estimator='$EST'" +fx.coupling=$COUPLING +fx.seed=$SEED +fx.val_split=dev \
  "${CKW_ARGS[@]}" ${FX_EXTRA:-} &
PID=$!
# Host-memory record for every run: cgroup total/anon/shmem/file (GB) and the largest processes, once a minute.
( CG=/sys/fs/cgroup$(sed -n 's/^0:://p' /proc/self/cgroup | sed 's#/batch.*\|/task_.*##'); [ -f $CG/memory.current ] || CG=$(dirname $CG)
  while sleep 60; do
    python3 - "$CG" "$(ps -u $USER -o rss=,comm= --sort=-rss | head -3 | awk '{printf "%s:%.1f ",$2,$1/1048576}')" <<'PY' >> $RUN/fx/mem.jsonl 2>/dev/null
import json,sys,time
cg,top=sys.argv[1:3]; g=1024**3
st=dict(l.split() for l in open(cg+"/memory.stat"))
print(json.dumps(dict(t=int(time.time()),job=__import__("os").environ.get("SLURM_JOB_ID"),cur=round(int(open(cg+"/memory.current").read())/g,2),
  **{k:round(int(st[k])/g,2) for k in("anon","shmem","file")},top=top.strip())))
PY
  done ) & MEMPID=$!
PREEMPTED=0
trap 'PREEMPTED=1; echo "[launch] USR1 (preempt warning) $(date -Is)" >> $RUN/launches.log; kill -TERM $PID' USR1
wait $PID; rc=$?
kill $MEMPID 2>/dev/null
echo "[launch] exit rc=$rc $(date -Is)" | tee -a $RUN/launches.log
# Crashes (bad node, transient NCCL/NVML) resume from the last checkpoint; bounded so a real bug cannot loop.
if [ "$rc" != "0" ] && [ "$PREEMPTED" = "0" ] && [ "${SLURM_RESTART_COUNT:-0}" -lt "${MAX_RETRY:-3}" ]; then
  echo "[launch] auto-requeue after rc=$rc on $(hostname)" | tee -a $RUN/launches.log
  scontrol requeue $SLURM_JOB_ID && exit 0
fi
if [ "$rc" = "0" ] && [ -f $RUN/ckpt/latest_checkpointed_iteration.txt ]; then
  LAST=$(cat $RUN/ckpt/latest_checkpointed_iteration.txt)
  if [ "$LAST" = "$STEPS" ]; then
    python3 scripts/model_merger.py merge --backend fsdp --local_dir $RUN/ckpt/global_step_$LAST/actor \
      --target_dir $RUN/final_hf >> $RUN/launches.log 2>&1 && echo "[launch] merged step $LAST -> final_hf" >> $RUN/launches.log \
      && [ "${KEEP_CKPT:-0}" = "0" ] && rm -rf $RUN/ckpt && echo "[launch] removed resume ckpt" >> $RUN/launches.log
  fi
fi
exit $rc
