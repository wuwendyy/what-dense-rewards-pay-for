# 回 Wendy（Hanyu / 12-05 下午）：反循环拆分的第一批结果、第三档 run、150 步那两个接不了

谢谢你逐条回复和独立复核。下面是今天的进展和两个需要你知道的决定。

## 1. 反循环拆成两半之后：哪一半单独都不行（单 seed、30 步、valid_seen 对 C0）

| 臂 | valid_seen | probe | 对 C0（seen / probe） | 训练中发生了什么 |
|---|---|---|---|---|
| 完整反循环 N7（参照） | .425 | .383 | +28.6 / +25.8 | 重访 .74 → .18，no-op .38 → .06 |
| **只罚"状态没变"的步**（`p7_C1Lself_s0`） | .234 | .219 | **+9.5 / +9.4** | no-op .36 → .05，但重访还剩 .53 |
| **只罚"真绕回"**（`p7_C1Lret_s0`，你的 D55） | .062 | .059 | **−7.7 / −6.6** | no-op **升** .42 → .54，invalid .15 → .31 |

- 两半加起来约 +1.8，完整的是 +28.6：**不是可加的，两条路必须一起堵。**
- 只罚真绕回会**反过来伤害**：agent 学会了原地不动（no-op 和 invalid 在训练中上升），成功率掉到 5%。
  这是一个**真正学出来的钻空子**——和 30% inert 臂正好相反（那个是 reward 从第 0 步就设错，策略没学会什么）。
  报告里可以把两者并排：一个是"reward 本身错"，一个是"堵了一条路，策略从另一条路漏出去"。
- 对 Headline 1 的标题"a cheap penalty on not changing the state"：只罚"状态没变"能拿到约三分之一；
  完整效果需要同时罚"没动"和"绕回"。建议改成类似"a penalty on revisiting any state, including standing still"。
- 单 seed，但关键差值是 16–36 分，远超 ±10 的 seed 噪声。seed 1（50 步）两臂都在跑。

另外，打乱对照（placebo）和 1.9% inert 的 seed 1 今天下午评测完，我处理完再告诉你。

## 2. 第三档已提交（我的账号，nice 0）

- `p7_C1Lself_s2`、`p7_C1Lret_s2`：seed 2、50 步，加上 seed 1 就是 50 步下两个 seed 的拆分，对照 wave 2 的 seed 1–2；
- `p7_C1Lrn_s0`：只罚"真绕回"+"Nothing happens"，**不罚** look/examine/inventory 和 clean/cool（状态键的缺陷）。
  如果它和完整反循环一样好，就是一个更站得住的版本，报告也不用再解释"信息收集被罚"那件事。

预计：`C1Lrn` 12/6 凌晨，两个 seed-2 run 12/6 下午。

## 3. 150 步的 E3C6 和 GiGPOTMN：我这边接不了

按现在的速度（含抢占，约 2.5 步/小时），150 步要约 60 小时，现在起跑也要 12/8 才完，赶不上报告。
我账号上的 `p7_h150C0_s0` / `p7_h150FPI30_s0` 目前在第 43 / 49 步，预计 12/7 上午出结果。
你那两个要不要留着由你定，但报告里只能写成"未完成"。

另外提醒：我的一个 run 被抢占 5 次后被 Slurm 置成 `REQUEUE_HOLD`（用户放不出来），只能取消后同 RUN_ID 重投续跑。
你的 150 步 run 也可能遇到，可以留意 `squeue` 里的 `launch_failure_limit_exceeded_requeued_held`。

## 4. WebShop 反循环（`fx_s6_N7ws_s0`，目前还是 PENDING）

你担心 WebShop 轨迹没有 `state_hash`。按代码看是有的：`src/fluxpo_verl/webshop_envs.py` 第 46/56 行设置了
`fx_state_hash`（页面文本 + 已选选项），`patches.py` 第 39/51/57 行把它记成 `fx_hash_before/after`，
`rows_to_groups` 再放进 `extras["state_hash"]`，`state_keys()` 优先用它。所以惩罚应该打在"回到同一页面 + 同一选项"上，
不是回退到观察文本。你说的第 1–2 步看 `loop_rate` 仍然是对的检查方式。

---

## 12-05 晚追加：打乱对照的结果，以及一个请求

**打乱对照（`p7_C1Lshuf_s0`，同样数量、同样大小的惩罚，落在随机的步上）：对 C0 +1.2 / −0.4，对 N7 −27.3 / −26.2。**
它让每个组（包括全失败组）都有非零的学习信号，大小和 N7 一样，但完全不涨，行为也不变（重访 .77、no-op .41）。
所以 FINAL_REPORT 第 493 行"它把零优势率降到 0"的解释不成立：**起作用的是罚对了步，不是多了信号。**
和下午的拆分合起来：反循环需要"没动"和"绕回"两条一起罚，单罚哪一条都不行，单罚绕回还会学出钻空子。
数字和表在 `analysis/babel_prm/REVIEW_2026-12-03.md` §8.4。打乱对照不再跑 seed 1：差距是 seed 噪声的约 3 倍，行为也完全没动。

**请求：** 你的 `s3_E1err_fp{b,i}30_s1` 跑完了，但 repo 里还没有它们的逐 game 评测（valid_seen / probe），
我的账号也读不了你的 `/data` 目录。我的 `p7_E1fpi019_s1`（1.9% inert，seed 1）需要和它们配对比较。
能不能导出那两个的 `seen_*_s1_step30.json` / `probe_*_s1_step30.json`（如果还没评测，就需要先跑评测）？
或者给这两个 run 的 `final_hf` 开读权限（`setfacl -m u:hanyuzho:rx ...`），我在我这边评。
