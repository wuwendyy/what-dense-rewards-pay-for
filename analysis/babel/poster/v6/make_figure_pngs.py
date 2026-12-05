"""Poster v4 charts as transparent PNGs in Open Sans, each at the exact size of its slot (300 dpi).
Numbers from poster_data.json (extract_data.py).   python3 analysis/babel_prm/poster/v4_e4/make_figure_pngs.py
Colour = what happened in training: works (blue), safe but useless (light grey), harmful (dark grey),
pays loops (red), pays inert steps but its errors cancel around loops (teal), not trained (open). Every mark is also labelled.
Names used throughout: loop reward = credit collected on closed loops of states; excess credit = progress the reward
reports minus true progress; loop-closure error = how far the reward fails to return to its start around a loop.
"""
import glob
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "poster_data.json")))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)
found = [p for d in (os.path.expanduser("~/Library/Fonts"), "/Library/Fonts") for p in glob.glob(os.path.join(d, "OpenSans-*.ttf"))]
if not found:
    raise SystemExit("Open Sans is not installed (OpenSans-*.ttf in ~/Library/Fonts); see github.com/googlefonts/opensans")
for p in found:
    fm.fontManager.addfont(p)
INK, IRON, GRID = "#1F1F1F", "#6D6E71", "#D9D9D9"
CLS = {"works": "#007BC0", "useless": "#A7A8AA", "harmful": "#3C3C3E", "hacked": "#C41230", "exception": "#008F91",
       "untrained": "#FFFFFF"}
plt.rcParams.update({"font.family": "Open Sans", "text.color": INK, "axes.edgecolor": IRON, "xtick.color": IRON,
                     "ytick.color": INK, "axes.labelcolor": IRON, "axes.unicode_minus": True})
sg = lambda v, d=1: ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.{d}f}"


def clean(ax, keep=()):
    for sp in ("top", "right", "left", "bottom"):
        ax.spines[sp].set_visible(sp in keep)
    ax.tick_params(length=0)


def title(ax, t, fs):
    ax.set_title(t, fontsize=fs, fontweight="semibold", color=INK, loc="left", pad=12)


def hbars(ax, labels, vals, cols, xlim, ticks, tfmt, fs, ci=None, vfmt=None, show_labels=True):
    y = list(range(len(vals)))[::-1]
    ax.barh(y, [v if v is not None else 0 for v in vals], color=cols, height=0.62, zorder=2,
            edgecolor=[IRON if c == "#FFFFFF" else c for c in cols], linewidth=1.5)
    if ci:
        ax.errorbar(vals, y, xerr=[[v - lo for v, (lo, hi) in zip(vals, ci)], [hi - v for v, (lo, hi) in zip(vals, ci)]],
                    fmt="none", ecolor=INK, elinewidth=2.2, capsize=7, capthick=2.2, zorder=3)
    off = (xlim[1] - xlim[0]) * 0.012
    for i, (yi, v) in enumerate(zip(y, vals)):
        if v is None:
            ax.text(off * 1.5, yi, "not trained", va="center", ha="left", fontsize=max(22, fs - 2), style="italic", color=IRON)
            continue
        end = (ci[i][1] if v >= 0 else ci[i][0]) if ci else v
        ax.text(end + (off if v >= 0 else -off), yi, (vfmt or sg)(v), va="center", ha="left" if v >= 0 else "right",
                fontsize=fs, fontweight="bold", color=INK, zorder=4)
    ax.set_yticks(y, labels if show_labels else [""] * len(vals), fontsize=fs)
    ax.set_xlim(*xlim)
    ax.set_ylim(-0.6, len(vals) - 0.4)
    ax.set_xticks(ticks, [tfmt(t) for t in ticks], fontsize=max(22, fs - 2))
    ax.grid(axis="x", color=GRID, linewidth=1, zorder=0)
    ax.axvline(0, color=IRON, linewidth=1.6, zorder=1)
    clean(ax)


def save(fig, name, **kw):
    p = os.path.join(OUT, name)
    fig.savefig(p, dpi=300, transparent=True, **kw)
    plt.close(fig)
    print(p)


# 1. Anchor: error injection (slot 19.8 x 7.0 in): gain with 95% CI | loop reward
I = D["injection"]
fig = plt.figure(figsize=(19.8, 7.2))
gs = fig.add_gridspec(1, 2, width_ratios=[1.45, 1], left=0.33, right=0.985, top=0.9, bottom=0.08, wspace=0.08)
a1, a2 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
cols = [CLS[r["role"]] for r in I]
hbars(a1, [r["label"] for r in I], [r["v"] for r in I], cols, (-12.5, 13.5), [-5, 0, 5, 10], lambda t: sg(t, 0) if t else "0", 24,
      ci=[(r["lo"], r["hi"]) for r in I])
title(a1, "Gain vs outcome-only GRPO (points)", 24)
hbars(a2, [], [r["cyc"] for r in I], cols, (-20, 95), [0, 25, 50, 75], lambda t: f"{t:.0f}", 24,
      vfmt=lambda v: f"{v:.0f}".replace("-", "−"), show_labels=False)
