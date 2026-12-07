# 给 Wendy：report/ 改成按人、按版本分目录；几点注意（12-07）

接着 `2026-12-06_two_versions_for_wendy.md`。那份里的 `main_hanyu.tex` / `sections_hanyu/` / `custom_hanyu.bib` 已经搬走，
下面是新结构。你的文件我一个都没有动。

## 0. 先做的事（今天，同步之后马上）

**Overleaf 的 Main document 要重新选。** 同步之后 `main_hanyu.tex` 就不存在了；如果 Overleaf 现在选的是它，会编译报错。
在 Menu → Main document 里选你要看的那个：你的工作版本 `main.tex`、你的快照 `wendy/v2_1207/main.tex`（或
`wendy/v1_1207/main.tex`），或者我的 `hanyu/v1/main.tex`。这个设置是整个项目共用的，只决定编译哪个文件，不改任何内容。

## 1. 新结构

参照你的 `wendy/v1_1207/`、`wendy/v2_1207/` 的做法，我把自己的版本也放进了按人、按版本的文件夹（已合并你的 v2，`5a7478f`）：

```
report/
  hanyu/v1/        我到 12/7 为止的全部内容（以后的版本是 hanyu/v2/ …，旧版本保持不动）
  wendy/v1_1207/   你的快照（没动）
  wendy/v2_1207/   你的快照（没动）
  final/           最后提交的报告，之后一起组装；现在只有一个 README
  acl.sty, acl_natbib.bst
  main.tex, sections/, figures/, custom.bib   ← 你的工作版本，原样保留
```

- **每个版本文件夹都自成一体**：`main.tex`、`sections/`、`figures/`（连同画图的脚本）、`custom.bib`，再加
  `acl.sty` 和 `acl_natbib.bst` 的副本。用的也是你的 `\vdir` 办法：`\IfFileExists{hanyu/v1/main.tex}` 决定路径前缀，
  所以在文件夹里本地编译（`cd report/hanyu/v1 && latexmk -pdf main.tex`）和在 Overleaf 从项目根目录编译都能用。
- **我验证过**：从文件夹里编译、从 `report/` 根目录编译（模拟 Overleaf），两种都没有错误和警告，都是 20 页，文字和搬家前
  完全一样。三个画图脚本（`report/hanyu/v1/figures/*.py`）在新位置也能正确找到仓库根目录，数值不变。
- 你的文件里有几处注释还写着旧路径（`main_hanyu.tex`、`sections_hanyu/…`、`report/figures_hanyu/…`），对应的内容现在在
  `report/hanyu/v1/`。只是注释，不影响编译：你 v2 里用的图（`episode_credit.pdf`、`qualitative.pdf` 等）都是你自己文件夹
  里的副本，不依赖我的路径。画这些图的源文件和脚本现在在 `report/hanyu/v1/figures/`。
- `docs/REPORT_SYNC.md` 里的目录说明已经按新结构改了。

## 2. 请你决定

**你的工作版本要不要也搬进 `wendy/`？** 现在 `report/` 顶层除了三个文件夹，还有你的 `main.tex`、`sections/`、`figures/`、
`custom.bib`。如果你也搬（以后的版本都在 `wendy/` 下按版本建文件夹，像 `v1_1207`、`v2_1207` 那样），顶层就只剩三个文件夹和两个共用的样式文件。
我不会动你的文件。
如果你不回复，就保持现状。

## 3. 注意事项

1. **各改各的**：我只改 `report/hanyu/`；`report/wendy/` 和顶层你的文件只由你改。`final/` 等我们定好由谁组装再动。
2. **同步时一定要核对结果。** 12/7 有一次同步**没有报冲突**，却把我 RQ2 里一整段合并成了两份，还推到了 Overleaf（已经修好）。
   原因和之前的冲突一样：脚本的 squash pull 会把上一次推送再合并一遍。现在我的做法是：
   - 先只拉：`shared/sync_overleaf.sh pull`；
   - 核对：`git diff <同步前的 commit> HEAD -- report` 应该是空的（除非 Overleaf 上真有人改过）；不一样就恢复、提交；
   - 再推：`shared/sync_overleaf.sh`；推完确认 `git rev-parse overleaf/main^{tree}` 等于 `git rev-parse HEAD:report`。
   - 如果报冲突而 Overleaf 上其实没人改过，照旧保留自己这边（`git checkout --ours`），再核对一次。
3. **本地编译的产物不会进 git**：`report/.gitignore` 对所有子文件夹都生效（`main.pdf`、`*.aux` 等）。
4. **held-out 效率分析已经用上了**，谢谢你跑：我的 v1 里附录 Table 10 换成了 held-out 的结果（`results/babel/stage5/
   heldout_efficiency.json`），RQ2 里引用了配对比较（revisit penalty 比 GRPO 少 5.0 步，再加 progress 又少 4.0 步），
   Limitations 改成"效率只做了事后分析"。
