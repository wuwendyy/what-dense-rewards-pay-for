# LexiFlux vs corrected chronological-turn：seed-1 预注册协议

冻结时间：2026-07-27 15:25 UTC；早于 matched `beta=0` step-50 与本协议任何
seed-1 rollout。

> **17:42 UTC implementation erratum（不回写原 protocol）**：
> `RUN_SEED=1` 被传入 per-request `SamplingParams.seed`，使相同 prompt 的
> 8 个 rollout 逐 turn 完全复制。step-1 的 686 个 prompt-turn peer groups 中
> action-diverse group 为 `0`；corrected-turn 在 update 1/2 的 advantage 与
> returns 均精确为 0。该 formal 只能标为 sampler-support technical failure，
> 不能用于算法 endpoint 或 seed 合并。seed-2 gate 已 fail-closed；完整证据见
> `LEXIFLUX_SEED1_SAMPLER_SEED_AUDIT_2026-07-27.md`。下文保留原冻结文本，用于
> 审计这个错误如何进入 protocol。

## 为什么只跑这一对

seed-0 的预注册 endpoint 已证明 real semantic transition field 胜 exact-copy-safe
semantic shuffle，但尚未证明胜 chronological-turn：

- real/turn 为 `67/128` vs `57/128`，position delta `+.0781`，
  95% interval `[-.0078,+.1641]`；
- equal-unique-task delta `+.0751`，interval `[-.0275,+.1758]`；
- 十个 post-update checkpoint 的均值 turn `.4023`、real `.3945`。

旧 turn arm 又走 legacy actor loss measure，而 real 使用 corrected synchronized
global-optimizer-mini token mean；所以它是强性能基线，不是严格 matched 的
credit comparison。下一轮不增加 reward、clip、judge、task weight 或新模块，只把
turn arm 放到同一 corrected actor measure，并换到共同 seed 1。它直接攻击当前
最大的 load-bearing 不确定性。

## 启动前 gate

seed-1 仅在以下条件全部满足后自动启动：

1. matched `beta=0` 完成 50 updates、run `rc=0`、产生完整 step-50 validation；
2. step-50 real success 严格高于 matched `beta=0`；
3. frozen real-vs-shuffle exact replay 的 20k gamefile-cluster outcome interval
   下界大于 0；
4. 五个主 exact proxy 与 outcome 同向，40 个 both-failure pair 的六项 interval
   均含 0，四个主 proxy 在 6 个 complete outcome regression 上 inversion 为 0；
5. `1018186/1018192` 上没有存活实验、launcher lock 或占用超过 1 GB 的 GPU；
6. 用户保留的 `1018223/1018195/1018194/1018193` 永不登录、永不修改。

gate 失败就停止，不用“再加一个组件”挽救。

## Frozen comparison

| field | LexiFlux real | chronological-turn |
|---|---|---|
| worker | `1018186` | `1018192` |
| model | Qwen2.5-3B-Instruct | 相同 |
| environment | ALFWorld | 相同 |
| seed | env/data/vLLM rollout 全为 `1` | 相同 |
| train / validation tasks | `16 / 128` | 相同 |
| rollout group / horizon | `8 / 50` | 相同 |
| optimizer / LR / beta | AdamW / `1e-6` / `.25` | 相同 |
| actor scalar loss measure | synchronized global optimizer-mini token mean | 相同 |
| formal updates / validation cadence | `50 / 5` | 相同 |
| process operator | bounded exact `h*` conservative flux + complete mask | chronological-turn trajectory-mass LOO |

这不是严格一行 ablation：turn 不需要 exact planner，且没有 complete-trajectory
mask。它是部署成本更低的强 algorithm baseline。positive result 只说明 real 值得
进入 matched 多 seed，不把 planner-dependent conjunction 写成通用优越性。

## Seed plumbing 与 smoke gate

runner 新增单一 `RUN_SEED` 参数，同时设置：

```text
data.seed
actor_rollout_ref.rollout.seed
env.seed
```

默认仍为 0，不改变已运行实验。seed-1 formal 前，两臂各跑 2-update smoke；必须：

1. log 明确打印 `seed=1` 与 corrected actor marker；
2. `rc=0`、两份 rollout 与一份 validation artifact 齐全；
3. exact evidence audit 无 schema/copy/missingness/actor-measure failure；
4. 两臂 validation 的 trajectory 数量与每个 collector position 的 initial-input
   SHA-256 全匹配。

任何一项失败都只报告 technical failure，不启动 formal。

## Primary endpoint 与停止规则

primary 是 update 50 的 paired held-out success：

```text
Delta_50 = SR_LexiFlux,50 - SR_corrected-turn,50
```

同时报告 position bootstrap、先合并重复 initial task 的 equal-unique-task
bootstrap、wins/losses 与 descriptive McNemar；不以 best checkpoint 替代 endpoint。

- `Delta_50 <= 0`：该 corrected-turn screen 不支持 LexiFlux，停止这条扩展；
- `Delta_50 > 0` 但区间跨 0：只记 positive/inconclusive；
- 至少一个预列区间下界大于 0：只授权再跑 matched seed 2/第二环境；
- action-in-admissible-set、length、regret 或 oracle missingness 明显恶化时，
  即便 success 为正也标为 trade-off。

这是第一个 corrected-turn matched seed，不与 legacy-turn seed-0 伪装成两个同质
training seeds。跨 seed 合并必须等 seed 2 使用同一协议。
