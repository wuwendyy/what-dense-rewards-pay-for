# 给 Wendy：报告的 Overleaf 协作方式（Hanyu / 12-05）

报告已经搭好骨架并接上了 Overleaf。完整说明在 `docs/REPORT_SYNC.md`，这里是你需要知道和要做的。

## 怎么组织的

- **唯一的源是仓库里的 `report/`**（ACL 模板，`main.tex` + `sections/00_abstract.tex` … `11_appendix.tex`，
  一节一个文件；课程要求在 `docs/REPORT_SPEC.md`）。
- **Overleaf 项目只镜像 `report/`**（用 git subtree，仓库其他部分不会上去）：
  <https://www.overleaf.com/project/6b147519008295e59982e389>。用来实时预览、看 PDF、直接改字。
- 你和你的 Claude 会话照常在仓库里改 `report/`、用 `[report]` 前缀提交、push 到 GitHub；
  也可以直接在 Overleaf 上改，下次同步就会回到仓库。

## 你要做的（一次性）

1. 接受我发的 Overleaf 邀请（编辑权限）。
2. `git pull --no-rebase origin main`（拿到已经接好的 `report/`）。
3. 在 Overleaf → Account Settings → Git Integration 生成你自己的 git token，然后**在真正的终端里**（不是 Claude Code 的 `!`，
   那里没法弹密码框）存进钥匙串：
   ```
   git config --global credential.https://git.overleaf.com.username git
   GIT_ASKPASS= git ls-remote https://git.overleaf.com/6b147519008295e59982e389    # 提示密码时粘贴 token
   ```
   能打印出 `refs/heads/main` 就说明可以了。
4. 在仓库根目录：`shared/sync_overleaf.sh join https://git.overleaf.com/6b147519008295e59982e389`

## 日常同步（我们两个都可以做）

```
git pull --no-rebase origin main     # 先拿 GitHub 上的新提交
shared/sync_overleaf.sh              # 先拉 Overleaf 的改动，再把仓库的改动推上去
git push origin main                 # 最后推 GitHub（脚本自己不推 GitHub）
```

## 几条规矩（踩过坑的）

1. **同步之后、推 GitHub 之前绝对不要 rebase**（`git pull --rebase`、`git rebase`、或者 git 配置里的 `pull.rebase=true`）：
   同步产生的 merge 提交是 `report/` 和 Overleaf 之间的连接，rebase 会把它压平、把连接弄断。
   我今天就差点踩到——如果 rebase 停在一个叫 "Squashed 'report/' …" 的提交上，`git rebase --abort` 即可。
2. **Claude 会话不要自己跑同步脚本**，除非我们明确让它跑（要用 token，而且另一个人会措手不及）。
3. **审阅意见写成 LaTeX 注释**，比如 `% [Wendy] 这里要换成 seed-2 的数`，**不要用 Overleaf 的评论和 Track Changes**：
   Overleaf 官方说明，从 git 推上去的改动可能让评论和修订记录丢失或错位。写成注释的话，同步不会丢，Claude 会话也看得到、能直接处理。
4. 不要在 Overleaf 上重命名或移动文件；避免两次同步之间在 Overleaf 和仓库里改同一节。
5. 报告里每个数字旁边用 `%` 注释写上来源文件，方便按 `results/` 审计。

## 分工

- **你：** Introduction、Related Work、Method、预注册和封存的结果（Stage 2、wave 2）。
- **我：** Data、机制部分的结果（对照、反循环拆分、打乱对照）、Discussion、Limitations。
- **一起：** Abstract、Conclusion、Ethics、Contributions。

主线和 RQ 我这边还要再过几轮方法和结果才定，定了之后写进 `analysis/babel_prm/REVIEW_2026-12-03.md` §7，再开始写。

## 时间安排

**最终截止是 12/7 23:59**（`docs/REPORT_SPEC.md`）。我们的目标是 **12/6 结束前有一个可以直接交的版本**；
12/6 之后才出来的结果（比如 150 步的 C0 和 30% inert 两个 run，预计 12/7 上午）在 12/7 补进报告。
