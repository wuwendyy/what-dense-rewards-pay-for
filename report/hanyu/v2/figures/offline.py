"""Figure: offline evaluation of the progress estimators and the uninformative baselines (ALFWorld).

Run from the repository root:  python3 report/hanyu/v2/figures/offline.py
Writes report/hanyu/v2/figures/offline.pdf.

Numbers come from the evidence page's own code, analysis/babel_prm/overview/data.py stage0(), which reads
results/babel/stage0/audit_q15.json (and audit_q15_E7.json for the LLM judge): 1,024 episodes of the untrained model,
each estimator scored against the exact planner (src/stage0/metrics.py):
  sign_agreement          share of steps whose estimated progress has the sign of the true progress
  sign_agreement_moving   the same, over steps that change the true distance
  cycle_violation_mean    loop credit: mean |Phi(s_j) - Phi(s_i)| over revisits s_i == s_j of a true state, per typical step
Trained (filled markers): exact planner, task-stage rules and their shuffled baselines (confirmatory), subgoal
certificate and learned regressor (exploratory). The turn-number baseline was trained on WebShop only.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[4]  # figures/ -> v2/ -> hanyu/ -> report/ -> repo
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis/babel_prm/overview"))
import data  # noqa: E402  (evidence page)

rows = {r["est"]: r for r in data.stage0()["rows"]}
GROUPS = [
    ("Real estimators", [("E1", "exact planner", True), ("E3", "task-stage rules", True),
                         ("E2", "subgoal certificate", True), ("E4", "hindsight distance", False),
                         ("E4f", "hindsight, filled", False), ("E5", "group Monte Carlo", False),
                         ("E6", "learned regressor", True), ("E7", "LLM judge", False)]),
    ("Uninformative baselines", [("E1~shuffle", "planner, shuffled", True), ("E1~chrono", "planner, turn number", False),
                                 ("E1~marginal", "planner, batch shuffle", False), ("E1~noise", "planner, noise", False),
                                 ("E1~length", "planner, constant", False), ("E3~shuffle", "task-stage, shuffled", True),
                                 ("E3~chrono", "task-stage, turn number", False)]),
]
PANELS = [("Sign agreement, all steps", "sign_agreement", (0, 1)),
          ("Sign agreement, steps that move", "sign_agreement_moving", (0, 1)),
          ("Loop credit", "cycle_violation_mean", (0, 1))]

REAL, UNINF = "#257de0", "#8a8a8a"  # accent for real estimators, gray for baselines
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "STIXGeneral"], "mathtext.fontset": "stix",
    "font.size": 8, "pdf.fonttype": 42, "axes.linewidth": 0.6,
})

ys, items, heads, y = [], [], [], 0.0
for gi, (head, members) in enumerate(GROUPS):
    if gi:
        y -= 0.5
    heads.append((y, head))
    y -= 1.0
    for est, label, trained in members:
        ys.append(y)
        items.append((est, label, trained, gi))
        y -= 1.0

fig, axes = plt.subplots(1, 3, figsize=(6.3, 2.75), sharey=True)
fig.subplots_adjust(left=0.2, right=0.985, bottom=0.12, top=0.86, wspace=0.14)
for ax, (title, key, (lo, hi)) in zip(axes, PANELS):
    for yy, (est, label, trained, gi) in zip(ys, items):
        v = rows[est][key]
        c = REAL if gi == 0 else UNINF
        ax.plot([lo, v], [yy, yy], color=GRID, linewidth=0.8, zorder=1)
        ax.scatter([v], [yy], s=20, zorder=3, linewidths=0.9,
                   facecolors=c if trained else "white", edgecolors=c)
    ax.set_xlim(lo - 0.03, hi + 0.03)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xticklabels(["0", ".25", ".5", ".75", "1"])
    ax.set_title(title, fontsize=8, color=INK, pad=4)
    ax.tick_params(axis="both", length=0, pad=2, colors=INK2)
    ax.grid(axis="x", color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)

ax = axes[0]
ax.set_yticks(ys)
ax.set_yticklabels([it[1] for it in items])
ax.tick_params(axis="y", colors=INK)
for yy, head in heads:
    ax.text(-0.04, yy, head, transform=ax.get_yaxis_transform(), ha="right", va="center", color=INK2,
            fontsize=7.5, fontstyle="italic")
ax.set_ylim(ys[-1] - 0.7, heads[0][0] + 0.6)

# Two legend groups with different glyphs: color (squares) says what a reward is; fill (black circles) says
# whether it was trained. Black keeps the fill key from reading as the gray of the baselines.
LEG = dict(loc="upper left", frameon=False, fontsize=7.5, handlelength=1.0, handletextpad=0.35, columnspacing=1.2,
           borderaxespad=0.1, ncol=2)
kind = [Line2D([], [], marker="s", ls="", ms=5.5, color=REAL, label="real estimator"),
        Line2D([], [], marker="s", ls="", ms=5.5, color=UNINF, label="uninformative baseline")]
fill = [Line2D([], [], marker="o", ls="", ms=4.5, color=INK, label="trained"),
        Line2D([], [], marker="o", ls="", ms=4.5, mfc="white", mec=INK, mew=0.9, label="offline only")]
Y = 0.995
fig.text(0.255, Y - 0.021, "Color:", ha="right", va="top", color=INK2, fontsize=7.5, fontstyle="italic")
fig.add_artist(fig.legend(handles=kind, bbox_to_anchor=(0.257, Y), **LEG))
fig.text(0.705, Y - 0.021, "Marker:", ha="right", va="top", color=INK2, fontsize=7.5, fontstyle="italic")
fig.legend(handles=fill, bbox_to_anchor=(0.707, Y), **LEG)

out = Path(__file__).with_suffix(".pdf")
fig.savefig(out)
for est, label, trained, gi in items:
    print(f"{label:26s}", "  ".join(f"{rows[est][k]:.3f}" for _, k, _ in PANELS), "trained" if trained else "")
