# LexiFlux matched development learning-curve protocol

冻结时间：2026-07-28 23:15 UTC。  
冻结状态：seed-1 beta0 的 step5/10/15 已观察；step20--50 尚未产生。该时间边界
必须随结果披露，因此完整曲线只能称 partially prospective secondary diagnostic。

## 固定指标

- seed-1 candidate 与 same-seed/same-machine beta0；
- checkpoint 固定为 `5,10,15,20,25,30,35,40,45,50`；
- 每个 checkpoint 必须有128/128同 game identity occurrence pair；
- 每个 checkpoint success delta 等权平均，作为 development curve AUC/
  sample-efficiency statistic；
- 不按 validation peak 选 checkpoint，固定 step50 仍单独报告；
- uncertainty 按 game identity cluster bootstrap：同一 identity 跨 checkpoint
  的所有 occurrence 一起 resample，checkpoint 保持等权；
- 补充 identity-cluster sign-flip two-sided randomization p；
- 100,000 bootstrap、100,000 permutation、seed `20260728`。

任何 checkpoint 缺失或少于128个 pair 时 fail closed。该 AUC 衡量 observed
development schedule 上的学习速度，不是 `valid_unseen` 泛化，也不替代已冻结的
step50/sealed endpoint。

冻结时可执行 analyzer：

```text
python harness/analyze_alfworld_matched_curve.py \
  --left-run BETA0_RUN \
  --right-run LEXIFLUX_RUN \
  --checkpoints 5,10,15,20,25,30,35,40,45,50 \
  --bootstrap 100000 --permutations 100000 --seed 20260728 \
  --output-json reports/lexiflux_seed1_matched_full_curve.json \
  --output-md reports/LEXIFLUX_SEED1_MATCHED_FULL_CURVE.md
```