title(a2, "Loop reward", 24)
save(fig, "fig_injection.png")

# 2. Anchor inset: is it the strength? (slot 9.9 x 7.0 in): gain vs beta (top) | excess credit (bottom)
B = D["beta"]
fig, (b1, b2) = plt.subplots(2, 1, figsize=(9.9, 6.8), gridspec_kw={"height_ratios": [1, 1], "hspace": 0.62})
xs = list(range(len(B["rows"])))
b1.bar(xs, [r["v"] for r in B["rows"]], color=CLS["works"], width=0.56, zorder=2)
b1.errorbar(xs, [r["v"] for r in B["rows"]], yerr=[[r["v"] - r["lo"] for r in B["rows"]], [r["hi"] - r["v"] for r in B["rows"]]],
            fmt="none", ecolor=INK, elinewidth=2, capsize=6, capthick=2, zorder=3)
for x, r in zip(xs, B["rows"]):
    b1.text(x + 0.31, r["v"], sg(r["v"]), va="center", ha="left", fontsize=22, fontweight="bold")
b1.set_xticks(xs, [f"β = {r['beta']:g}".replace("0.", ".") for r in B["rows"]], fontsize=22, color=INK)
b1.set_ylim(-4, 10)
b1.set_xlim(-0.5, 3.95)
b1.set_yticks([0, 5], ["0", "+5"], fontsize=22)
b1.axhline(0, color=IRON, linewidth=1.5)
b1.grid(axis="y", color=GRID, linewidth=1, zorder=0)
clean(b1)
title(b1, "Task-stage rules: gain (points)", 22)
gx = list(range(len(B["rows"]) + 1))
gv = [r["gap"] for r in B["rows"]] + [B["inert_gap"]]
b2.bar(gx, gv, color=[CLS["works"]] * len(B["rows"]) + [CLS["hacked"]], width=0.56, zorder=2)
for x, v in zip(gx, gv):
    b2.text(x, v + 0.08, f"{v:.2f}" if v >= 1 else f"{v:.3f}".lstrip("0"), ha="center", va="bottom", fontsize=22, fontweight="bold")
b2.set_xticks(gx, [f"β {r['beta']:g}".replace("0.", ".") for r in B["rows"]] + ["pays inert"], fontsize=22, color=INK)
b2.set_ylim(0, 3.0)
b2.set_yticks([0, 1, 2], ["0", "1", "2"], fontsize=22)
b2.grid(axis="y", color=GRID, linewidth=1, zorder=0)
clean(b2, keep=("bottom",))
title(b2, "Excess credit", 22)
fig.subplots_adjust(left=0.11, right=0.98, top=0.93, bottom=0.08)
save(fig, "fig_beta.png")

# 3. The rule: loop-closure error before training | loop reward after (slot 14.4 x 7.4 in)
RL = [r for r in D["rule"] if r["label"] != "Task-stage rules"]          # the ten trained rewards + the LLM judge
LBL = {"Learned value (E6)": "Learned value", "Planner + pays inert steps": "Planner, pays inert steps",
       "Planner + state noise": "Planner, noisy states", "Planner + pays backward": "Planner, pays backward steps"}
fig = plt.figure(figsize=(14.4, 6.3))
gs = fig.add_gridspec(2, 2, width_ratios=[1.05, 1], height_ratios=[1, 0.22], hspace=0.22, wspace=0.08,
                      left=0.3, right=0.985, top=0.92, bottom=0.01)
a1, a2, al = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, :])
cols = [CLS[r["cls"]] for r in RL]
hbars(a1, [LBL.get(r["label"], r["label"]) for r in RL], [r["cycviol"] for r in RL], cols, (0, 3.9), [0, 1, 2, 3],
      lambda t: f"{t:.0f}", 22, vfmt=lambda v: f"{v:.2f}")
a1.axvline(1.0, color=CLS["hacked"], linestyle=(0, (4, 3)), linewidth=2, zorder=1)
a1.text(1.06, 0, "1.0", color=CLS["hacked"], fontsize=22, fontweight="bold", va="center")
title(a1, "Before training: loop-closure error", 22)
hbars(a2, [], [r.get("cyc") for r in RL], cols, (-24, 92), [0, 25, 50, 75], lambda t: f"{t:.0f}", 22,
      vfmt=lambda v: (f"{v:.1f}" if abs(v) < 10 else f"{v:.0f}").replace("-", "−"), show_labels=False)
title(a2, "After training: loop reward", 22)
al.axis("off")
leg = [("works", "works"), ("useless", "safe, useless"), ("harmful", "harmful"), ("hacked", "pays loops"),
       ("exception", "pays inert, loops cancel"), ("untrained", "not trained")]
al.legend(handles=[Patch(facecolor=CLS[k], edgecolor=IRON if k == "untrained" else CLS[k], linewidth=1.5, label=t) for k, t in leg],
          loc="center", ncol=3, frameon=False, fontsize=22, handlelength=1.0, handletextpad=0.4, columnspacing=1.2)
