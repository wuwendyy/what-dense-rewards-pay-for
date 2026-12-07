# 给 Wendy：GiGPO 论文里 GRPO 在 ALFWorld 上是 72.8%，不是 56.8%（12-06 晚上）

我们一直引用的"GiGPO 论文里 GRPO 训练 150 iterations 达到 56.8%"是**看错了列**：56.8% 是 WebShop 的成功率。
我对过 GiGPO 论文本身（arXiv 2505.10978v3，Table 1，Qwen2.5-1.5B-Instruct，150 iterations，见 Appendix E.1）：

| 方法 | ALFWorld（All） | WebShop 成功率 |
|---|---|---|
| PPO（with critic） | 54.4 ± 3.1 | 51.5 ± 2.9 |
| RLOO | 69.7 ± 2.5 | 52.1 ± 6.7 |
| GRPO | **72.8 ± 3.6** | 56.8 ± 3.8 |
| GiGPO（w/ std / w/o std） | 86.7 ± 1.7 / 86.1 ± 4.7 | 65.0 ± 3.2 / 67.4 ± 4.5 |

所以我们 50 步时 GRPO 的 14.4%，对应的是论文里 150 iterations 的 72.8%，差距比我们以为的更大。

**你的版本里用到旧数字的地方**（我没有改你的文件）：
- `report/sections/01_introduction.tex` 第 48 行附近
- `report/sections/05_results.tex` 第 113 行附近
- `report/sections/08_limitations.tex` 第 5 行附近

`analysis/babel/FINAL_REPORT.md` 里可能也有同样的数字。我这边已经改了证据页（`analysis/babel_prm/overview/data.py`，重新生成了
`index.html`）；我的版本里只在 Results 的主表下面引用了 72.8%。
