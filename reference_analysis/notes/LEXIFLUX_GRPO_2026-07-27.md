# LexiFlux-GRPO：当前新算法候选与否证计划

最后更新：2026-07-27 17:45 UTC。

## 一句话结论

目前最值得继续实验的不是“又一种 potential reward”，而是一个非常窄的
critic-free GRPO operator：

> 在 sampled terminal outcome 的排序绝不被 process channel 颠倒、且完整 state
> cycle 在 actor 真正优化的 scalar loss measure 下不能净赚 process credit 的条件下，
> exact progress 是否仍能提高长程 agent 的 held-out success、regret 与效率？

暂名 **LexiFlux-GRPO**。它只有在 real signal 显著胜过严格 semantic shuffle，且行为
integrity 不退化时，才值得发展为论文；否则应尽快否证。

> **跨-seed 状态更正**：新启动的 corrected-turn seed-1 不是有效 replication。
> `RUN_SEED=1` 进入 per-request vLLM `SamplingParams.seed` 后，同 prompt 的
> 8 个 rollout 完全复制；seed0 prompt-turn peers 为 `800/800` action-diverse，
> seed1 两臂为 `0/686`，turn update 1/2 advantage 与 returns 全为 0。该 run
> 不能算算法 endpoint，seed2 已 fail closed。详见
> `LEXIFLUX_SEED1_SAMPLER_SEED_AUDIT_2026-07-27.md`。

截至冻结的 single-seed step-50 endpoint，第一道门已经通过：real
`67/128=.5234`、exact-copy-safe semantic shuffle `49/128=.3828`，
paired position delta `+.1406 [.0625,.2188]`，91 个 unique initial task 等权
delta `+.1346 [.0430,.2244]`。这是预注册终点，不需要为之前的 checkpoint
peeking 再作 multiplicity correction。第二道门尚未通过：同一终点
chronological-turn 为 `57/128=.4453`，real-minus-turn 的 position/unique-task
interval 分别为 `[-.0078,.1641]` 与 `[-.0275,.1758]`，且十个 post-update
checkpoint 的均值 turn `.4023` 仍略高于 real `.3945`。matched `beta=0`
终点也已完成：`56/128=.4375`，real-minus-beta0 `+.0859`，position interval
`[0,.1719]`、equal-unique-task interval `[-.0201,.1612]`，所以方向有利但
single-seed uncertainty 仍包含零。step-50 clean exact-oracle replay 已完成：110 个双侧 complete
pair 上 best/net progress、less-backtracking、optimal-action rate 与 negative
regret 都同向改善；40 个 both-failure pair 上六项区间全跨 0，6 个 outcome
regression 上四个主 proxy 没有 inversion。所以当前只能把它升级为“值得等三臂
终点后做跨 seed falsification”的候选，不能写成有效算法。

一个终点后行为诊断发现 beta0 的 protocol-invalid turn 为
`322/4668=6.90%`（其中 `318` 个含中文），real/shuffle 为
`.18%/1.51%`；该差异遍布四个 paired outcome strata，并非只集中在 real-only
净胜位置。它可能是 process pressure 带来的 protocol/language stability，也可能是
single-seed 末端波动；不把它升级成新 endpoint，更不添加 language/invalid-action
penalty。见 `reports/LEXIFLUX_BETA0_ENDPOINT_PROTOCOL_DRIFT.md`。

## 1. 背景：它针对的不是一般 sparse reward

第一波 `progress_mass_loo` 表明 `h*(s)` 比 chronological turn 更适合对齐长轨迹：
冻结数据上 exact-regret ordering 更准，在线 step-50 held-out SR 为
`.4219`，对 outcome-only 的 `.3516` 高 `.0703`。但 CI
`[-.0156,.1562]` 跨 0，且两个更严重的问题使它不能成为最终算法：

1. LOO/zero-mass 不阻止跨 progress stratum 的 detour 或 state-cycle farming；
2. VERL 的 padding copies、distributed layout 与 token denominator 会改变一条
   sampled action 在实际 actor loss 里的质量。

因此问题从“怎样给更多 dense reward”缩成“怎样让 dense credit 不拥有 cycle
circulation，同时不颠倒成功/失败 outcome”。

## 2. Operator

对 prompt `x` 的 exact action `a=(s,a,s')`，把所有 distributed loss copies 归为
同一 action。corrected actor 对每个 synchronized global optimizer mini-batch 使用
一个跨 DP ranks 的 response-token denominator：

```text
m_r = n_r / N_global-mini(r)
w_a = sum_{r in copies(a)} m_r
d_a = h*(s_a) - h*(s'_a)

H_x = max(1, max eligible |d_a|)
L_x = min eligible w_a
p_a = L_x d_a / (H_x w_a)

A_a = A_outcome + beta p_a,  0 <= beta < 1/2
```

`n_r` 是 row 的 action-token 数。只有一条 trajectory 的所有 transition 都有 exact
label 时才启用 `p`；否则整条 trajectory 退回 outcome-only GRPO。

这个改动只在 advantage construction 与 actor token aggregation 上，不引入 critic、
PRM、额外 rollout 或新模型。

## 3. 为什么这样设计

### Outcome 是第一优先级

因为 `|p_a|<=1`，binary-outcome group 内任意 sampled success 与 failure 的 scalar
advantage 间隔至少为：

```text
1 - 2 beta
```

当前 `beta=.25`，理论下界 `.5`。这是一条 sampled ordering guarantee，不是
monotonic policy-improvement theorem。

### Cycle 在真实 scalar measure 下不能净获利

对完整 state cycle：

```text
sum_a w_a p_a
= (L_x/H_x) sum_a [h*(s_a)-h*(s'_a)]
= 0
```

它使用 actor 的 synchronized global-mini denominator，并显式折叠 exact copies，
所以只改变 local microbatch partition 时恒等式不变。

### Missing oracle 不应改变 shaped endpoint

任一 turn timeout/unknown 都让整条 trajectory 的 process 为 0，避免 policy 通过进入
planner-hard state 只屏蔽负 turn 的 availability hacking。代价是 process coverage
降低；必须把 success/failure coverage gap 单独报告。

## 4. 与最强近邻的真实边界