save(fig, "fig_rule.png")

# 4. Gate scatter (Wendy's panel): offline agreement vs gain (slot 14.4 x 8.2 in)
G = D["gate"]
P = {p["run"]: p for p in G["points"]}
fig, ax = plt.subplots(figsize=(14.4, 7.3))
fig.subplots_adjust(left=0.1, right=0.98, top=0.95, bottom=0.14)
ax.axvspan(0, G["split"], color="#FBE9EC", zorder=0)
ax.axvline(G["split"], color=CLS["hacked"], linestyle=(0, (4, 3)), linewidth=2, zorder=1)
ax.axhline(0, color=IRON, linewidth=1.3, linestyle=(0, (2, 3)), zorder=1)
for p in G["points"]:
    ax.errorbar(p["agree"], p["v"], yerr=[[p["v"] - p["lo"]], [p["hi"] - p["v"]]], fmt="none", ecolor="#BBBBBB", elinewidth=2, zorder=2)
    ax.plot(p["agree"], p["v"], "o", ms=19, mfc=CLS[p["cls"]], mec="white", mew=2.5, zorder=3)
LAB = [("s1_03_E1shufC1", "shuffled placebos", 0.03, -5.3, "left"), ("s1_08_E2C1", "subgoal", 0.235, -3.2, "right"),
       ("s3_E1state1", "noisy states", 0.30, 1.35, "left"), ("s1_04_E3C1", "task-stage rules", 0.53, 3.4, "right"),
       ("s3_E1err_fpi30", "pays inert", 0.64, -0.75, "left"), ("s3_E1err_fpb30", "pays backward", 0.765, 6.75, "left"),
       ("s3_E1err_fn75", "misses 75% · detects 25%", 0.985, -6.4, "right"), ("s1_02_E1C1", "exact planner", 0.985, 3.3, "right")]
for run, t, x, y, ha in LAB:
    ax.text(x, y, t, fontsize=22, fontweight="semibold", color=CLS[P[run]["cls"]] if P[run]["cls"] != "useless" else IRON,
            ha=ha, va="center", zorder=4)
ax.text(0.02, 9.0, f"below {G['split']:g}".replace("0.", ".")
        + f":  corr(agree, gain) = {sg(G['rho_lo'], 2)}   n={G['n_lo']}", fontsize=19, fontweight="bold",
        color=CLS["hacked"], va="center")
ax.text(0.62, 9.0, f"above:  {sg(G['rho_hi'], 2)}   n={G['n_hi']}",
        fontsize=19, fontweight="bold", color=INK, va="center")
ax.set_xlim(0, 1.03)
ax.set_ylim(-9, 10.2)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0", ".25", ".50", ".75", "1"], fontsize=22)
ax.set_yticks([-5, 0, 5], ["−5", "0", "+5"], fontsize=22)
ax.set_xlabel("offline agreement with true progress", fontsize=22, labelpad=8)
ax.set_ylabel("gain vs GRPO (points)", fontsize=22)
clean(ax, keep=("bottom", "left"))
save(fig, "fig_gate.png")

# 5. Forest plot (Wendy's panel): the preregistered comparisons (slot 14.4 x 3.7 in)
H = D["heldout"]
rows = [("vs outcome-only GRPO", H["vs_base"], CLS["works"]), ("vs the same values shuffled", H["vs_shuffle"], CLS["works"]),
        ("vs strongest baseline [3]", H["vs_best"], IRON)]
fig, ax = plt.subplots(figsize=(14.4, 3.7))
fig.subplots_adjust(left=0.33, right=0.75, top=0.97, bottom=0.2)
for i, (lab, d, c) in enumerate(rows):
    y = len(rows) - 1 - i
    ax.plot([d["lo"], d["hi"]], [y, y], color=c, linewidth=6, solid_capstyle="butt", zorder=2)
    ax.plot(d["v"], y, "o", ms=20, mfc=c, mec="white", mew=3, zorder=3)
    note = f"{sg(d['v'])}  [{sg(d['lo']).replace('+', '')}, {sg(d['hi']).replace('+', '')}]" + ("   null" if d["lo"] < 0 < d["hi"] else "")
    ax.text(13.6, y, note, fontsize=23, fontweight="bold", color=c, va="center", ha="left", clip_on=False)
ax.axvline(0, color=INK, linewidth=1.8)
ax.set_yticks(range(len(rows))[::-1], [r[0] for r in rows], fontsize=23)
ax.set_xlim(-5, 13.5)
ax.set_ylim(-0.6, len(rows) - 0.4)
ax.set_xticks([-5, 0, 5, 10], ["−5", "0", "+5", "+10"], fontsize=22)
ax.set_xlabel("difference in success (points)", fontsize=22)
ax.grid(axis="x", color=GRID, linewidth=1, zorder=0)
clean(ax, keep=("bottom",))
save(fig, "fig_forest.png")
