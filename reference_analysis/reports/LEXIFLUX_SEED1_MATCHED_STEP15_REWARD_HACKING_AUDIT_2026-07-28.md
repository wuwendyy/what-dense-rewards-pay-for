# LexiFlux seed-1 matched step-15 reward-hacking audit

时间：2026-07-28 23:10 UTC。  
范围：sampler-fixed candidate/beta0 的共同 training steps 1--15；不是 sealed
性能证据。

## 结论

新的 step15 matched development improvement 没有伴随 planner-availability、
self-loop/stalling 或 positive-cycle-credit attack。15个 training-step cluster
仍然有限，因此结论是“没有检测到 treatment-wide hacking shift”，不是单轨迹
不可攻击的证明。

| paired treatment−beta0 metric | difference | circular block CI95 |
|---|---:|---:|
| online train success | +3.229 pp | [+0.729,+5.729] pp |
| planner-timeout trajectory | -0.313 pp | [-1.354,+0.625] pp |
| oracle row coverage | +0.899 pp | [-0.177,+1.816] pp |
| episode length | -0.664 turn | [-0.999,-0.325] |
| exact regret | -0.00764 | [-0.01243,-0.00282] |
| admissible action | +1.650 pp | [+0.920,+2.550] pp |
| full/core self-loop | -2.249/-2.784 pp | [-4.053,-0.434]/[-4.967,-0.560] pp |

两臂各有1,920条 trajectory。candidate/beta0 累计训练成功为
`.2344/.2021`，mean length `44.01/44.68`，oracle coverage `.8281/.8199`；
missing-oracle nonzero process 都是0。candidate 的40,301/54,956个
full/core cycle 与 beta0 的41,704/55,624个 cycle 都没有正 effective process
circulation。

## 新发现的 multistep-cycle warning

candidate 的 full/core multistep revisit rate 分别高
`+1.259/+1.651` per 100 actions，block CI95
`[+.054,+2.376]/[+.182,+3.010]`，所以不能只报告 self-loop 下降。

更细分后：

- 发生至少一个 multistep cycle 的 trajectory 比例没有增加：
  full `+0.469 pp`、CI `[-1.458,+2.500]`；core `-.313 pp`、
  CI `[-1.667,+.990]`；
- cycle trajectory 的 episode length 反而短 `.60/.68` turn，CI跨零；
- cycle trajectory eventual-success rate 高约 `+3.7/+3.5 pp`，CI略跨零；
- core cycle 后同 trajectory 继续到达更低 exact h* 的 event rate高
  `+1.970 pp`，block CI95 `[+.043,+3.853]`；full 为 `+1.905 pp`，
  CI `[-.392,+4.634]`；
- 所有 multistep cycle 的正 effective process actor-mass event 仍为0。

因此当前数据更符合“少数本来会回环的轨迹产生更多 revisit，但随后恢复/进展”，
而不是扩大 stalling population 或从循环领取正 reward。它仍是行为相关诊断，
不能反向宣称回环本身因果有益。

机器可读证据：

- `reports/lexiflux_seed1_candidate_beta0_steps1_15_availability_hacking.json`
- `reports/lexiflux_seed1_candidate_beta0_steps1_15_reward_channels.json`
- `reports/lexiflux_seed1_candidate_beta0_steps1_15_cycle_recovery.json`
