# LexiFlux group-scope audit

审计时间：2026-07-28 17:04 UTC。数据为 sampler-fixed seed-1 candidate
正式训练 step1--30 的 159,602 个唯一行为行；actor measure 总质量为 636。

## 问题

LexiFlux 当前把 exact potential flux 加到 all-fail、mixed 和 all-pass 三种
prompt groups：

```text
A_full = A_outcome + beta * flux
```

真正缺少 outcome 学习信号的是 all-fail group。这个审计回答：当前 process
coefficient 有多少实际作用在已有 outcome 信息的 mixed/all-pass groups，以及
把它收紧到 all-fail 是否是有证据支持的 fallback。

注意：这是按真实 actor scalar loss measure 计算的**系数几何**，不是神经网络
gradient norm，也不是性能估计。

## 前30步总体结果

| group | group actor-measure rate | process L1 share | mean abs process coefficient |
|---|---:|---:|---:|
| all-fail | 47.47% | 29.08% | .01214 |
| mixed | 49.27% | 62.15% | .02500 |
| all-pass | 3.26% | 8.77% | .05329 |

因此 all-fail-only gate 会移除当前 process coefficient L1 质量的 `70.92%`，
只保留 `29.08%`。它不是小改超参数，而是显著收紧信号作用域。

系数向量按 actor measure 加权的 cosine：

| comparison | cosine |
|---|---:|
| full LexiFlux vs outcome-only | .985799 |
| all-fail-only vs outcome-only | .995821 |
| full LexiFlux vs all-fail-only | .989839 |

mixed groups 中，full coefficient 相对非零 outcome coefficient 的 sign-flip
actor-measure rate 是 `1.098%`，被精确压到零的是 `.010%`。所以 full 版本确实
扰动了大量 coefficient L1，但发生方向反转的质量很小；不能仅据此称其破坏
GRPO。

## 与 step25 回落的时间对应

| step | all-fail process L1 share | mixed share | all-pass share | full vs outcome cosine |
|---:|---:|---:|---:|---:|
| 1 | 48.03% | 48.45% | 3.52% | .97844 |
| 5 | 43.62% | 56.38% | 0.00% | .98369 |
| 10 | 21.44% | 63.69% | 14.87% | .98837 |
| 15 | 24.64% | 62.78% | 12.58% | .98886 |
| 20 | 38.19% | 52.66% | 9.15% | .98643 |
| 25 | 6.62% | 80.20% | 13.18% | .98750 |
| 30 | 37.08% | 57.52% | 5.40% | .99119 |

step25 的 development regression 恰好伴随 all-fail process support collapse：
all-fail 只剩 `6.62%` process L1，mixed/all-pass 占 `93.38%`。这与该步
planner timeout/complete-failure coverage 恶化方向一致，但只是 observational
coincidence：

- checkpoint validation 使用不同 advancing task batch；
- policy、task mix、oracle availability 与 group composition 同时变化；
- coefficient L1 不包含 token-gradient feature direction；
- step25→30 的重复 gamefile outcome 净变化为零。

因此当前数据不能把 regression 因果归给 mixed-group flux。

## 预注册 fallback：all-fail-only LexiFlux

若原版在 matched step50 或 sealed endpoint 上不如 outcome-only，最小且有机制
依据的下一版是：

```text
A_AF = A_outcome
       + beta * 1[the whole rollout group is verifier-fail] * flux
```

它有以下精确性质：

1. mixed/all-pass groups bitwise 回到 mean-only outcome GRPO；
2. 只在 outcome advantage 整组为零的 all-fail regime 提供探索信用；
3. 继承 exact-planner、missing-label fail-closed、cycle telescoping；
4. 不加 Teacher、judge、critic、额外 rollout 或新超参数；
5. 在当前数据上会移除 70.92% 的 process L1 pressure。

它也有明确风险：mixed groups 中成功/失败 peer 已提供可靠 outcome ordering，
但 flux 可能仍帮助同一 outcome class 内的 turn credit；完全删除会牺牲 sample
efficiency。更重要的是，VeriGate（arXiv:2605.30451）已经明确实现
“mixed verifier group 用标准 GRPO、all-zero group 才启用 step supervision、
all-one group 不启用”的相同 gate。EviBack、OC-GRPO、PBA 也已占据只处理
all-zero group 的不同信号源。因此它只称 LexiFlux 的场景化 scope ablation，
**不列为新算法候选**。完整边界见
`reports/RLVP_VERIGATE_EXACT_AUDIT_2026-07-28.md`。

## 决策

- 不修改或重启当前 seed1/seed2 candidate；
- 不用 step20 peak 选 checkpoint；
- 只有原版未通过 matched/sealed gate，且 group-scope pattern 在 seed2 复现，
  才启动 all-fail-only arm；
- 如果原版胜出，则该 ablation 只作为机制消融，不扩展主算法。

## Reproduction

```bash
python harness/audit_lexiflux_group_scope.py \
  --run-dir runs/agentic_alfworld_exactregret_progress_flux_global_complete_b025_q3i_full_n1018186_seed1_samplerfix_sequential_matched_pilot50_0728 \
  --max-step 30

PYTHONPATH=harness python -m unittest \
  harness.test_audit_lexiflux_group_scope -v
```

两个 synthetic accounting/fail-closed tests 均通过。
