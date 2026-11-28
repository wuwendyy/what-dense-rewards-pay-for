# 06 · 交付物与完成标准

全部满足才算完成：

1. 每个方法的实现和单元测试；主线原有测试全部通过。
2. 筛选结果：每个方法 seed 0、30 步的 dev@10/20/30、valid_seen@30、train-probe@30，与主线 C0、E3·C1、GiGPO(1) 的 seed 0 结果做逐游戏配对 bootstrap 比较，参照数据在 `results/babel/eval_pergame/`。
3. credit 质量：在线学出的过程奖励与 h* 的符号一致率随训练如何变化，对照主线 E6/E7 的离线结果。
4. 有效的方法做 3 seed（50 步）验证，统计方法同主线：合并 seed 加 seed 级，Holm 校正。
5. 训练动态按 `04_LOGGING.md` 保存三份：WandB、本地、GitHub。
6. `analysis/babel_prm/PRM_TRACK_REPORT.md` 包括：
   - 做了什么，数字和区间，训练动态；
   - 有效方法强化了什么行为 pattern（动作类型、子目标顺序、绕圈、无效动作），在"该方法成功、C0 失败"的同一批游戏上配对看。