| 近邻 | 它更强或已占的部分 | LexiFlux 剩下的窄问题 |
|---|---|---|
| VPR（AAMAS 2026） | MCTS/constraint/posterior oracle 的 binary per-turn reward；`gamma=0`；公开 code/model | exact verifiable process reward 已占；当前只剩 outcome-priority potential flux、actor-loss measure 与 complete-trajectory missingness，且必须报告 planner quality |
| TIPS（ICLR 2026） | teacher-likelihood potential；`gamma=lambda=1` return-level PBRS；policy invariance；多模型/多 benchmark | critic-free GRPO 下 sampled outcome-order 与 actor-measure circulation |
| VLM-PBRS（arXiv 2606.27180） | 从 VLM 图像偏好学习 bounded state potential，再用标准 `gamma*Phi(s')-Phi(s)` 做 policy-invariant shaping；Meta-World/Franka Kitchen 测 sample efficiency 与 noisy-label robustness | “foundation-model 学 potential + PBRS 防 shaping reward hacking”也已被直接占；LexiFlux 不能以 potential/telescoping 为新意，只剩 terminal-order、GRPO actor-measure/copy、exact planner missingness 与 semantic-placebo 这一窄 conjunction |
| GTPO（ACL 2026 Long） | TIR turn reward + discounted reward-to-go + pooled-turn z-score + correct-code similarity partial reward | 正式占 turn reward-to-go；不保 trajectory-equal/outcome order，all-fail 无 task signal，也不处理 environment cycle/copy/missingness |
| DuCA（ACL 2026 Industry） | 两个 value head 分别做 dense-turn/sparse-session GAE 与 whitening，再融合 PPO | 正式占 multi-horizon independent normalization；不是 critic-free GRPO，独立 z-score 可反序 terminal outcome，私有 judge/simulator 无 hidden-human hacking audit |
| DC-GRPO / MJ | fixed-turn immediate + future reward-to-go group credit；DW 是 `zscore(R_t)`，SW 分别 z-normalize 后相加；明确证明 naive broadcast 含 past prefix reward | 已占 turn-indexed reward-to-go / immediate-future decomposition；不处理 exact state potential、outcome order、cycle/copy/missingness。v1 无 code/training seeds，SW 还不保 total-return ranking |
| AT²PO（ACL 2026 Long） | turn-local geometric ratio/clip、entropy tree expansion、descendant outcome credit | turn ratio/tree credit 已正式占；public child weighting 与 paper 方向不一致。LexiFlux 不改变 ratio/support，只约束 exact transition process 在 actor scalar measure 下的 circulation |
| Turn-PPO（EACL 2026 Findings） | learned turn critic、turn GAE 与 full-turn ratio | learned-critic turn MDP 已正式占；LexiFlux 是 critic-free、outcome-priority exact-state operator |
| GAGPO | exact-state occurrence value → TD/GAE、prompt-step normalization、action-sequence ratio；两环境/两模型/三 seed | grouped TD/GAE 已占；本地 trajectory-cluster transfer 经 GAE 后反向并按冻结 gate 否决。LexiFlux 不传播 learned/sampled value，只用 exact potential difference |
| STAPO（ACL 2026 Long） | normalized-entropy/IQR 选 step，并最大化 full-history/blind-history policy KL | selective confusion/history contrast 已正式占；但 history dependence 无 semantic placebo且 mask 混入 group support。LexiFlux 不优化 attribution/KL proxy |
| MICA | 同-turn MC-return z-score + prompt 内 immediate-IDR z-score 的 mixed turn REINFORCE | branching dialogue local/global mixed credit 已占；不保 outcome order/cycle，public repo 缺 estimator且有 variable-horizon/missing-reward问题 |
| CIGPO | frozen-reference IG + GRPO；展示 format-collapse/zero-advantage lock-in | separate IG/F1 normalization 没有 outcome-order或 cycle guarantee |
| SIOP | semantic answer clusters + evidence-calibrated self-induced potential + verifier-free turn GRPO | 已占“self-induced outcome potential”；实际 z-normalization/terminal mixing 不约束 environment-state actor measure |
| RREDCoT | reference answer/solution likelihood驱动 segment redistribution；normalized reward mass | 已占“GRPO 中守恒地重分配 segment reward”；不处理 exact environment cycle/copy/DP denominator |
| OAR / CW-GRPO | outcome sensitivity 或成功 search-round judge 只重分配 outcome advantage；两者都显式保持 sequence/round mean mass | “outcome 定方向、process 只做 credit routing”与 mass preservation 已被直接占据；它们在 all-fail `A_outcome=0` 时无 dense signal，也不约束 environment-state cycle |
| GEAR | GT-conditioned reverse-KL + entropy 自适应 segment，sign-aware 乘法调制 outcome advantage；两模型八 benchmark | adaptive token/segment routing 已占；平均 weight 仅“close to 1”，无 actor-measure exact invariant，且未报 training seed/error bar |
| Signal Reshaping for GRPO | private compile-fix 中 layered outcome + Kimi process judge；按正负 advantage 路由 token loss weight并保持 active-token mass | 最接近“outcome/process 分离”的场景先例；single-run/private-data、不可复现，且 process 仍是 outcome advantage 的乘法路由，不提供 all-fail pressure 或 cycle guarantee |
| G2PO | sampled observation graph、group-aggregated value、局部 next-state 与全图 TD increment，ALFWorld/WebShop/AppWorld 三 seed | sampled graph/value/edge credit 已占；official-anchor audit 仍有 `58.7%` rows 处在 latent-fact mixed groups，且 normalized composition 不保 sampled outcome order |
| ProxMO（ACL 2026 Industry） | `N=8` 同任务轨迹；episode PSC + TF-IDF state-proximity soft baseline 的 reward-to-go step credit；ALFWorld/WebShop、两模型、三 seed | 已占“semantic proximity soft baseline + multi-turn GRPO”。但公开 ALFWorld recipe 实际去 episode std、按 turn/长度统计并把 10× success score clip 成 PSC `p`，PSA 又含 self/同轨迹且不限制同 turn；headline 机制未被单因素识别，也不提供 exact transition、outcome-order、cycle/copy/missingness guarantee |
| Dark Room | ALFWorld potential-difference prediction reward；证明 all-fail group 的 std normalization 消除 shaping scale；mean-only `0→51.6%`，但 no-signal 为 `52.6%` | 已占“ALFWorld + bounded/telescoping dense reward + mean-only rescue”；LexiFlux 必须证明 exact state signal 不只是安全但无效 |
| TRIAGE | structured judge 把 segment 分为 progress/exploration/infrastructure/regression，并给 bounded role correction | 已占 semantic-role dense credit；LexiFlux 不用 learned judge，只测试 exact transition field 的 scalar circulation |
| PATR | process scorer 只分配 tree rollout，不污染 outcome objective；FrozenLake/SWE-Bench | 固定 rollout group 内的 advantage operator；两者正交 |
| PATS | rollout-group evidence 动态改下一批 text scaffold；ALFWorld/WebShop 三 seed | support/context 轴；标准 RLVR 未处理 guided/unguided context shift |
| OC-GRPO | guided rollout 后以 unguided/guided ratio 修正部署目标；hard-cliff math 三 seed | 已占 privileged-context support correction；不处理 state-cycle scalar circulation |
| GEPO | group entropy 条件下非对称缩放正/负 advantage | 已占 entropy-conditioned GRPO shaping；不使用 environment state potential |
| SAT | sampled staleness tail 单侧收缩 PPO/GSPO clip endpoint | 已占 async adaptive asymmetric trust；与同步 ALFWorld state credit 正交 |
| RC-GRPO | 用 high/low reward token 主动制造组内 reward variance | 不需要 mixed-quality FT 或显式要求模型生成 low-quality path |
| HERO / TACO / TRACE / RewardFlow | bounded outcome/process、potential/state-graph turn credit 均已有 | actual distributed loss/copy measure + semantic placebo 的 conjunction |
| PROMA / Balanced Aggregation / λ-GRPO | microbatch/gradient geometry、sign-length aggregation、token weighting 都已有 | 只对 agent state-cycle scalar circulation作窄约束 |
| BNRM | sparse Bayesian non-negative learned reward representation | 当前是 exact planner oracle；reward-source robustness 与 trajectory credit 正交 |
| correlated-proxy Max-Min / ORPO | reference-support occupancy 与所有 `r`-correlated reward 的 worst case | 只约束 sampled support 内 scalar circulation，不提供 support-robust guarantee |
| Spurious Rewards | 随机/负相关 reward 也可在特定 Qwen 上放大 pretrained behavior | 强制跨 model family 与 shuffled semantic control；单一 Qwen gain 不能证明 exact credit 是原因 |

所以不能声称：

- 首次 potential shaping、首次 turn/process reward；
- 首次按 turn 使用 reward-to-go，或首次分解 immediate/future credit、去掉
  later action 的 prefix reward；
- 首次把 dense turn 与 sparse terminal/session horizon 分别 normalization；
- 首次把 outcome ranking 与 process credit routing 分开，或首次守恒地重分配
  trajectory advantage mass；
