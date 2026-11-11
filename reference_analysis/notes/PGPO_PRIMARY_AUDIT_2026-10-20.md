# PGPO (arXiv 2609.02236): primary-paper audit

Date: 2026-10-20 UTC。读法：本地 pdftotext 读原文 v1（2026-09-02）§4、Table 1/2；官方代码：未发现（unverified）。

## Bottom line

GiGPO 的直接后继：用 anchor-state 组内回报的**经验势能**做差，作第二个 advantage 加到 GiGPO 的 step advantage 上。与 FluxPO 在“势能差作 per-step advantage”上形式相同，信号来源不同（经验估计 vs 精确 oracle），无结果优先界。判定：**部分重叠**。

## 核心更新式

- Φ(s̃) = 同一 anchor-state key 下全部访问的 step return 均值（Eq.6，p.5）。
- δ_t = γΦ(s̃_n) − Φ(s̃_m)（Eq.7）；终止步用 r_final 代 Φ。
- A^φ = (δ_t − μ_δ)/(σ_δ + ε)，组内标准化；singleton 与零方差组 A^φ=0（Eq.8，p.5–6）。
- A = A^S + w(x)A^φ，w(x) = β(1−p_succ(x))^α（Eq.9–11）；不加 episode 级 A^E（引 HGPO）。作者声明“不是 PBRS 不变”。

## 数字（原文）

Table 1（p.7）ALFWorld Seen/Unseen，Qwen2.5-1.5B：PGPO 93.03±0.59 / 88.73±0.49，GiGPO 90.16 / 84.76，HGPO 92.77 / 90.16；Qwen2.5-7B：PGPO 96.48 / 90.82，GiGPO 93.29 / 92.18。WebShop 成功率 1.5B：75.00 对 GiGPO 66.53。Table 2（p.7）消融：仅 A^φ 80.33 / 74.41，仅 A^S 89.71 / 83.65，A^S+w(x)A^φ 93.03 / 88.73。均为 3 seed 均值。

## 与仓库方法的关系

- FluxPO：部分重叠（形式：势能差作 advantage；场景：ALFWorld、GiGPO 之上）。
- 实验含义：PGPO 提供 GiGPO 作强基线的现成数值尺度（1.5B/7B）；FluxPO 若要对标需在 3B 上自跑 GiGPO（FLUXPO.md E3）。
