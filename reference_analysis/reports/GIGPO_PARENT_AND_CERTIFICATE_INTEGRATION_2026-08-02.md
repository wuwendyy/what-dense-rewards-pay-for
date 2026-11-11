# GiGPO 父本决定、撞车边界与证书接入几何

Date: 2026-08-02 (UTC)  
Status: **方向决定 + 已解封语料上的算子审计；不是在线结果，不授权 GPU。**

## 决定

强父本锚定 **GiGPO（NeurIPS 2025）**。不再把 2026-07 才出现、零引用且无会议的
ProGPO 当作这条线的学术父本；ProGPO 保留为「all-fail 轨迹回退算子」的直接邻居。

这个选择化解了「顶会且已有 follow-up」与「今年的新工作」的冲突：

- 学术根节点用已有成熟 follow-up 链的 GiGPO；
- 2026 的新意放在 GiGPO 尚未解决的 all-fail 空白；
- **BG 是精确规划器 oracle 臂，SG 是主要可部署候选**。CAST 已占据通用
  solver cost-to-go credit，故不能把 BG 包装成没人做过的通用规划器信用分配。

旧的 `HGPO_PROGPO_GRAPHGPO_SIX_ARM_GATEC_PROTOCOL_2026-07-30.md` 仍是冻结历史协议，
文件和 fail-closed 授权链不得改写；但在新的 GiGPO 协议冻结前，**不得把旧 Gate-C
当成当前方向自动发射**。Gate-B2/B3 仍是任何强父本 GPU 实验的前置门。

## 一手实现钉住了什么

GiGPO 官方仓库：<https://github.com/langfengQ/verl-agent>  
钉住 commit：`20bd331bdbc9026a5668e11362178e10ab7400c8`

本地 SDAR 的 `gigpo/core_gigpo.py` 与该 commit 的官方文件 SHA-256 完全相同：

```text
fa709b91baf2331c4857fee32a249c4ca8d8d69e864d1e71f08730cc8c5cc456
```

官方实现的两个通道是：

```text
A_GiGPO = A_episode + omega * A_step,   omega = 1
```

- `A_episode`：同一 prompt 下的 action/step reward 归一化；
- `A_step`：同一 prompt 中原始 anchor observation 相同的 action，用折扣回报归一化；
- ALFWorld 官方设置 `gamma=0.95`、`mode=mean_std_norm`、exact-string anchor grouping。

二元 all-fail prompt 中，**任务成功 reward** 都是 0；若全部 action valid（或关闭
invalid-action penalty），episode 与 step 两路才严格为 0。官方 trainer 默认还可在
reward manager 之后对 invalid action 注入 `-0.1`，所以真实 all-fail batch 可能保留
「少做无效动作」的 validity-only credit。它不提供 valid transition 是否推进任务的
正标签。2026-08-02 的后续 ECPO/GiGPO 支持审计已把这两种情形分开；此前把任意
all-fail 都写成官方 tensor 严格为 0 是过强表述。

## 撞车审计