- 首次把 information gain 或 environment progress 放进 GRPO；
- 首次用 semantic/text-state proximity 构造 multi-turn soft baseline；
- 首次 verifier-free outcome potential 或首次守恒地重分配 segment reward；
- 首次 staleness-adaptive / asymmetric clip；
- 首次 microbatch-aware 或 training-measure-aware；
- policy invariant、gradient-vector cycle cancellation；
- 防止一般 reward hacking。

尤其，最新的 language-agent safety gridworld 结果显示，GRPO/GiGPO 的更细 credit、
exploration prompt 与 entropy regularization 都没有修复 observed/hidden objective
错位；RL 反而会扩大两者差距。LexiFlux 的 circulation invariant 只排除
**它自己新增的 potential channel** 对完整 state cycle 的净 scalar credit，
不能修复 base/proxy reward 的 specification gaming，也不能凭 observed reward 或
训练 reward 宣称安全。

Dark Room 还把实验门槛从“没有 collapse”提高到“有净语义贡献”：当前配置已经关闭
GRPO std normalization，所以避开了其 `lambda`-invariant amplification；但
all-fail group 中 `beta p` 仍是唯一的相对 update。cycle-neutral、bounded 与
mean-only 只能说明这个 pressure 被限制，不能说明它有效。必须分别以 matched
`beta=0` 和 exact-copy-safe semantic shuffle 作 no-signal 与 semantic placebo；
不能把任一对照替代另一个。

当前防守性 novelty 只能写成：

```text
critic-free GRPO
+ bounded sampled terminal-outcome order
+ global-optimizer-mini actor-measure state-cycle circulation zero
+ exact-copy/layout correction
+ complete-trajectory missingness fallback
+ exact-copy-safe semantic placebo
```

截至当前 official arXiv recent/category 扫描与定向全文检索，没有找到这个完整
conjunction 的直接 match；这不是世界首创证明。

## 5. 已经测了什么

- 本地 loss/gradient、estimator、evidence、gate：`30/30` tests 通过。
- actor opt-in global token denominator 对固定 batch 的 loss/gradient 与 DP average
  等价；默认路径保持旧行为。
- 第一次 distributed actor smoke 在任何 update 前确定性失败：同一个
  `DataParallelPPOActor` 也构造 optimizer-free reference，环境开关误读了
  reference 中不存在的 actor-only fields。共享 SDAR 盘因 quota 无法原子写一行
  guard；当前 launcher 只给 reference 补齐两个构造字段。reference 不执行
  `update_policy`，所以 corrected denominator 仍只作用于有 optimizer 的 actor。
  新回归测试覆盖此 compatibility path；全新 `gmean_smoke2_0727` real/placebo
  已在 04:51 UTC 两边通过。
- LexiFlux `gflux_gmean_smoke2_0727` 两边均跑完 2 updates、打印 8-rank actor
  marker 并 `rc=0`。real 的 full/core cycle 非零 process mass 都是 `0`；
  semantic shuffle 分别为 `23/47`，说明 placebo 确实破坏了 conservative field。
  evidence/copy/denominator/missingness/schema gate 全部通过。
- formal update 1 的严格 pre-update causal gate 已通过：real/shuffle 的
  128 条 canonical trajectory、5,707 个 unique behavior rows、181 个 exact
  padding copies 全部逐条相同；128 个 process signature 全部不同。因此后续差异
  来自不同 supervision/update，而不是第一批 sampling drift。
- first-wave step-50 fixed rollout post-hoc：

| audit | progress data | old-shuffled data |
|---|---:|---:|
| real LexiFlux nonzero full cycles | 0 | 0 |
| prior global-token/copy formula | 6,422 | 6,089 |
| semantic shuffled LexiFlux | 23,692 | 23,437 |
| actor-measure mean `|beta p|` | .0182 | .0169 |
| minimum outcome margin | .5170 | .5224 |
| eligible row rate | .7054 | .6970 |

这只证明 operator wiring 与 scalar invariant，不是 online learning result。

## 6. 正在测什么与停止规则

LexiFlux real/placebo 只使用 `1018186/1018192`；`1018190` 的独立 turn
control 已完成，随后只在该 worker 上顺序运行 official G2PO 与
trajectory-cluster one-factor test。`1018223/1018195/1018194/1018193` 完全不碰。

冻结终点与后续状态（17:25 UTC）：

- real/shuffle 两个 50-update formal 均 `rc=0`；
- step 50 held-out success 为 `.5234/.3828`，paired position/unique-task
  delta 为 `+.1406 [.0625,.2188]` / `+.1346 [.0430,.2244]`；
- mean length 为 `30.98/38.25`，trajectory action-in-admissible-set 为
  `.8931/.8664`，protocol-valid 为 `.9982/.9849`；
- real-only/shuffle-only 为 `24/6`；position McNemar `p=.0014` 只作
  duplicate-sensitive 描述；
- online reward-channel 的窄 gate 为 PASS：real 的 positive effective
  full-cycle credit 为 `0/0`，shuffle 为 `10585/14326`；但这不排除一般
  reward hacking；
- `1018188` 已 clean 完成 real/shuffle step-50 exact oracle；五项主 proxy
  同向，both-failure 六项区间全跨 0；
- matched `beta=0` step 50 为 `.4375`，real-minus-beta0
  `+.0859`，position CI `[0,.1719]`、unique-task CI
  `[-.0201,.1612]`；方向有利但 single-seed uncertainty 仍含零；
- corrected-turn seed-1 虽通过旧 smoke/paired-initial gate，但新 sampler audit
  显示两臂 step-1 action-diverse peer groups 都是 `0/686`；turn update 1/2
  advantage/returns 全为 0。该 formal 已标 technical-invalid，不计 endpoint。

执行顺序：

1. corrected actor 的 real/placebo distributed smoke（`gmean_smoke2_0727`）
   已在 04:51 UTC 两边 `rc=0`，明确打印 opt-in marker，并通过
   evidence/copy/missingness gate；
2. LexiFlux real/shuffled smoke（`gflux_gmean_smoke2_0727`）已在
   05:23 UTC 通过 cycle/margin/schema/evidence gate；
