# Report

| Folder | What it is |
|---|---|
| **`final/`** | **The submitted report.** `main.tex` here at the top compiles it too (it just inputs `final/main.tex`). |
| `wendy/v1_1207/`, `wendy/v2_1207/` | Wendy's drafts; `final/` is built on v2. |
| `hanyu/v1/`, `hanyu/v2/` | Hanyu's drafts; `final/` takes the long-training results and qualitative examples from v2. |

Every folder is self-contained (`main.tex`, `sections/`, `figures/`, `custom.bib`) and compiles from inside it or, on
Overleaf, with Menu -> Main document set to its `main.tex`. `acl.sty` and `acl_natbib.bst` stay at this level because
Overleaf compiles from the project root. Every number in `final/` carries a `% src:` comment naming its result file.
