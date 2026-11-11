# LexiFlux corrected-turn seed-1：sampler-seed 技术失效审计

发现时间：2026-07-27 17:34 UTC。  
判决时间：2026-07-27 17:42 UTC。

## 判决

当前 seed-1 formal **不能作为 LexiFlux vs corrected-turn 的独立 training-seed
证据**。`RUN_SEED=1` 同时写入 vLLM `SamplingParams(seed=1)`；同一 prompt
复制出的 8 个 nominal rollouts 因而逐 turn 生成完全相同的 action。corrected-turn
连续两个 update 的 process advantage、total advantage 与 returns 全为精确 0。

这不是 corrected-turn credit 较弱，而是 rollout group 没有 stochastic support。
LexiFlux global arm仍有非零 update，是因为它能从单条复制 trajectory 内的
state-potential change 直接产生过程 credit；所以两臂 endpoint 的任何差异都会把
“可在 homogeneous clone 上制造 process gradient”与真正算法效果混在一起。

现有进程未被停止；但 seed-2 replication gate 已加入 action-diversity fail-closed
检查，不能由这个无效 endpoint 自动授权下一轮。

## 1. 直接证据

### 1.1 Sampling config

formal override 同时包含：

```text
data.seed=1
actor_rollout_ref.rollout.seed=1
env.seed=1
env.rollout.n=8
actor_rollout_ref.rollout.n=1
```

runtime 明确打印：

```text
SamplingParams(
  n=1,
  temperature=1.0,
  top_p=1,
  seed=1
)
```

本地 vLLM rollout wrapper 会把 config 中所有 `SamplingParams` 支持的字段原样复制
进去；环境侧先把一个 prompt interleave-repeat 8 次，再分别调用同一个 sampling
parameter。固定 per-request seed 因此让相同 prompt 的输出相同。

### 1.2 实际 group diversity

以 training step 1 的 `(prompt_uid, turn)` peer group 为单位：

| run | peer groups | action-diverse groups | diverse rate | mixed-outcome prompts |
|---|---:|---:|---:|---:|
| seed-0 LexiFlux formal（无 SamplingParams seed） | 800 | 800 | 1.000 | 10 / 16 |
| seed-0 matched beta0（无 SamplingParams seed） | 800 | 800 | 1.000 | 10 / 16 |
| seed-1 LexiFlux formal | 686 | 0 | 0.000 | 0 / 16 |
| seed-1 corrected-turn formal | 686 | 0 | 0.000 | 0 / 16 |

因此 seed-0 endpoint 没有这个特定问题；问题由新加的 vLLM seed plumbing 引入。

### 1.3 Advantage diagnostics

corrected-turn：

| update | external peer coverage | peer strata | process nonzero rate | advantage range | return mean | actor grad norm |
|---|---:|---:|---:|---:|---:|---:|
| 1 | `.8867` | 686 | `0` | `[0,0]` | `0` | `.024` |
| 2 | `.8050` | 787 | `0` | `[0,0]` | `0` | `.023` |

peer coverage 很高却没有任何 process variance，排除了“没有 peer”解释。逐 JSONL
复核显示，所有 peer stratum 内 `output` 与 `raw_quality` 都相同。

LexiFlux global 在相同 clone data 上 update 1/2 的 advantage range 分别为
`[-.247,.250]`、`[-.250,.250]`，grad norm `.194/.188`。这来自 global
loss-conservative flux，不是 group-relative outcome signal；两个 update 的
`mixed_prompt_groups=0`，所以普通 outcome GRPO 部分同样没有可识别 variation。

## 2. 为什么 smoke 与旧 gate 没拦住

旧 smoke 检查了：

- seed marker；
- corrected global-token actor measure；
- artifact/schema/copy/missingness；
- paired initial validation。

这些都不检查 policy samples 是否在 rollout group 内有差异。旧 evidence gate 只要求
`external_peer_coverage`，但 cloned trajectories 仍有不同 `trajectory_uid`，所以
coverage 可以接近 1，同时 estimator value 精确相同。

这是 protocol gate 缺失，不应解释成论文算法失败。

## 3. 修复与未来最小 gate

未来 matched replication 必须：

1. 保留 `data.seed` 与 `env.seed`，不要把同一个 seed 放进每个 request 的
   `SamplingParams.seed`；
2. 若需要可复现的 rollout RNG，只允许使用 engine-level stream seed 或
   `(base_seed, request_id)` 派生的不同 request seed；
3. formal 前用 step-1 smoke 强制：

```text
prompt-turn peer groups > 0
action-diverse peer groups > 0
process nonzero rate > 0        # 对需要 peer variation 的 arm
至少一个 mixed-outcome prompt  # 对 GRPO outcome baseline
```

4. matched 两臂还应报告相同 initial prompt、相同 group size、但不能要求相同 sampled
   action；否则会重新把随机支持冻死。

已实现的 seed-2 gate 会直接读取 seed-1 step-1 rollout，并在
`action_diverse_prompt_turn_peer_groups==0` 时 fail closed。相关 6 个单元测试通过；
seed-0 对照得到 `800/800`，当前 seed-1 两臂均为 `0/686`。

## 4. 对算法结论的影响

- seed-0 LexiFlux real/shuffle/beta0/legacy-turn 结果仍可保留；它们的 runtime
  SamplingParams 没有固定 seed，组内采样确实多样。
- seed-1 initial validation 的 exact pairing 仍是 collector/evaluator 技术证据，
  但不能证明 training comparison 有效。
- seed-1 后续曲线只能标为 **invalid due to cloned rollout support**，不能合并到
  multi-seed success estimate，也不能用来启动 seed 2。
- corrected-turn 本身尚未被这次 formal 否证；需要修正 sampler 后再判断。