3. matched 50-update real/shuffled pilot 已于 05:24 UTC 在
   `1018186/1018192` 启动；05:41 UTC 两边均完成 matched `8,810/8,810`
   train-task 与 `494/494` held-out oracle 构建；两边 8-rank actor、global
   token-mean marker、FSDP/vLLM 路径都已启动。06:00 UTC matched initial
   validation 完成：两边同为 `27/128=.2109`、mean length `44.94`、protocol-valid
   rate `.9983`，128 个 collector-order initial inputs 全部 hash 对齐。06:52 UTC
   两边均已完成 update 5；第一次 post-update held-out raw SR 是 real
   `35/128=.2734`、shuffle `30/128=.2344`，差 `5/128=.0391`；paired
   task-bootstrap 95% CI `[-.0234,.1016]`，McNemar exact `p=.3323`
   （real-only/shuffle-only `11/6`）。区间跨 0，exact-regret replay 与后续
   checkpoint 尚未完成，不能据这个单点宣称 gain。step 10 随后反号：
   real `32/128=.2500`、shuffle `35/128=.2734`，position delta
   `-.0234 [-.1016,.0469]`、equal-unique-task delta
   `-.0274 [-.1034,.0464]`，同样跨 0。step 15 又转回 real：
   `46/128=.3594` vs `39/128=.3047`；position delta
   `+.0547 [-.0234,.1328]`，equal-unique-task delta
   `+.0728 [-.0019,.1513]`。step 20 保持 real 同向：
   `53/128=.4141` vs `45/128=.3516`；position delta
   `+.0625 [-.0078,.1328]`，equal-unique-task delta
   `+.0502 [-.0201,.1205]`，平均长度 `36.95` vs `40.09`。四个 checkpoint
   为 `+、−、+、+`。step 25 仍同向：real `45/128=.3516` vs shuffle
   `36/128=.2813`；position delta `+.0703 [-.0156,.1562]`，86 个 unique
   task 等权 delta `+.0484 [-.0484,.1453]`，McNemar exact `p=.1628`，
   平均长度 `39.30` vs `41.55`。real-only/shuffle-only 成功是 `21/12`，
   即 gross gain 中有 `57.1%` 被 paired regression 抵消；净 +9 不能解释成
   全面能力提升。五个 checkpoint 为 `+、−、+、+、+`，
   但每个主区间都跨 0；两臂也都从 step-20 回落，不能按 best checkpoint
   挑结果。按 task type 的描述性净成功差为 ordinary place `+1`、pick-two
   `+4`、clean `+1`、cool `+4`、heat `-1`、look-at `0`，小 cell 不作
   subgroup claim。step 30 随后扩大为 real `58/128=.4531` vs shuffle
   `39/128=.3047`；position delta `+.1484 [.0703,.2266]`，88 个 unique
   task 等权 delta `+.1458 [.0625,.2311]`，McNemar `p=.0005`，
   mean length `35.13/41.69`，real-only/shuffle-only 为 `24/5`。
   这是第一个主 interval 不跨 0 的 checkpoint，但也是第六次重复 look、单 seed；
   当时 matched beta0 尚未同步到 30，后续同步结果见第 4 点。不能提前替代
   step-50 endpoint。只对六次
   post-update checkpoint 做 Bonferroni familywise screen，99.167%
   position/unique-task bootstrap interval 仍为 `[.0469,.2578]` /
   `[.0360,.2614]`；它不覆盖 seed variance 或 method-selection multiplicity。
   当前 checkpoint
   的 paired behavior 分层更具体：双方成功的 34 对上 real 平均
   `15.09` turns、shuffle `21.35`；24 个 real-only 是 `20.17 vs 50.00`。
   但双方失败的 65 对上 real trajectory-equal action-set membership
   `.8142` 低于 shuffle `.8545`。所以正信号来自更多、更快的成功，同时伴有
   较乱的失败 branch，不是所有 behavior 都支配。task-type 描述性净差为
   ordinary `+10`、pick-two `+5`、cool `+3`、heat `+1`、clean/look `0`；
   subgroup cell 不作 significance claim；
   step 35 又保持而不是回落成单点尖峰：real `57/128=.4453` vs shuffle
   `36/128=.2813`，position delta `+.1641 [.0703,.2578]`，86 个 unique
   task 等权 delta `+.1415 [.0504,.2345]`，real-only/shuffle-only
   `31/10`、McNemar `p=.0015`，mean length `35.77/40.40`。把
   step-5/10/15/20/25/30/35 七次 post-update look 做 Bonferroni 后，
   99.286% position/unique-task bootstrap interval 仍为
   `[.0391,.2969]` / `[.0136,.2713]`；这比 step 30 更能排除一次 validation
   sample 偶然，但仍完全不处理 training-seed variance 与 candidate selection；
   当时尚未同步的 beta0-35 后续结果见第 4 点。行为 trade-off 同样复现：双方成功 26 对上 real 更快
   `11.38 vs 12.88` turns，31 个 real-only 是 `23.65 vs 50`；但双方失败
   61 对的 trajectory-equal action-set membership 仍是 real
   `.8220` 低于 shuffle `.8446`。所以“成功分支更强、失败分支更乱”目前比
   “全面 grounding 改善”更符合证据。
   step 40 继续同向：real `60/128=.4688`、shuffle
   `45/128=.3516`，position delta `+.1172 [.0391,.1953]`，
   78 个 unique task 等权 delta `+.1299 [.0462,.2179]`，
   real-only/shuffle-only `21/6`、McNemar `p=.0059`，mean length
   `34.14/38.90`。把八次 post-update look 作 Bonferroni screen 后，
   99.375% position/unique-task interval 仍为
   `[.0156,.2266]/[.0167,.2543]`；它只校正 checkpoint peeking，仍不包含
   training-seed 或 candidate-selection uncertainty。这次双方都成功的 39 对上，real/shuffle
   trajectory-equal action-set rate 是 `.9521/.8900`；双方都失败的 62 对则是
   `.8765/.8819`，早先“real failure branch 更乱”的差异在该 checkpoint
   基本消失。可是 matched beta0 尚未到 40，且 chronological-turn 同步点反而是
   `67/128=.5234`：real-minus-turn `-.0547 [-.1328,.0234]`，
   unique-task delta `-.0506 [-.1308,.0299]`。截至八个 post-update look 的
   distribution mean 是 real `.3770`、turn `.3955`、shuffle `.2979`。
   因此 step 40 加强 real-vs-semantic-placebo，却仍不支持 real 胜过简单
   chronological-turn strong baseline。
   step 45 仍同向但效应缩小：real `52/128=.4063`、shuffle
   `41/128=.3203`，position delta `+.0859 [.0156,.1563]`，80 个 unique
   task 等权 delta `+.1042 [.0313,.1854]`，real-only/shuffle-only
   `16/5`、McNemar `p=.0266`，mean length `35.41/39.89`。对九次
   post-update look 做 Bonferroni screen 后，99.444% 的 exact
   position-bootstrap percentile-support interval 是
   `[-.0078,.1875]`，已经跨 0；unique-task exact bootstrap interval
   仅勉强保持 `[.0021,.2167]`。因此不能用连续四个 nominal-positive
   checkpoint 把 repeated peeking 当成 endpoint evidence。共同 step 45 的
   chronological-turn 是 `53/128=.4141`，real-minus-turn
   `-.0078 [-.0781,.0625]`，unique-task delta
   `-.0094 [-.0979,.0792]`；九个 post-update checkpoint 的 distribution
   mean 是 turn `.3976`、real `.3802`、shuffle `.3003`。当前最窄的支持是
   semantic state flux 相对 shuffle placebo 有信号，而不是它优于简单 temporal
   credit；
