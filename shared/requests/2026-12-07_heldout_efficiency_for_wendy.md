# 给 Wendy：一个只需要你账号的小请求（Hanyu / 12-07，报告今晚截止）

报告想加一个**事后（post hoc）次要分析**：在封存集上比较各臂的 episode 长度、token 开销，以及成功 episode 比最短计划多走了几步。
它不是终点、不改任何预注册结论，只读第 50 步 `valid_unseen` 评测文件（预注册终点已经打开过的那些），会放进附录。

脚本已写好并测过：`src/analysis/heldout_efficiency.py`。它通过三个 sealed manifest 找到 8 个臂 × 3 个 seed 的文件，
**读之前逐个核对 sha256**（不一致就停），不跑任何新评测，所有输出都标 `"post_hoc": true`。
问题是这些文件在你的 `/data/user_data/wendywu2/fluxpo_work/eval/` 下，我的账号读不了（权限 `drwx------`）。

## 两个办法，任选其一

**A. 你在计算节点上跑一条命令（约 1–2 分钟，只用 CPU）：**

```
cd /data/user_data/wendywu2/FluxPO && git pull --no-rebase origin main
PYTHONPATH=src python -m analysis.heldout_efficiency --work /data/user_data/wendywu2/fluxpo_work
git add results/babel/stage5/heldout_efficiency.json analysis/babel/HELDOUT_EFFICIENCY.md
git commit -m "[stage5] post hoc held-out efficiency (episode length, tokens, excess steps)" -- results/babel/stage5/heldout_efficiency.json analysis/babel/HELDOUT_EFFICIENCY.md
git push
```

（用你的 `fluxpo` conda 环境；只要 numpy，不需要 GPU。）

**B. 给我的账号开读权限，我来跑和提交：**

```
setfacl -m u:hanyuzho:x /data/user_data/wendywu2 /data/user_data/wendywu2/fluxpo_work
setfacl -R -m u:hanyuzho:rX /data/user_data/wendywu2/fluxpo_work/eval
```

只开 `eval/` 的读权限，其他目录只给穿过（x），看不到内容。

希望傍晚前能有结果，这样能进附录。谢谢！
