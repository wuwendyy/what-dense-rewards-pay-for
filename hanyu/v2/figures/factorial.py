"""Figure: progress credit and the revisit penalty, separately and together (ALFWorld unseen split, seeds 1-3).

Run from the repository root:  python3 report/hanyu/v2/figures/factorial.py
Writes report/hanyu/v2/figures/factorial.pdf.

Sources (confirmatory endpoints, success on the 134 unseen tasks):
  results/babel/stage2/primary_endpoint.json  primary["04_E3C1 - 01_C0"]        GRPO and progress reward (ours)
  results/babel/stage5/primary_endpoint.json  comparisons["s5_N7_C0L - C0"]     revisit penalty
  results/babel/stage5/primary_endpoint.json  comparisons["s5_N4_C1L - C0"]     both
Each bar is GRPO's success plus the gain over it. The last bar splits the combined gain into the penalty's gain alone
(s5_N7_C0L - C0) and what progress credit adds on top of the penalty (s5_N4_C1L - s5_N7_C0L).
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[4]  # figures/ -> v2/ -> hanyu/ -> report/ -> repo
s2 = json.loads((ROOT / "results/babel/stage2/primary_endpoint.json").read_text())["primary"]["04_E3C1 - 01_C0"]
s5 = json.loads((ROOT / "results/babel/stage5/primary_endpoint.json").read_text())["comparisons"]
pen, both = s5["s5_N7_C0L - C0"], s5["s5_N4_C1L - C0"]


def seeds(comp, key):
    return [100 * s[key] for s in comp["seed_level"]]


grpo = 100 * s2["mean_b"]
rows = [  # label, [(segment length, color, inside label)], seed-level success
    ("GRPO", [], seeds(s2, "mean_b")),
    ("+ progress reward", [(100 * s2["diff"], "prog")], seeds(s2, "mean_a")),
    ("+ revisit penalty", [(100 * pen["diff"], "pen")], seeds(pen, "mean_a")),
    ("+ both", [(100 * pen["diff"], "pen"), (100 * (both["mean_a"] - pen["mean_a"]), "prog")], seeds(both, "mean_a")),
]
totals = [grpo, 100 * s2["mean_a"], 100 * pen["mean_a"], 100 * both["mean_a"]]

# Palette: categorical slots 1-2 of the validated default (adjacent CVD dE 26.6, normal 35.2); GRPO in neutral gray.
COLOR = {"pen": "#f47230", "prog": "#257de0", "base": "#cfcfcf"}
INK, INK2, AXIS = "#191919", "#666666", "#c2c2c2"

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "STIXGeneral"], "mathtext.fontset": "stix",
    "font.size": 8, "pdf.fonttype": 42, "axes.linewidth": 0.6,
})
fig, ax = plt.subplots(figsize=(3.03, 1.6))
H = 0.56  # bar thickness (band = 1)
for i, (label, segs, sd) in enumerate(rows):
    y = len(rows) - 1 - i
    ax.barh(y, grpo, height=H, color=COLOR["base"], edgecolor="white", linewidth=0.8)
    left = grpo
    for length, kind in segs:
        ax.barh(y, length, left=left, height=H, color=COLOR[kind], edgecolor="white", linewidth=0.8)
        ax.text(left + length / 2, y, f"+{length:.1f}", ha="center", va="center", color="white", fontsize=7)
        left += length
    # Seeds sit just above the bar, clear of the labels inside it.
    ax.scatter(sd, [y + H / 2 + 0.13] * len(sd), s=11, color=INK, edgecolors="white", linewidths=0.5, zorder=3)
    ax.text(1.015, y, f"{totals[i]:.1f}", transform=ax.get_yaxis_transform(), ha="left", va="center", color=INK)

ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r[0] for r in rows][::-1])
ax.set_xlim(0, 60)
ax.set_xticks([0, 20, 40, 60])
ax.set_ylim(-0.55, len(rows) - 0.25)
ax.set_xlabel("Success rate (%)", color=INK2, labelpad=2)
ax.tick_params(axis="both", length=0, pad=2, colors=INK2)
ax.tick_params(axis="y", colors=INK)
ax.grid(axis="x", color="#e7e7e7", linewidth=0.5)
ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(AXIS)

handles = [Patch(color=COLOR["base"], label="GRPO"), Patch(color=COLOR["pen"], label="Revisit penalty"),
           Patch(color=COLOR["prog"], label="Progress reward"),
           plt.Line2D([], [], marker="o", ls="", ms=3.3, color=INK, mec="white", mew=0.5, label="Seed")]
fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=4, frameon=False, fontsize=7,
           handlelength=1.0, handletextpad=0.4, columnspacing=0.9, borderaxespad=0.1)

out = Path(__file__).with_suffix(".pdf")
# Fixed canvas at the ACL column width (219.1pt), so the text prints at its set size.
fig.subplots_adjust(left=0.30, right=0.89, bottom=0.23, top=0.85)
fig.savefig(out)
print(out, [round(t, 1) for t in totals])
