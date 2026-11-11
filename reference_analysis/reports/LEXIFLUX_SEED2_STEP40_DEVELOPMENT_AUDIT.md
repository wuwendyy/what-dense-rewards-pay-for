# LexiFlux sampler-fixed seed-2 step40 development audit

时间：2026-07-28 22:40 UTC  
范围：candidate arm；advancing `valid_seen` development schedule；不是 matched
`beta=0` 或 sealed `valid_unseen` 结果。

## 结论

seed-2 在 step40 相对初始化的学习信号进一步变强，并且 identity-matched 与
task-standardized 两种口径都明确排除了零：

- raw development：step0 `22/128=17.19%`，step40
  `57/128=44.53%`；
- 61 个重复 gamefile occurrence、53 个 identity cluster：
  `12/61 -> 31/61`，19 gains / 0 losses，delta `+31.15 pp`，
  identity-cluster bootstrap CI95 `[+19.35,+44.07] pp`，
  exact paired `p=3.81e-6`；
- pooled-task standardized：`19.37% -> 46.48%`，delta `+27.11 pp`，
  CI95 `[+16.22,+37.84] pp`。

这是 seed-2 迄今最强的 learning-from-initialization 证据，但仍不能说明
LexiFlux 优于 outcome-only GRPO；matched `beta=0` 必须在 candidate step50
完成后同机串行运行。

## 最近五步是否仍在增长

step35 raw 为 `52/128=40.63%`，step40 为 `57/128=44.53%`。在58个重复
occurrence、49个 identity cluster 上：

- 8 gains / 3 losses；
- delta `+8.62 pp`；
- identity-cluster CI95 `[-1.79,+20.00] pp`；
- McNemar `p=.2266`。

pooled-task standardized delta 为 `+4.99 pp`，CI95
`[-6.55,+16.53] pp`。因此近期方向仍正，但没有排除平台化/随机波动；不能把
raw `+3.91 pp` 当作显著增益。

## Reward-hacking / channel gate

step1--40 累计审计：

| item | result |
|---|---:|
| trajectories | 5,120 |
| unique behavior rows | 213,351 |
| exact loss-padding copies | 5,273 |
| online train success | .2926 |
| oracle coverage | .8246 |
| missing-oracle rows with nonzero process | 0 |
| all-fail group rate | .3844 |
| full-state cycles | 102,157 |
| core-state cycles | 139,178 |
| positive raw/effective cycles | 0 / 0 |
| positive effective failure cycles | 0 |

累计 mean episode length `41.67`、mean exact regret `.9395`；没有出现通过完整或
core-state cycle 积累正 process credit 的路径。该 audit 只排除已定义的
cycle-farming/missing-label channels，不等价于对所有可能 reward hacking 的
数学证明。

## 机器可读产物

- `reports/lexiflux_seed2_step0_40_development_pair.json`
- `reports/lexiflux_seed2_step35_40_development_pair.json`
- `reports/lexiflux_seed2_steps1_40_reward_channels.json`
- `reports/LEXIFLUX_SEED2_STEPS1_40_REWARD_CHANNELS.md`