| 工作 | 与本方向的关系 | 边界 |
|---|---|---|
| [GiGPO](https://arxiv.org/abs/2505.10978) | 顶会父本 | repeated-anchor 的 outcome credit；all-fail 时两路为 0 |
| [ECPO](https://arxiv.org/abs/2606.05885) | GiGPO 的直接强 follow-up | 校准稀有/幸运 action 的非零 step estimate；不创造 all-fail 外部证据。必须列入强 comparator，而不是假装不存在 |
| [ProGPO](https://arxiv.org/abs/2607.22724) | 最直接的 all-fail 邻居 | 用 raw first-visit coverage；我方 260,730 条转移审计显示其 86.7% 事件不被 BG/SG 任一证书认可 |
| [CAST](https://arxiv.org/abs/2607.25308) | BG 的直接撞车风险 | 把 game-solver value drop 当 turn teacher；BG 只能主张 all-fail + strict/safe/novel 的窄版本，不能主张通用 solver credit |
| [SCPO](https://arxiv.org/abs/2606.25852) | 成功兄弟迁移邻居 | 需要同组成功 sibling；all-fail 没有可迁移的成功路径。SG 不需要历史成功或同组成功 |
| GraphGPO / G2PO | 图式强 comparator | 用已采样图传播 outcome；未见目标没有 reward-connected path。保留比较，不当父本 |

因此最干净的论文主线不是 `GiGPO + BG`，而是：

> **GiGPO 的 all-fail 组，用任务文本与环境反馈产生的有序子目标证书恢复方向，
> 不查询规划器、不训练 critic、不借成功 sibling。**

## 组合规则：主规则已经明确，但必须标成我方定义

首选规则沿用已冻结 ProGPO/BG/SG 的轨迹回退几何，而不是把稀疏事件直接塞进
GiGPO 的 action channel：

```text
S_i = (1 / T_i) * sum_t c_it
c_it = novel(o_{t+1}) AND certificate_progress AND valid AND advertised

q_fail     = 当前 update 中二元 all-fail prompt 的比例
lambda_eff = 0.3 * q_fail

A_i^cert = lambda_eff * (S_i - mean_group(S)) / (std_pop_group(S) + 1e-6)

A_i,t = A_i,t^GiGPO + 1[该 prompt 是 all-fail] * A_i^cert
```

其中 `certificate_progress` 分别取 BG 的 exact `h*` 严格下降或 SG 的有序子目标
前缀严格增加。非 all-fail prompt 保持官方 GiGPO tensor 原样；all-fail 下官方 tensor
本来就是 0。

`0.3`、`q_fail`、`1e-6` 与 `1e-4` progress-std gate 全部继承已冻结 ProGPO 设置，
不为 GiGPO 另调参数。all-fail 下任务 reward 部分为 0，但 parent tensor 仍可能含
invalid-action penalty 的 residue；组合规则保留该 parent tensor，再加 SG fallback。
**这条 GiGPO 组合公式是我方定义**：ProGPO 论文声称可和 GiGPO 集成，却没有发布
可核对的 GiGPO 组合代码。未来预注册和论文必须逐字说明，不得写成「复现论文公式」。

## 为什么不把证书当 GiGPO 的伪 reward

在已解封 BG seed0 的 150 个训练 update 上，审计了 636 个 all-fail prompt、
254,400 个去重 action。原始 677,888 行中去掉了 19,852 个 distributed padding
copy；BG/SG 事件由两个冻结权威模块重算。

下表中的「oracle progress」是 valid + advertised + exact `h*` 严格下降 action。
正/负/零表示该 action 在候选几何下收到的 advantage 符号。

### SG（主要部署候选）

| 接入几何 | oracle progress 正 / 负 / 零 | oracle non-progress 被正奖 | SG 事件正 / 负 / 零 |
|---|---:|---:|---:|
| trajectory fallback（首选） | **55.5 / 25.7 / 18.9%** | 30.1% | 77.8 / 10.8 / 11.4% |
| event → GiGPO episode channel | 14.5 / **75.5** / 10.1% | 0.03% | 100 / 0 / 0% |
| discounted event → anchor step | 30.9 / 33.9 / 35.2% | 9.1% | 89.5 / 4.7 / 5.8% |
| GiGPO-native event + step | 31.8 / **58.1** / 10.1% | 8.7% | 100 / 0 / 0% |
| trajectory + anchor step | 46.6 / 41.0 / 12.4% | 20.2% | 94.5 / 5.0 / 0.4% |

稀疏 SG event 放入 episode channel 后，归一化会把同一 active prompt 里几乎所有
未标记 action 当成负样本。SG 的 recall 只有 13.7%，所以大量真实进步只是证书
**没说话**，并不是反证；结果是 75.5% 的 oracle progress 被负更新。加入 step
channel 也救不回来。这个规则因此在任何在线运行之前淘汰。

### BG（机制 oracle）

| 接入几何 | oracle progress 正 / 负 / 零 | oracle non-progress 被正奖 |
|---|---:|---:|
| trajectory fallback | 62.8 / 34.2 / 3.0% | 42.4% |
| event channel | 55.2 / 44.8 / 0.0% | 0.0% |
| anchor step | 55.3 / 33.8 / 10.9% | 28.2% |
| event + step | 62.9 / 37.1 / 0.0% | 24.6% |

即便证书更密，直接 event injection 仍会把 44.8% 的 exact progress 变成负样本。
问题是归一化几何，不是 SG parser 独有的 bug。

完整数字：`reports/gigpo_certificate_geometry_seed0_2026-08-02.json`。  
可复现脚本：`harness/audit_gigpo_certificate_geometry.py`。

## 新 reserve：signed-support，不冒充首选

离线审计同时构造了一个零新超参的 signed-support 变体：

- 若轨迹 fallback advantage 为正，只把同样的轨迹总 objective mass 分给证书事件；
- 若为负，只分给最后一个证书事件之后的 failure suffix；
- 证书之前的 setup action 视为不确定，给 0；
- 若轨迹从未触发证书，整个轨迹仍是 failure suffix。

SG 上它把：

- certificate event 的负 advantage 从 10.8% 降到 **0**；
- oracle non-progress 的正 advantage 从 30.1% 降到 **0**；
- oracle progress 的负 advantage从 25.7% 降到 21.3%。

代价也很大：oracle progress 的零 advantage 升到 **67.4%**，正 advantage 只剩
11.3%。所以它是「更安全但可能太稀疏」的预注册 ablation，不能凭离线几何取代
trajectory fallback，更不能在看过在线结果后当 rescue。

## 后续门

1. Gate-B2 完整解封并通过后，按冻结 Gate-B3 跑 SG；Gate-B3 不通过则 SG 淘汰。
2. 只有 Gate-B3 通过，才新写 GiGPO 强父本协议和 runtime adapter。
3. GiGPO 强父本至少包含 official GiGPO、GiGPO+raw ProGPO、GiGPO+BG、
   GiGPO+SG；ECPO 必须先做一手代码/公式复现审计，再决定是 comparator 还是额外
   `ECPO+SG` 组合臂。
4. signed-support 必须从第一批强父本种子开始同步注册；否则永久只算离线 reserve。
5. 强父本结果仍需 fixed OOD endpoint、训练种子与推理种子配对、early/best/final
   行为、完整 rollout 与机制账本；几何审计不构成性能 evidence grade。

## 完整性

- 新增审计单测 4 个；与 SG 证书及在线适配器测试合跑 **28/28 PASS**。
- 没有读取 still-sealed parent seed0 outcome，也没有读取 Gate-B2 任何结果指标。
- 没有修改冻结 BG/SG 证书或正在运行的训练臂。