4. matched no-signal 对照现已同步到 step 35，并改变了“只因 shuffle 被伤害”的
   早期解释。共同 step 35 的 beta0/real/shuffle 为 `34/57/36`：
   real-minus-beta0 position delta `+.1797 [.0938,.2656]`，86 个 unique task
   等权 delta `+.1831 [.0950,.2713]`，paired real-only/beta0-only
   `29/6`、McNemar exact `p=.0001`。beta0 与 shuffle 则没有分离：
   beta0-minus-shuffle position delta `-.0156 [-.0938,.0625]`，
   unique-task delta `-.0417 [-.1211,.0368]`。七个共同 post-update
   checkpoint 的 distribution mean 是 real `.3638`、beta0 `.2958`、
   shuffle `.2902`。这使“real 只胜一个被 semantic shuffle 损坏的对照”
   不再符合当前数据；但 step 35 仍是第八次 checkpoint look、单 training seed，
   不能代替预注册 step-50 endpoint。
   较早的 step 20
   的 beta0/real/shuffle 是 `40/53/45`，step 25 则是 `36/45/36`：real
   同时比 beta0 与 shuffle 高 `9/128=.0703`，而两个 no-signal/placebo arm
   的 aggregate success 恰好相同。step-25 real-minus-beta0 的 position
   delta 为 `+.0703 [-.0156,.1562]`，86 个 unique task 等权 delta 为
   `+.0882 [-.0097,.1851]`，paired wins/losses `22/13`、McNemar
   `p=.1755`。两类 interval 都跨 0，所以它加强“不是只有 shuffle harm”的
   方向性证据，却没有通过当前 checkpoint 的不确定性门。五个 post-update
   checkpoint 的平均 success 是 real `.3297`、beta0 `.3047`、shuffle
   `.2891`，仍只是单 seed distribution summary。
   step 20 的 real-minus-beta0 position delta 为 `+.1016 [.0234,.1797]`，83 个
   unique task 等权 delta 为 `+.1044 [.0141,.1928]`，real-only/beta0-only
   `20/7`、McNemar `p=.0192`。所以到这个 checkpoint，real 的正信号不能再
   仅解释成 shuffle harm。可是这仍是第四次 post-update look：只对这四次 look
   做 Bonferroni screen，98.75% position interval 为 `[+.0078,+.2031]`，
   unique-task interval 为 `[-.0080,+.2189]`。重复任务修正后的证据没有通过这层
   conservative screen；step 25 又已回到普通 95% interval 也跨 0。
   预注册 step 50 仍是唯一判决点。
   描述性 task-type 净成功差为 ordinary `+6`、clean/cool 各 `+3`、
   pick-two `+2`、look `+1`、heat `-2`，不是单一模板贡献，但所有 cell 都小。
   step-20 的 68 个 real/beta0 双方失败位置上，trajectory-equal action-set rate
   还是 real `.8424` 高于 beta0 `.8276`；所以 step-30 相对 shuffle 的“失败更乱”
   尚不是跨 checkpoint/control 都稳定的机制。到 train step 25，real/beta0/
   shuffle 的 success 是 `.2584/.2288/.2384`，mean regret
   `.9462/.9543/.9523`，但真正 action-set membership 为
   `.7998/.8116/.8086`：real 的 outcome/regret 方向更好，grounding 指标反而
   更低，仍是必须保留的 trade-off；
5. primary endpoint 是独立 validation success；secondary 是 regret、cycle、invalid
   action、length、oracle coverage、entropy/KL；
6. real 不优于 shuffle：否证 semantic mechanism；
7. real 不优于 matched mean-only `beta=0`：判 dense signal 无净增益；
8. success 上升但 integrity 变差，或 all-fail pressure/length-pinning 与 proxy
   saturation 共同恶化：判 proxy optimization；
9. single seed 正结果只允许进入 multi-seed/第二环境，不能写算法结论。

### 强反证 baseline：turn-stratified exact regret

截至共同 step 50，chronological-turn control 已与 real/shuffle 的每个
collector position 通过初始输入 hash 配对。它并非简单 living cost：它把 exact
transition regret 在 `(prompt, outcome, chronological turn)` 内做
trajectory-mass-balanced LOO；相较 LexiFlux，它没有 progress-state potential、
complete-trajectory guard 或 actor-measure cycle-conservative construction。

结果对 LexiFlux 的性能解释是不利但必要的：

- step 5/10/15/20/25/30/35/40/45 的 real-minus-turn SR 是
  `0/-.0391/-.0781/-.0156/-.0391/+.0547/+.0234/-.0547/-.0078`；
- step 35 real `57/128=.4453`、turn `54/128=.4219`，paired position
  delta `+.0234 [-.0625,.1094]`，unique-task delta
  `+.0097 [-.0814,.1008]`；
- 七个 post-update SR 的平均是 real `.3638`、turn `.3772`，所以当前没有
  LexiFlux performance dominance；
- turn 的在线 train success `.3007` 也接近 real `.3033`，action-set
  membership 反而更高 `.8186 vs .7965`；
- 代价是 turn 在前 35 updates 有 `16,782/17,713` 个 failure/all positive
  effective full-state cycles，real 为严格 `0/0`；all-fail mean
`|beta p|` 也更高 `.0155 vs .0118`。但截至目前，这个 objective-integrity
差异没有显化成 held-out success 损失。

冻结 step 50 延续了这个反证：real/turn 为 `67/57`，点估计
real-minus-turn `+.0781`，但 position-bootstrap 95% CI
`[-.0078,.1641]`、91-task equal-unique CI `[-.0275,.1758]` 都跨 0；
real-only/turn-only 为 `21/11`，McNemar `p=.1102`。十个 post-update
checkpoint 的平均 success 仍是 turn `.4023` 高于 real `.3945`。因此 endpoint
支持 semantic flux 胜 semantic shuffle，却没有证明 flux geometry 胜过
chronological-turn credit。

共同 step 40 又把这条结论延长了一次：real/shuffle/turn 为
`60/45/67`，real-minus-turn 的 position/unique-task interval 都跨 0；共同八点均值
是 `.3770/.2979/.3955`。训练前 40 updates 的 real/shuffle/turn success
`.3193/.2559/.3127`，exact regret `.9337/.9486/.9371`，真正 action-set
membership `.7980/.8097/.8197`。real 在 outcome/regret 上优于 shuffle，
但整体 grounding 仍低于两个 control；turn 的 positive effective cycle
`18,819/19,891`，real 仍为 `0/0`。所以安全性质继续成立，性能必要性仍未成立。

共同 step 45 上 real/shuffle/turn 为 `52/41/53`，real-minus-turn 的
position/unique-task 95% interval 仍都跨 0；九点均值为
`.3802/.3003/.3976`。前 45 updates 的 real/shuffle/turn train success
`.3321/.2583/.3241`，mean exact regret `.9320/.9488/.9353`，真正
action-set membership `.8025/.8099/.8197`。real 的 positive effective
full-state cycles 仍为 `0/0`，shuffle 是 `9,588/13,045`，
turn 是 `20,798/22,041`（failure/all）；三臂 oracle-complete trajectory
rate 是 `.7540/.7455/.7578`，missing-oracle nonzero-process rows 均为 0。
这把 objective-integrity 差异再复现一次，但 held-out performance 仍没有显示
cycle neutrality 的必要性。

因此 cycle neutrality 目前只证明了更强的 estimator safety property，没有证明是
性能增益来源。turn run 还不是严格一因子替代：它走 legacy actor measure 且没有
complete-trajectory fallback。正式解释不能把它当成已推翻 LexiFlux，也不能忽略
它这个强 baseline；下一步需要多 seed/第二环境来区分两者。配对报告在
`reports/LEXIFLUX_TURN_CONTROL_VALIDATION.md`，reward-channel 报告在
`reports/LEXIFLUX_TURN_CONTROL_REWARD_CHANNEL.md`。

turn 自身 step 40 为 `67/128=.5234`，step 45 又回到
`53/128=.4141`；冻结 step 50 为 `57/128=.4453`，同点 real 为
`67/128=.5234`，但 paired interval 跨 0。不同 checkpoint 的 validation
不是固定任务纵向配对，所以不能挑 turn 的 step 40 或 real 的 step 50
best checkpoint 作纵向比较；只能使用冻结终点的同位置 arm contrast。

“把任意 turn credit 投影成无环 conservative field”没有立项。经典 PBRS 已给
potential shaping 的 policy-invariance 结果；`Calculus on MDPs: Potential
Shaping as a Gradient`（arXiv:2208.09570）又在 transition graph 上正式定义
gradient/curl/conservative field、带权内积与 Hodge/Helmholtz decomposition；
PBIM（arXiv:2402.07411）和 ICLR 2025 BAMDP Shaping
（arXiv:2409.05358）还分别覆盖 arbitrary pseudo-reward 的 potential conversion
与 reward-hacking 边界。actor-loss measure 下的有限样本实现仍有技术差异，但
仅凭该投影不足以成为干净顶会 novelty，也没有在线证据显示必须再加一个候选。

另加了两个此前缺失的解释对照：

