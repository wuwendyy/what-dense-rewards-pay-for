# 海报（Wendy 的主线版本）

**要交的就是这两个：**

| 文件 | 用途 |
|---|---|
| **`FluxPO_poster_48x36.pdf`** | **送印。** 1 页，正好 48×36 英寸 |
| **`poster.png`** | 只想看一眼长什么样，用这个 |
| `FluxPO_poster_48x36.pptx` | 想自己改字 → 传 Google Slides |

> **注意：仓库根目录的 `FluxPO_poster*.pptx` 是组员的旧版本，不是这份。**
> 这份的文件名都带 `_48x36`，并且只在这个目录里。

版面按课程要求的三段组织，每一块左上角都标着属于哪一段：
`1 · THE PROBLEM` → `2 · APPROACH` → `3 · RESULT` → `4 · THE LESSON`。

---

## 改完海报要跑的命令（顺序不能乱）

```bash
python analysis/babel/poster/shoot.py            # 渲染 → _shot.html + _poster.png，并报溢出
python analysis/babel/poster/check_overlap.py    # 重叠 / 间隙 / 渲染字号 / 墨水占比 / 坐标轴范围
python analysis/babel/poster/make_pdf.py         # → FluxPO_poster_48x36.pdf
python analysis/babel/poster/export_png.py       # → chart*.png（给 pptx 用）
python analysis/babel/poster/figures/export.py   # → figures/*.svg（给报告用）
python analysis/babel/poster/build_pptx.py       # → FluxPO_poster_48x36.pptx
PYTHONPATH=src python -m analysis.audit_report_numbers   # 海报上的数字 vs 源 json
```

`make_pdf.py` 和 `build_pptx.py` 读的是 `_shot.html`，**而且只在它不存在时才重新生成**，
所以改完 `Main.dc.html` 必须先跑 `shoot.py`，否则出的是上一版。

## 这里的文件

- `Main.dc.html` —— 海报本体，唯一的源文件
- `check_overlap.py` —— 图表检查器。带自检表；查不了的项会明说「COULD NOT RUN」而不是静默跳过
- `shoot.py` / `make_pdf.py` / `export_png.py` / `build_pptx.py` / `figures/export.py` —— 产出
- `figures/` —— 给报告引用的独立 SVG
- `_*.html`、`_*.png` —— 中间产物，已 gitignore
