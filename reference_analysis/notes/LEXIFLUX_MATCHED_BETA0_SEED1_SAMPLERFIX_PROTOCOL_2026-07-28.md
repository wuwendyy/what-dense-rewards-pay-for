# LexiFlux vs matched outcome-only seed-1 sampler-fix protocol

冻结时间：2026-07-28 10:10 UTC；早于本协议任何新 rollout。

## 背景和研究问题

长程 agent 的 terminal reward 很稀疏，标准 GRPO 在同一 prompt 的 rollout 全失败
时给出零 outcome advantage；直接加 turn reward 又可能奖励兜圈、长度、格式或
judge proxy。LexiFlux 只加入一个受约束的 exact-state potential flux：

```text
A = A_outcome + beta * p, beta = .25
```

`p` 被缩放到 `[-1,1]`，所以 sampled success/failure 的 advantage 排序至少保留
`1-2*beta=.5` 的间隔；完整 state cycle 在 actor 实际使用的 synchronized
global-optimizer-mini token measure 下，process scalar circulation 为 0；任何
一 turn 的 exact planner label 缺失时，整条轨迹回退 outcome-only。它不引入
critic、PRM、额外 rollout、judge 或新的 policy ratio。

seed-0 冻结结果中，LexiFlux 对 exact-copy-safe semantic shuffle 的 step-50
held-out success 是 `67/128` 对 `49/128`，paired delta `+.1406`
`[.0625,.2188]`；对 matched `beta=0` 是 `67/128` 对 `56/128`，delta
`+.0859`，gamefile-cluster interval `[-.022,+.189]`。前者说明语义 transition
alignment 有作用，后者方向有利但没有排除零。

旧 seed-1 把 `RUN_SEED=1` 同时写入每个 vLLM request 的
`SamplingParams.seed`，导致同 prompt 的 rollout group 逐 turn 克隆：
两臂 step-1 action-diverse peer groups 都是 `0/686`，不能作为算法证据。
本协议修正这个技术错误后，做最直接的 causal falsification：

> 在恢复真正的组内 stochastic support 后，LexiFlux 是否优于完全 matched 的
> outcome-only GRPO？

## Frozen one-factor comparison

| field | LexiFlux | matched outcome-only |
|---|---|---|
| worker | `1018186` | `1018192` |
| model / environment | Qwen2.5-3B-Instruct / ALFWorld | 相同 |
| data / environment seed | `1 / 1` | 相同 |
| vLLM engine seed | public default `0` | 相同 |
| per-request SamplingParams seed | **unset** | **unset** |
| train / validation tasks | `16 / 128` | 相同 |
| rollout group / horizon | `8 / 50` | 相同 |
| optimizer / LR | AdamW / `1e-6` | 相同 |
| actor scalar loss | global optimizer-mini token mean | 相同 |
| formal updates / validation cadence | `50 / 5` | 相同 |
| variant | `progress_flux_global_complete` | 相同 |
| changed factor | `beta=.25` | `beta=0` |

用户保留的 `1018223/1018195/1018194/1018193` 永不登录、永不修改。

### 2026-07-28 11:31 UTC infrastructure erratum

`1018192` 的 Ray/CUDA 运行时在 smoke 启动前出现宿主 `/proc` namespace /
CUDA error 304；这不是算法结果。为了同时消除该故障和跨机器差异，正式比较改为
在健康的 `1018186` 上串行执行：先 `beta=.25`，完成并释放 GPU 后再执行
`beta=0`。除 worker/执行顺序外，上表所有冻结字段不变；正式 tag 使用
`seed1_samplerfix_sequential_matched_pilot50_0728`。顺序效应仍是局限，但小于
使用已知异常机器造成的不可解释差异。

## Sampler-support gate

两臂各先跑 2-update、8-prompt、4-rollout、8-turn smoke。formal 只有在以下条件
全部通过后才能启动：

1. runner 与两个 launch script 的静态/单元测试通过；
2. log 包含 `per-request rollout seed unset`，且 vLLM `kwargs:` 的
   `SamplingParams` 不含 `seed`；
3. 两臂均 `DONE rc=0`，exact evidence audit 通过；
4. step-1 有 prompt-turn trajectory peer，且至少 50% peer groups 的生成
   action 不完全相同；
5. corrected global actor-measure marker 在两臂都出现。

短 smoke 的 horizon 只有 8，历史 clean smoke 虽有 `64/64` action-diverse groups，
却没有成功轨迹，因此不把 mixed outcome 当 smoke 必要条件。formal step-1 必须
单独报告 mixed-outcome prompt 数和 nonzero outcome-advantage rows；若它们为零，
该 step 不被解释成 standard GRPO comparison。

## Endpoint 与判决

primary endpoint 是 update 50 的 128-task paired held-out success：

```text
Delta_50 = SR_LexiFlux,50 - SR_beta0,50
```

collector-order initial inputs 必须逐位置 hash 配对。报告 position bootstrap、
先合并重复 initial task 的 equal-unique-task bootstrap、wins/losses 和描述性
McNemar；不挑 best checkpoint。训练曲线 AUC、action-in-admissible-set、protocol
validity、length、entropy、regret、planner missingness 和 positive effective
cycles 是冻结 secondary。

- `Delta_50 <= 0`：不支持 LexiFlux，停止该算法线；
- `Delta_50 > 0` 但两个区间都跨 0：positive/inconclusive；
- 至少一个预列区间下界大于 0，且 behavior/reward-hacking gate 不恶化：只升级为
  第二环境或再一训练 seed，不宣称算法已经成立；
- sampler/evidence/pairing failure：technical invalid，不作为正负 endpoint。

这是修正后的第一个 seed-1；旧 cloned-support run 不参与合并。