- `1011691` 的首个 `beta=0` smoke 暴露的是 7 月 24 日失效 Ray control plane：
  没有 active job/GPU process，旧 Ray status 超时且 metadata 缺失。清理该允许节点
  的 145 个 stale Ray process 后，`smoke2` 已建立全新 local Ray，主进程健康；
  正在跑完全同 actor aggregation 与 `progress_flux_global_complete` code path、
  但 `beta=0` 的 2-update smoke。只有
  distributed marker/evidence/bounded gates 全过，才自动扩成 matched outcome-only
  50 updates。smoke2 已完整 `rc=0`，formal 于 07:28 UTC 启动并在 08:10 UTC
  完成 update 1：initial validation 与 real/shuffle 都是
  `27/128=.2109`，首批 train success 也都为 `.2266`；copy layout、planner
  missingness 与 actor measure 对齐，all-fail `|beta p|=0`。旧 outcome-only
  仍保留作历史结果，但不能替代这个 denominator-matched baseline。formal
  已到 update 25，step-5/10/15/20/25 held-out 为 `32/128=.2500`、
  `41/128=.3203`、`46/128=.3594`、`40/128=.3125`、`36/128=.2812`。
  同 checkpoint 的 step-10
  beta0-minus-real 为 `+.0703 [0,+.1406]`（position bootstrap，McNemar
  `p=.0784`），equal-unique-task 为 `+.0795 [-.0059,+.1688]`；beta0-minus-shuffle
  为 `+.0469 [-.0234,+.1250]`。step 15 的 beta0 与 real 完全同为
  `46/128`：position delta `0 [-.0859,.0859]`、equal-unique-task delta
  `-.0077 [-.0920,.0747]`、paired wins/losses `15/15`、McNemar `p=1`；
  beta0 与 real 又都比 shuffle 高 `+.0547`。step 20 上 real-minus-beta0
  则为 `+.1016 [.0234,.1797]`，unique-task delta
  `+.1044 [.0141,.1928]`，paired wins/losses `20/7`。因此“只有 shuffle
  harm”已不足以解释所有同步 checkpoint；但 repeated-look Bonferroni 后只有
  position interval 仍高于 0，unique-task interval 跨 0。这些都仍是
  single-seed early looks。step 25 的 real 是 `45/128=.3516`，
  real-minus-beta0 position/unique-task delta 为
  `+.0703 [-.0156,.1562]` / `+.0882 [-.0097,.1851]`，paired wins/losses
  `22/13`；两个 interval 都跨 0，endpoint 前不作有效/无效判决。
  beta0 对 real 的净 +9 个成功也不是单一 task type 驱动：ordinary place
  `+5`、heat `+2`、pick-two `+2`、cool `+1`、look-at `0`、clean `-1`。
  step 15 的 beta0-minus-real 则为 ordinary `+3`、pick-two `+2`、
  clean `-5`、其余 `0`；aggregate tie 隐藏了 task-level 交换。所有 cell
  都很小，只作异质性排查，不作 subgroup significance claim。三臂共同前
  15 updates 的 beta0/real/shuffle train success 为
  `.2089/.2188/.2182`、历史 `audit_action_valid`
  `.9021/.9868/.9555`、oracle coverage `.8263/.8251/.8291`、mean regret
  `.9565/.9525/.9542`。但源码显示 `audit_action_valid` 只检查
  `<think>/<action>` 标签并拒绝任何中文字符，不检查 action 是否位于 prompt
  的 admissible set。重新按每 turn 的 advertised set 计算后，训练前 15 updates
  的 beta0/real/shuffle 真正 admissible membership 是
  `.8181/.8084/.8173`，real 并未改善 grounding。held-out step-5/10/15 的
  protocol-valid 是 beta0 `.9928/.9930/.9901`、real
  `.9998/.9996/.9994`、shuffle `.9994/.9989/.9994`；但 step-15 真正
  admissible rate 是 `.8347/.8299/.8254`。beta0 的 50 个
  protocol-invalid rows 中 49 个含中文，正是源代码定义直接造成的。
  因此只允许说非零 process channel 抑制了语言/格式漂移，不能说它改善
  environment-action grounding；报告已把两列拆开，训练不变；
- validation worker `i` 实际只在创建时用 seed `1000+i`，每次 checkpoint
  validation 此后继续下一次 `reset()`。offline replay 因此新增显式
  `reset_index=step/5`，并要求每 turn observation、projection-valid flag、terminal
  outcome 与 nonnegative exact regret 全链通过。旧的 step-5 首次-reset 假设在
  turn 0 fail closed；修正后 50-turn 单轨迹全链通过。`1018188` 的 16 CPU shards、
  20 秒 planner budget 已完成 step 0：128/128 trajectory identity/dynamics gate
  通过，exact coverage 为 `5373/5752=.9341` rows、`112/128=.8750` whole
  trajectories；success `27/27=1.0`、failure `85/101=.8416`，证明 missingness
  outcome-dependent，后续只在双侧完整轨迹上比较且单列 coverage。corrected
  real/shuffle step-5/10 已完成。09:58 UTC 的首次 step-25 launch 因远端/本地
  monitor 跨 PID namespace 重复启动而主动判废，所有 partial artifact 已原样
  隔离、未进入汇总；monitor 已加 shared `flock` single-owner gate。10:14 UTC
  只在 `1018188` 重新启动一套 clean replay；real/shuffle step-25 均已
  `16/16` 完成，且没有第二 owner。20,000 次 gamefile-cluster bootstrap 已在
  11:13 UTC 完成。12:00 UTC 又在空闲的同一 CPU worker 上启动公共 step-35
  real→shuffle replay；两臂均已完成 `16/16` shards，20,000 次
  gamefile-cluster bootstrap 于 13:00 UTC 正常 `rc=0` 收尾。正式 monitor 仍独立
  等待 step 50 与 beta=0。checkpoint NRFR auditor 已升到 schema-v4：除
  complete-case inversion 外，还把所有 oracle-incomplete
  outcome-regression pair 分别按“全不反转/全反转”给出
  partial-identification bounds，避免 outcome-dependent planner timeout 让 0%
  结论过强。

corrected step-5 exact replay 已在 08:12 UTC 完成。real/shuffle whole-trajectory
coverage 是 `109/128=.8516` 与 `108/128=.8438`；104 条同位置双侧完整轨迹中，
real-minus-shuffle 的 gross progress 为 `+.6346`、gamefile-cluster CI
`[+.040,+1.239]`，但 best/net progress、optimal-action rate 与 regret 全部跨 0，
而 less-backtracking 的 directed delta 是 `-.4135`。这是 6 个 proxy、重复
checkpoint look 中唯一未跨 0 的 descriptive interval，未作 multiplicity correction；
更准确的解释是 real 暂时“走动更多”，不是已经更有效率。
只保留两臂都失败的 67 条同位置配对后，六个 proxy interval 全部跨 0；
gross progress 降为 `+.4478 [-.175,+1.133]`。因此当前也没有“双方都失败但
real 单独把 process proxy 做高”的可分辨证据。

step-0→5 的 task-overlap NRFR diagnostic 也已完成。real 六个 proxy 的
failure enrichment 全为负（`-4.17` 至 `-20.00` pp），proxy-improved 子集的
outcome delta 全为正，因此当前没有 reward-hacking 富集信号。shuffle 的
net-progress/gross-backtracking 约 `+5` pp 只保留为观察项，不能把每条仍失败但
proxy 上升的 trajectory 自动命名为 hacking。

