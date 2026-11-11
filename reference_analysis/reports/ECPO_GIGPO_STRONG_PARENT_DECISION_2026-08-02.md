# ECPO × GiGPO 强父本判决（2026-08-02）

Status: **prospective comparator decision; no Gate-C launch authorization.**  
Evidence boundary: ECPO primary paper + independent formula tests + already-disclosed
BG seed-0 rollouts. No Gate-B2 outcome was read.

## 判决

```text
ECPO_STANDALONE_COMPARATOR_REQUIRED
ECPO_SG_FACTORIAL_ARM_CONDITIONAL
ECPO_SG_NOT_LAUNCH_AUTHORIZED
GATEC_GPU_NOT_AUTHORIZED
```

若 Gate-B3 最终通过，ECPO 必须作为 standalone 强 comparator；它是 GiGPO 的直接
follow-up，并在论文中报告 Qwen2.5-1.5B ALFWorld `+5.2` success points。不能只和
GiGPO 比而省略 ECPO。

`ECPO+SG` 在科学上是有意义的二因子组合：ECPO 校准已有的 return-derived anchor
credit，SG 在 binary all-fail prompt 中加入不依赖 outcome 的 transition certificate。
但它目前只是 **conditional arm**。截至 2026-08-02，arXiv 仍只有 v1，论文页没有
作者代码/仓库链接，按题名、arXiv ID 和作者的定向检索也没有找到作者实现。因此在
official code 或精确可验证实现出现前，不得把独立复现命名成 official ECPO，更不得
发射 `ECPO+SG`。

## 一手公式与代码状态

Primary source: <https://arxiv.org/abs/2606.05885v1>；HTML formulas:
<https://arxiv.org/html/2606.05885>。

- arXiv submission history 只有 `v1`, submitted 2026-06-04。
- Eq. (10)–(13): canonical-action aggregation, count shrinkage to anchor mean,
  then action-unweighted normalization。
- Eq. (14)–(18): between/within variance decomposition and
  `tanh(n_s/tau)` reliability gate。
- Eq. (19): `A_GRPO + omega * rho * A_act`，不是在 released GiGPO advantage 上
  再做小修补。
- Appendix A.2 / Eq. (22)–(23) 明确给出 `StrictValid` 和实验用
  `rho <- max(rho, 0.5)`；它不是本地臆测的实现细节。
- 论文只用自然语言描述 lowercase/whitespace/punctuation/template normalization
  与 admissible-action exact match，没有给出可哈希的 canonicalizer 实现。这会直接
  改变 action count、B/W、StrictValid 与 advantage，不能假装无关紧要。

当前本地实现只叫 **paper-formula audit**：

- `harness/audit_ecpo_operator.py`：Eq. (10)–(18) 的小样本枚举；
- `harness/audit_ecpo_all_fail_support.py`：Eq. (10)–(18),(22),(23) 在 disclosed
  ALFWorld all-fail corpus 上的 support envelope；anchor 用 released GiGPO exact raw
  observation，action 用 environment-projected command；
- 两个相互独立的公式实现已做交叉测试，`10/10 PASS`。

## all-fail 边界：正确说法不是「ECPO 总为零」

代数结论是条件式：若 prompt 内 task reward 与 per-step penalty 全部为 0，则

```text
A_GRPO = 0
G_it = 0
B = W = 0
StrictValid = false
A_ECPO = 0
```

因此 ECPO 不能从零 return 自行创造「哪个 valid transition 推进任务」的信息。

但 released ALFWorld trainer 默认可对 invalid action 注入 `-0.1`。已解封 BG seed-0
的 150 update / 636 all-fail prompt 上：

| quantity | disclosed result |
|---|---:|
| deduplicated all-fail actions | 254,400 |
| invalid actions | 45,632 (17.94%) |
| prompts containing at least one invalid action | 636 / 636 |
| all-valid prompts | 0 / 636 |
| ECPO-proxy process-active prompts | 636 / 636 |
| process-active anchors | 12,058 / 34,922 |
| experimental floor activations | 2,326 anchors |

所以这个 corpus 上 ECPO proxy 不为零；它利用的是 invalid-pattern residue。该 process
term 对 exact valid progress 与 valid non-progress 的区分很弱：

| support class | positive | negative | zero |
|---|---:|---:|---:|
| exact valid progress (16,801) | 15.88% | 11.37% | 72.75% |
| exact valid non-progress (142,417) | 14.44% | 10.87% | 74.69% |

这是机制解释，不是在线 performance 结论：算子没有读取 `h*`，所以上述微小差异
只能来自 validity/future-return pattern 与数据相关性，不能称为 progress supervision。

完整结果：`reports/ecpo_all_fail_support_seed0_disclosed_2026-08-02.json`。

## 小样本可靠性反例仍成立

独立枚举继续钉住两个实现风险：

1. 两个 action 各一个 occurrence、returns 为 0/1 时，shrink 后 deviation 与 Eq. (12)
   normalizer 同比缩小，最终 action advantages 仍近似 `-1,+1`；ECA 没有形成最终
   normalized-credit 的普遍 shrinkage bound。
2. 7+1 rare-lucky case 中 raw `rho=.020394`，实验 floor 抬到 `.5`，final ECPO gap
   从 `.036483` 变 `.894427`，达到 GiGPO gap 的 `2.07x`。28 个 exact cases 中 raw
   gate 0 个放大，而 floored gate 9 个放大。

这不推翻论文的三 seed endpoint；它要求 formal reproduction 报告 raw/floored rho、
floor activation、每个 canonical action 的 count 与 all-singleton rate。

## Gate-C prospective contract

只有 Gate-B3 pass 后才允许冻结；冻结时必须满足：

1. **Standalone first.** ECPO standalone 是 required comparator，不以 `ECPO+SG`
   代替。
2. **Parent provenance.** 若作者发布代码，钉 commit、文件 SHA-256、环境与 config；
   先做 paper formula fixture 对拍，再允许 composition。
3. **Independent reproduction label.** 若仍无代码，只能命名
   `paper-formula ECPO independent reproduction`；canonicalizer、anchor key、invalid
   penalty 与 std convention 全部预注册，不能声称 official。
4. **Matched reward plumbing.** GiGPO、ECPO、ECPO+SG 必须使用同一 task reward 与
   invalid-action penalty。binary all-fail 的判定仍以 pre-penalty task outcome 为准，
   parent tensor 中的 penalty residue原样保留。
5. **Factorial composition.** 若 `ECPO+SG` 获准，只允许
   `A = A_ECPO + I(all-fail) * 0.3*q_fail*z_population(SG trajectory score)`；非 all-fail
   行必须 bit-exact 保留 ECPO parent，SG degenerate 时严格为零。
6. **Diagnostics.** action-count histogram、all-singleton anchors、structured-ID/raw-text
   anchor share、invalid-token share、B/W、raw/floored rho、floor activation、early/best/final
   length/cycle 与 fixed OOD endpoint 全部入 evidence。
7. **No retrospective rescue.** 若 Gate-C freeze 时 `ECPO+SG` 仍不具备 exact parent，
   它保持 conditional，不得在看过 standalone 或 GiGPO+SG 结果后补臂。

## 当前结论

ECPO 占据「return-derived step credit 的有限样本 calibration」，所以是不可省略的强
comparator；SG 的剩余命题是更窄的「valid all-fail transition 没有 outcome contrast
时，用 planner-free ordered-subgoal certificate 提供外部方向」。invalid-action residue
修正了“all-fail 一定零”的措辞，但没有消除这条机制差异。
