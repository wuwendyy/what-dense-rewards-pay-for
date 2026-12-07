"""Figure: ablations of the revisit penalty (ALFWorld seen split, seed 0, 30 training steps).

Run from the repository root:  python3 report/hanyu/v1/figures/ablations.py
Writes report/hanyu/v1/figures/ablations.pdf.

Numbers come from the evidence page's own code, analysis/babel_prm/overview/data.py:
  cmp("seen", run_step30, "s1_01_C0_step30")   difference in success from GRPO, game-paired, 95% bootstrap interval
  win(run, key, 0, 5) / win(run, key, 25, 30)   share of steps at the start (steps 0-4) and end (25-29) of training,
                                                from results/{babel,babel_prm}/dynamics/runs/<run>.json
with key fx:repeated_state_rate (revisits), tr:noop_rate (no-ops: "Nothing happens"), fx:invalid_rate (invalid).
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[4]  # figures/ -> v1/ -> hanyu/ -> report/ -> repo
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis/babel_prm/overview"))
import data  # noqa: E402  (evidence page)

GRPO = "s1_01_C0"
ROWS = [  # label, run, group
    ("none (GRPO)", GRPO, 0),
    ("every revisit", "s5_N7_C0L_s0", 0),
    ("random steps", "p7_C1Lshuf_s0", 1),
    ("unchanged state", "p7_C1Lself_s0", 1),
    ("returns", "p7_C1Lret_s0", 1),
    ("returns + no-ops", "p7_C1Lrn_s0", 1),
    ("invalid actions", "p6_C0inv_s0", 2),
    ("revisits + invalid", "p6_N7inv_s0", 2),
]
BEHAVIOR = [("Revisits", "fx:repeated_state_rate"), ("No-ops", "tr:noop_rate"), ("Invalid actions", "fx:invalid_rate")]
XMAX = {"fx:repeated_state_rate": 1.0, "tr:noop_rate": 0.6, "fx:invalid_rate": 0.4}  # each panel its own range

# y positions: top to bottom, with a gap between groups
ys, y, last = [], 0.0, 0
for _, _, g in ROWS:
    if g != last:
        y -= 0.6
        last = g
    ys.append(y)
    y -= 1.0

delta = [None if run == GRPO else data.cmp("seen", f"{run}_step30", f"{GRPO}_step30") for _, run, _ in ROWS]
beh = {k: [(data.win(run, k, 0, 5), data.win(run, k, 25, 30)) for _, run, _ in ROWS] for _, k in BEHAVIOR}

UP, DOWN = "#257de0", "#ec4647"  # validated diverging pair (CVD dE 23.1, normal 34.2, both >= 3:1)
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "STIXGeneral"], "mathtext.fontset": "stix",
    "font.size": 8, "pdf.fonttype": 42, "axes.linewidth": 0.6,
})
fig, axes = plt.subplots(1, 4, figsize=(6.3, 2.3), sharey=True, gridspec_kw=dict(width_ratios=[1.55, 1, 1, 1]))
fig.subplots_adjust(left=0.135, right=0.99, bottom=0.17, top=0.82, wspace=0.14)


def style(ax, title, xlabel):
    ax.set_title(title, fontsize=8, color=INK, pad=4)
    ax.set_xlabel(xlabel, color=INK2, labelpad=2)
    ax.tick_params(axis="both", length=0, pad=2, colors=INK2)
    ax.grid(axis="x", color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)


# (a) difference in success from GRPO
ax = axes[0]
ax.axvline(0, color=AXIS, linewidth=0.8)
for yy, d in zip(ys, delta):
    if d is None:
        continue
    ax.barh(yy, d["d"], height=0.6, color=UP if d["d"] > 0 else DOWN)
    ax.plot([d["lo"], d["hi"]], [yy, yy], color=INK, linewidth=0.7)
    tip = d["hi"] + 1.2 if d["d"] > 0 else d["lo"] - 1.2
    ax.text(tip, yy, f"{d['d']:+.1f}".replace("-", "−"), ha="left" if d["d"] > 0 else "right", va="center",
            color=INK, fontsize=7.5)
ax.set_xlim(-31, 43)
ax.set_xticks([-20, 0, 20, 40])
ax.set_yticks(ys)
ax.set_yticklabels([r[0] for r in ROWS])
ax.tick_params(axis="y", colors=INK)
style(ax, "Success vs GRPO", r"$\Delta$ success (%)")

# (b)-(d) share of steps, start -> end of training
for ax, (title, key) in zip(axes[1:], BEHAVIOR):
    vals = beh[key]
    ax.axvline(vals[0][1], color=AXIS, linewidth=0.8, zorder=0)  # GRPO at the end of training
    for yy, (a, b) in zip(ys, vals):
        ax.annotate("", xy=(b, yy), xytext=(a, yy),
                    arrowprops=dict(arrowstyle="-|>,head_length=0.35,head_width=0.18", color=INK2, lw=0.8,
                                    shrinkA=2.4, shrinkB=2.6) if abs(b - a) > 0.06 * XMAX[key] else None)
        ax.scatter([a], [yy], s=12, facecolors="white", edgecolors=INK2, linewidths=0.7, zorder=3)
        ax.scatter([b], [yy], s=12, color=INK, edgecolors="white", linewidths=0.4, zorder=4)
    m = XMAX[key]
    ax.set_xlim(-0.03 * m, m)
    ticks = [0, m / 2, m]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{t:.2f}".rstrip("0").rstrip(".").lstrip("0") or "0" for t in ticks])
    style(ax, title, "Share of steps")

axes[0].set_ylim(ys[-1] - 0.6, ys[0] + 0.6)
axes[0].text(-0.02, 1.0, "Penalty charges", transform=axes[0].transAxes, ha="right", va="bottom", color=INK2,
             fontsize=7.5, fontstyle="italic")
handles = [Line2D([], [], marker="s", ls="", ms=5, color=UP, label="Gain"),
           Line2D([], [], marker="s", ls="", ms=5, color=DOWN, label="Loss"),
           Line2D([], [], color=INK, lw=0.7, label="95% interval"),
           Line2D([], [], marker="o", ls="", ms=3.6, mfc="white", mec=INK2, mew=0.7, label="Start of training"),
           Line2D([], [], marker="o", ls="", ms=3.6, color=INK, mec="white", mew=0.4, label="End of training"),
           Line2D([], [], color=AXIS, lw=0.8, label="GRPO at the end")]
fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.57, 1.0), ncol=6, frameon=False, fontsize=7.5,
           handlelength=1.3, handletextpad=0.4, columnspacing=1.4, borderaxespad=0.1)

out = Path(__file__).with_suffix(".pdf")
fig.savefig(out)
for i, ((label, _, _), d) in enumerate(zip(ROWS, delta)):
    sd = "" if d is None else f"{d['d']:+.1f} [{d['lo']:.1f}, {d['hi']:.1f}]"
    print(f"{label:20s} {sd:20s}", "  ".join(f"{t} {beh[k][i][0]:.2f}->{beh[k][i][1]:.2f}" for t, k in BEHAVIOR))
