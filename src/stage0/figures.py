"""Stage 0 figures (static PNG for report/poster) from audit_*.json."""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, MUTED, SURF = "#1a1a19", "#6b6a63", "#fcfcfb"


def kind(name):
    if "~" in name:
        return "placebo"
    if "+" in name:
        return "noisy exact (instrument)"
    return "estimator"


COLORS = {"estimator": BLUE, "placebo": ORANGE, "noisy exact (instrument)": AQUA}


def main(audit, out_prefix):
    d = json.load(open(audit))["estimators"]
    rows = [(k, v) for k, v in d.items() if "skipped" not in v and k != "E1"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), facecolor=SURF)
    ax = axes[0]
    for kd, col in COLORS.items():
        pts = [(v["event_recall"], v["event_precision"], k) for k, v in rows
               if kind(k) == kd and v.get("event_precision") is not None]
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=46, color=col, label=kd,
                   edgecolor=SURF, linewidth=2, zorder=3)
        for x, y, k in pts:
            if kd == "estimator" or k in ("E1~shuffle", "E1+flip0.95/0.25"):
                ax.annotate(k, (x, y), xytext=(5, 4), textcoords="offset points", fontsize=8, color=INK)
    ax.set_xlabel("progress-event recall (vs exact h*)", color=INK)
    ax.set_ylabel("progress-event precision", color=INK)
    ax.set_xlim(0, 1.05); ax.set_ylim(0, 1.05)
    ax.set_title("Detector quality of progress estimators", color=INK, fontsize=11, loc="left")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax = axes[1]
    sel = [k for k, v in rows if v.get("partial_corr_given_outcome") is not None]
    sel.sort(key=lambda k: d[k]["partial_corr_given_outcome"])
    ys = range(len(sel))
    vals = [d[k]["partial_corr_given_outcome"] for k in sel]
    cis = [d[k]["ci95"].get("partial_corr_given_outcome") or [v, v] for k, v in zip(sel, vals)]
    ax.barh(list(ys), vals, color=[COLORS[kind(k)] for k in sel], height=0.6)
    ax.errorbar(vals, list(ys), xerr=[[v - c[0] for v, c in zip(vals, cis)], [c[1] - v for v, c in zip(vals, cis)]],
                fmt="none", ecolor=INK, elinewidth=1, capsize=2)
    ax.set_yticks(list(ys)); ax.set_yticklabels(sel, fontsize=7, color=INK)
    ax.axvline(0, color=MUTED, lw=1)
    ax.set_xlabel("partial corr(est. progress, true progress | outcome), 95% CI", color=INK)
    ax.set_title("Signal beyond the outcome", color=INK, fontsize=11, loc="left")
    for a in axes:
        a.set_facecolor(SURF)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
        a.grid(axis="both", color="#e6e5e0", lw=0.6, zorder=0)
    fig.tight_layout()
    fig.savefig(out_prefix + "_quality.png", dpi=160)
    print("wrote", out_prefix + "_quality.png")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