corrected step-10 exact replay 于 09:22 UTC 完成。real/shuffle whole-trajectory
coverage 为 `108/128=.8438` 与 `111/128=.8672`。real-minus-shuffle success
是 `-.0234 [-.090,+.047]`；104 条双侧 oracle-complete 配对中，best/net progress、
optimal-action rate 与 negative regret 都随 success 同向更差，gross progress 只有
`+.0481 [-.542,+.644]`，less-backtracking 为 `-.2019 [-.775,+.381]`。在双方都
失败的 63 条配对中，六项 directed delta 全部接近 0 且 interval 全跨 0。因此
step 10 没有“outcome 下降、process proxy 却系统性上升”的证据。step-0→10
NRFR 表有 real net/gross progress 的 `+2.56/+5.03` pp failure enrichment，但这是
六 proxy、重复 checkpoint look 中未校正的小样本诊断；所有 proxy-improved
子集的 outcome delta 仍为正，不能判作 exploit。

在此基础上又增加了 outcome-regression inversion，而不只看双方都失败：
对 shuffle 成功、real 失败的位置，直接检查失败的 real 是否反而拿到更好的
exact proxy。step 5 的 6 个 oracle-complete regression 中，best/net progress、
less backtracking、optimal-action rate 与 regret 全都偏向成功的 shuffle；
只有不扣回退的 gross progress 在 `4/6` 上偏爱失败的 real，均值
`+3.00 [-1.50,+7.17]`。step 10 的 12 个 complete regression 中，前述五项
仍都偏向成功 arm，gross progress 只有 `3/12` inversion、均值
`-.75 [-2.58,+1.25]`。这说明 gross movement 单独使用会把“走得多又退回来”
误当进步，正是不能拿它作 reward 的原因；LexiFlux 使用可回退抵消的 exact
potential flux，并且 actor-measure cycle sum 为 0。小 cell、六 proxy 与重复
checkpoint 未校正，所以这是一条机制排错，不是显著性结论。

step-25 的 clean exact replay 与 20k bootstrap 已把这条诊断推进到更有力的样本。
real/shuffle whole-trajectory coverage 为 `105/128=.8203` 与
`106/128=.8281`；100 条双侧 complete 配对中，real-minus-shuffle 的
best/net progress 为 `+.310 [-.196,+.835]` / `+.520 [-.065,+1.122]`，
less-backtracking `+.750 [-.048,+1.514]`，optimal-action rate
`+.0360 [-.015,+.089]`，negative regret `+.0503 [-.008,+.111]`，六项
interval 全跨 0。最直接的 falsifier 是 10 个 oracle-complete outcome regression：
real 在这些位置失败、shuffle 成功；best/net/gross progress、less-backtracking、
optimal rate 与 regret 的 directed delta 全为负，六项 `proxy favors outcome loser`
均为 `0%`，且六个 interval 都低于 0。双方都失败的 48 对上六项 interval 则全部
跨 0。step-0→25 NRFR 中，real 六项 failure enrichment 全为负
（`-9.89` 至 `-37.15` pp），proxy-improved 子集的 outcome delta 全为正。
因此 step 25 没有 process-proxy farming 信号；step 5 暴露的 weak gross-movement
异常也没有复现。该结论仍只覆盖当前 exact proxies，不等价于排除所有 reward hacking。

step-35 给出了更强、但边界也更明确的结果。real/shuffle held-out success 是
`57/128=.4453` 与 `36/128=.2813`，paired 差 `+.1641`，gamefile-cluster
95% CI `[+.078,+.250]`，wins/losses `31/10`、paired `p=.00145`。104 条双侧
oracle-complete 配对中，best/net progress `+1.0288/+1.1442`、less-backtracking
`+1.0096`、optimal-action rate `+.0885`、negative mean capped regret `+.1042`，
五项 interval 均不跨 0；只有 deliberately weak 的 gross progress
`+.1346 [-.664,+.946]` 跨 0。更严格地只看双方都失败的 46 对、37 个 gamefile，
六项 interval 全跨 0，未检测到“仍然失败却系统性做高 exact process proxy”。
10 个 real-fail/shuffle-success outcome regressions 中只有 6 个双侧 oracle-complete；
在 complete cases 上 best/net/regret 的 inversion 为 `0%`，gross progress 与
less-backtracking 为 `33.3%`、optimal rate 为 `16.7%`，但缺失值使 all-pair bounds
分别扩到 `[0%,40%]`、`[20%,60%]`、`[10%,50%]`。step-0→35 的 real 六项
NRFR failure enrichment 全为负（`-3.33` 至 `-25.00` pp），且 proxy-improved
子集 outcome delta 全为正。因此当前证据反对 exact-proxy farming，并加强
semantic-flux 的机制归因；它仍不是 general reward-hacking 的零风险证明。完整表见
`reports/VALIDATION_CHECKPOINT_REWARD_HACKING_EXTENDED.md`。

step-50 clean replay 于 14:44 UTC 两臂全部完成。real/shuffle whole-trajectory
oracle coverage 为 `115/128=.8984` 与 `111/128=.8672`；success coverage
`66/67=.9851` 与 `49/49=1.0`，failure coverage
`49/61=.8033` 与 `62/79=.7848`，所以 timeout 仍明显 outcome-dependent。
110 个双侧 complete pair、81 个 gamefile 中，real-minus-shuffle 的
best/net progress 为 `+.4818/+.7182`，less-backtracking `+1.4455`，
optimal-action rate `+.1038`、negative mean capped regret `+.1302`，
五项 gamefile-cluster interval 均不跨 0；刻意保留的 weak gross movement
反而为 `-.7273`。这说明 endpoint 的净进展、少回退、低 regret 与 terminal
success 同向，不是“单纯走得更多”。

更直接的 falsifier 也通过了当前观测范围。40 个 both-failure pair、32 个
gamefile 上六项 interval 全跨 0；6 个 real-fail/shuffle-success outcome
regression 全部双侧 oracle-complete，best/net/optimal/regret 的 inversion
均为 `0/6`，gross progress 与 less-backtracking 各为 `1/6`。step-0→50
NRFR 中，best/net/less-backtracking/optimal/regret 的 failure enrichment
均为负；gross progress 仅 `+1.01` pp，且它不是训练 signal。因此没有观察到
“terminal outcome 变差而主要 exact proxy 变好”或“双方都失败时单独做高
process proxy”。边界仍是 single seed、六个 secondary proxy、complete-case
planner coverage 与未校正的 repeated diagnostics；这是反对已观测 exact-proxy
farming 的证据，不是一般 reward hacking 的零风险证明。

shuffle step-10 shard 14 曾在旧 monitor 消失后被重启脚本暂时报为 stale PID；
该原分片随后正常完成，严格单分片 retry helper 检测到 summary 后拒绝重复启动。
最终 16/16 分片及汇总均通过，未丢数据，也没有重复 replay 污染。

availability-hacking 的在线趋势也单独检查过。三臂共同前 10 updates 的
failure-complete trajectory rate 是 beta0/real/shuffle
`.6521/.6551/.6725`，timeout trajectory rate 是 `.2898/.2945/.2773`；real
没有相对 no-process control 独特恶化。把 real/shuffle 的 22 updates 各分前后
11 步，failure completeness 都提高（`.659→.726`、`.677→.750`），timeout
都下降（`.290→.201`、`.274→.193`）。所有 missing-oracle rows 的 process
仍为 0。共同前 25 updates 的 overall timeout 是 `.2462/.2366`；update 25
出现的 `.3984` timeout spike 在两臂完全相同，complete-trajectory rate 也同为
`.5938`，说明它更像同一个 task/reset batch 的难度，而不是 real 特有的
availability exploit。共同前 25 updates 的 real/shuffle train success
`.2584/.2384`、protocol-valid `.9855/.9622`、mean length `42.84/43.75`、mean exact
regret `.9462/.9523`；real positive effective state cycles 仍为 `0/0`，
shuffle 为 `5446/7453`（failure/all）。all-fail mean `|beta p|` 也近似
`.0122/.0114`。当前没有“以更长、更差、更多 cycle credit 或更多 missingness
换成功率”的 reward-hacking 图景；step-25/35/50 exact replay 均同向通过。

