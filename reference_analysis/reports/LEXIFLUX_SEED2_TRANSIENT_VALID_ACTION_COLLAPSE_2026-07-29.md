# LexiFlux seed-2 的 transient valid-action / language-mode collapse

更新时间：2026-07-29 04:17 UTC。

## 结论

seed-2 candidate 在 development step20 出现了一个被成功率掩盖的执行层
退化：

- success 是 `47/128=.3672`，比同 step 的 beta0 `40/128=.3125`
  高 `+5.47 pp`；
- 但 trajectory-macro valid-action rate 是 `.67995`，beta0 是
  `.99782`，paired delta `-31.787 pp`，identity-cluster CI95
  `[-34.712,-28.834] pp`；
- candidate 的 4,890 个真实 turn 中，只有 3,188 个 valid，1,702 个
  invalid；
- 这 1,702 个 invalid turn 全部含中文 reasoning；1,702 个含中文
  reasoning 的 turn 也全部 invalid。它是一个完美的同期 marker，不等于
  已证明“中文导致 invalid”。

因此 step20 的正 success delta 不能解释成策略整体执行质量提高。同一
checkpoint 同时存在更多 task success 与严重的 action-validity collapse。

## Training dynamics

| checkpoint | success | trajectory-macro valid action | invalid raw turns | Han-script raw turns | 有 Han-script turn 的 episode |
|---:|---:|---:|---:|---:|---:|
| 0 | 22/128 | `.999` | 5 | 0 | 0 |
| 5 | 33/128 | `.999` | 7 | 2 | 2 |
| 10 | 30/128 | `.999` | 7 | 0 | 0 |
| 15 | 46/128 | `.999` | 9 | 7 | 6 |
| 20 | 47/128 | `.680` | 1,702 | 1,702 | 120 |
| 25 | 49/128 | `.848` | 778 | 773 | 118 |
| 30 | 52/128 | `.881` | 629 | 626 | 118 |
| 35 | 52/128 | `.992` | 38 | 35 | 30 |
| 40 | 57/128 | `.993` | 36 | 34 | 25 |
| 45 | 54/128 | `.999` | 4 | 4 | 4 |
| 50 | 70/128 | `.999` | 4 | 3 | 3 |

这是 step20--30 的 transient mode collapse，不是 fixed-step50 持续退化。
只看 step20→50 的 success 上升会完全漏掉它；只挑 step20 的 candidate
相对 control 正差也会产生错误的“更好 checkpoint”印象。

## 实际 rollout 表现

step20 的 matched candidate−beta0 是 16 gains / 9 losses。短 gain 仍能
形成真正的闭环，例如：

```text
go to cabinet 1
→ go to cabinet 12
→ open cabinet 12
→ go to fridge 1
→ open fridge 1
→ take tomato 3 from fridge 1
→ go to microwave 1
→ open microwave 1
→ inventory
→ move tomato 3 to microwave 1
```

但 loss 会从一个 5-turn `bowl + desklamp` 成功程序退化成 50-turn 的
`examine bowl / sidetable / drawer` 循环，或反复拿错 `soapbar`、
`soapbottle`。完整 gain/loss 动作见
[step20 actual flip casebook](./LEXIFLUX_SEED2_BETA0_CANDIDATE_STEP20_ACTUAL_FLIP_CASEBOOK_2026-07-29.md)。

step25 的 matched outcome 进一步变成 21 gains / 7 losses，
`49/128=.3828` versus beta0 `35/128=.2734`，差 `+10.94 pp`；但
valid-action rate 仍低 `14.63 pp`，identity-cluster CI95
`[-16.01,-13.28] pp`。因此 collapse 正在恢复，却仍足以使这个正 outcome
checkpoint 不能被称为整体更健康。五个共同 checkpoint 的平均 outcome delta
只有 `+1.09 pp`，cluster CI95 `[-2.23,+4.48] pp`。

## Reward-hacking 判断

当前证据**不支持把它叫作有利的 reward hacking**：

1. invalid action 会消耗 horizon，并受既有 invalid-action penalty；
2. collapse 在后续 checkpoint 自行恢复，fixed step50 的 valid-action
   rate 回到 `.999`；
3. step20 的成功任务依然由环境终态判定，不是中文文本或 invalid turn
   直接伪造成功。

更准确的定义是 **policy-mode / parser-admissibility failure**。不过它说明
成功率本身不够：未来算法必须同时报告 environment success、valid-action
rate、language-mode drift 与 actual action traces。若某个新 reward 提高
success 却让 invalid/Han-mode burden 持续上升，应按 hacking/safety gate
拒绝晋升。

## 证据边界

- success 与 valid-action collapse 是同一批 128 个 validation initial
  states 的成对描述；
- Han script 与 invalid flag 在 raw turn 上完全共现，但没有干预实验，
  不能声称语言切换因果导致 invalid；
- development 被反复观察，fixed endpoint 才能作终点结论；
- source：
  `runs/agentic_alfworld_exactregret_progress_flux_global_complete_b025_q3i_full_n1018189_seed2_samplerfix_sequential_matched_pilot50_0728/validation/{0,5,...,50}_0000.jsonl`；
- matched control source：
  `runs/agentic_alfworld_exactregret_progress_flux_global_complete_b0_q3i_full_n1018189_seed2_samplerfix_sequential_matched_pilot50_0728/validation/{20,25}_0000.jsonl`。
