# 两端并行协作协议（本地 Mac ↔ Babel）

目标：两端都往同一个 GitHub 仓库推送，但**不会写到同一个文件**，因此 `git pull --rebase` 永不冲突。

## 写入分区

| 路径 | 谁写 | 另一端 |
|---|---|---|
| `results/local/`、`analysis/local/` | 本地 | 只读 |
| `results/babel/`、`analysis/babel/` | Babel | 只读 |
| `babel/` | 本地写（goal prompt、启动脚本模板）；Babel 若要改，写到 `babel/proposed/` | 另一端只读或提议 |
| `src/`（Babel 上新建的可运行代码） | **Babel** | 本地只读，改动通过 `shared/requests/` 提出 |
| `shared/requests/<日期>_<端>_<主题>.md` | 任一端新增文件（只增不改） | 读取并回应 |
| `shared/specs/` | 预注册、estimator 接口、协议冻结文件；**冻结后只增不改**，要改就新建带版本号的文件 | 读取 |
| `docs/` | 本地 | 只读；Babel 的结论写在 `analysis/babel/` 或 `shared/requests/` |
| `reference_code/`、`reference_analysis/`、`legacy_slides_era/` | 都不改 | 历史快照 |

规则：

1. 每端开工先 `git pull --rebase`，收工前 `git add` 自己分区内的文件，`git commit`，`git push`。
2. 不 rebase 已推送的历史，不 force push。
3. 要请对方做事或改共享文件：在 `shared/requests/` 新建一个文件，文件名带日期和端（`20261112_babel_estimator-interface.md`）。对方回应也新建文件，不改原文件。
4. 结果文件命名：`results/<端>/<stage>/<run_id>/summary.json`，`run_id = <日期>_<estimator>_<coupling>_<model>_s<seed>`。大文件（rollout dump、checkpoint）留在 Babel 的 `/data/user_data/`，仓库只存汇总、配置、哈希和路径。
5. 结论性判断（哪个 estimator 胜出、是否改设计）写在 `analysis/<端>/DECISIONS.md` 追加条目，每条带日期和证据文件路径；对方在自己的 DECISIONS 里引用，不改对方的。
6. 封存规则：预注册文件提交后，在 sealed 评测结果出现之前，不得读取 sealed 的 success/reward/validation。