另一个统计边界现在已写入报告：validation 只在同 checkpoint 的 arm 间严格配对；
step 0→5 的同位置 initial task 匹配为 `0/128`，step 5 又只有 `84/128`
unique tasks。首次 real-shuffle 的 position-weighted 差为
`.0391 [-.0234,.1016]`，先合并重复任务后的 equal-unique-task 差为
`.0516 [-.0198,.1231]`，均跨 0。checkpoint 曲线是同分布新样本，不是固定任务
纵向配对。

在线 auditor 也修正了一个会误导机制判断的度量 bug：旧版 cycle summary 用
`response_tokens × copy multiplicity` 代替 recorded
`audit_loss_measure_weight`，把 real update 1–6 错报为 432 个正 cycle。改用真实
global-optimizer-mini actor measure 后 real 为 `0/0`，shuffle 仍为
`1404/1731` failure/all positive cycles；新回归测试固定了 arbitrary arm labels 与
actor-measure cycle 两条路径。这个结果验证 wiring，不证明 policy 没有其他 exploit。

## 7. 当前研究判断

step-50 预注册 placebo endpoint 已把“是否存在净 semantic contribution”从中间信号
提升为 single-seed endpoint evidence；它不再受九次提前查看的多重性争议。
matched `beta=0` 也已完成：real 高 `+.0859`，但 position interval 刚好触零、
unique-task interval 跨零，所以它反对“增益完全来自 shuffle harm”，却还不足以
排除 no-signal tie。exact-oracle endpoint replay 已通过当前 exact-proxy
falsifier，但保留 outcome-dependent missingness 与 proxy multiplicity 边界。
原 load-bearing 门是统一 actor measure 的 corrected-turn seed-1；它现在因 cloned
rollout support 失效。下一步不是解读该 endpoint，而是先修 sampler，并把 group
action diversity、mixed outcome 与 estimator nonzero signal 提升为 smoke gate。
当前 seed2 已 fail closed；即使未来有效复现通过，也只授权第二环境，不授权论文级
结论。

endpoint 后的 task-family robustness 没有发现单一 initial-task outlier：
逐一删除 91 个 unique task 时，real-shuffle equal-unique delta 始终为正，
范围 `[+.1250,+.1472]`。但效应有明确 family 异质性：gross
real-only/shuffle-only 成功在 clean 为 `7/1`、pick-two `7/1`、look-at `2/0`；
heat 为 `0/0`，普通 pick-place 仅 `3/2`。删除整个 clean family 后，
unique-task bootstrap interval 轻微跨 0 `[-.0046,+.1826]`。因此下一轮只能把
multi-stage manipulation 当预注册 secondary stratum，不能事后删掉 simple tasks，
也不能给 operator 加 task-aware weight。

step-30 还暴露了 LexiFlux 的一个真实边界，而不只是评估口径问题。双方都失败的
65 对轨迹中，real 有 `604/3250` actions 不在当 turn advertised set，shuffle 为
`473/3250`；差异主要来自 object transfer：real 共尝试 760 次
`take/move/put`，其中 286 次不在 set，shuffle 是 614/119。real 同时减少了
保守 observation，并在成功 branch 更快。这与 operator 本身一致：self-loop 的
`h(s)-h(s')=0`，LexiFlux 保证它不能获得正 process credit，却不把一次无效尝试
显式变成负 credit。因此它可能把 policy 推向“更敢操作，成功时更快，失败时更乱”。

最直接的补丁是给 flux 加 living cost，使 cycle 严格耗散而非 circulation 为零；
但这会退化到经典 shortest-path/PBRS step penalty，并重新打开 short-failure、
length shaping 与 early-termination trade-off。另一直接补丁是按 advertised set
做 constrained decoding；这是标准 interface patch，不是 GRPO 算法 novelty。
而且 2026 年的
[Valid Action Suppression](https://arxiv.org/abs/2603.09090)
已给出更直接的反证：在 shared-feature softmax policy 中，对已访问状态
的 invalid action 施加负梯度，会指数压低它在尚未访问、但该 action 实际有效状态的
概率；Craftax/Craftax-Classic/MiniHack 的实验支持 masking 优于 penalty。ALFWorld
是生成式文本 action、并非该离散 softmax 定理的原设置，但它足以否掉“顺手加一个
invalid penalty”作为无害修补的假设。
两者都不在当前 formal 中途加入，也不换名字包装成第三个方法。先让冻结的
real/shuffle/beta0 endpoint 判断 semantic flux 是否有净价值；若 endpoint 成立，
上述 failure branch 才作为单因素后续 ablation，而不是现在画蛇添足。

另一个看似更简单的分支已被离线否决：只对正 outcome advantage 去重 repeated
state/self-loop。real/shuffle/beta=0 的正优势 full-state repeat mass 都约 `41%`，
但 self-loop 主体是 `inventory/examine/look`；它们不改变 latent facts，却会给
history-conditioned policy 新信息，`look_at` task 的正 self-loop mass 更达到
`65.7/58.9/59.3%`。因此 world-state hash 不是 policy state，mask 会把信息获取当
无效环。LexiFlux 刻意只约束 process-channel circulation、保留 outcome credit，
这条边界现在有数据支持。完整 negative screen 在
`reports/REPEATED_STATE_OUTCOME_CREDIT_SCREEN.md`。

这个设计足够小、问题足够明确，形式上接近 DAPO/GSPO 的“改一个关键 operator”；
但它现在远未达到 DAPO/GSPO 级证据。VPR、TIPS、SIOP 与 RREDCoT 已分别占据 exact
verifiable turn reward、returned potential、verifier-free outcome potential 与
segment reward redistribution；SAT 又占据 async asymmetric clip。current
conjunction 也可能只是正确的 estimator engineering。决定它是否值得继续的证据现在
已有第一块：严格 real-vs-shuffle 预注册在线终点。剩余判决必须来自 beta0
endpoint、paired regression/integrity audit 与跨 seed/环境复现，不是再加理论包装。
task-family 去一法与完整分解见
`reports/LEXIFLUX_ENDPOINT_TASK_ROBUSTNESS.md`。

## 8. 下一轮：先修 sampler support，再测强基线

旧 chronological-turn 使用 legacy actor measure；所以 matched corrected-turn
仍是最需要的强基线。但 15:25 UTC 冻结的 seed-1 follow-up 把同一个 seed 同时用于
data、environment 与 per-request vLLM sampling，造成 `env.rollout.n=8` 的同 prompt
动作完全复制。旧 smoke 只查 pairing/schema/peer existence，没有查 peer action
variation，因而误放行。

现有 formal 不停止，但任何 step-50 数字都只能标 technical-invalid。wait-only
seed2 queue PID `2113195` 仍不登录 worker；更新后的 gate 会读取 step-1 JSONL，
当前 `0/686` diversity 必然 fail closed。未来有效复现的最小修改是：保留
data/env seed，移除 per-request fixed SamplingParams seed，或给每个 request
派生不同 seed；smoke 必须同时看到 action-diverse peer groups、mixed-outcome
prompt 与 turn estimator 非零。完整因果链见
`LEXIFLUX_SEED1_SAMPLER_SEED_AUDIT_2026-07-27.md`；原 protocol 文件保留
erratum 以审计事后更正。
