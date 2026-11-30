"""When do two arms' rollouts stop being the same run? (how fast a coupling changes behaviour)

Two arms launched with the same seed play the same game schedule, and if they also land on the same node they
produce byte-identical rollouts at step 0 — same actions, same states, same successes — differing only in the
advantage the coupling assigns. From step 1 the policies have been updated differently, so the rollouts diverge.
The step at which that happens, and how fast identity decays, says how quickly the coupling's credit actually
changes behaviour, and it bounds how literally a small end-of-run difference between the two arms can be read:
a difference measured after the policies have separated is a comparison of two paths, not of one policy with and
without a term.

For each step the module reports the share of the 128 rollouts whose action sequence is identical across the two
arms, plus the same for state traces and success flags, and the share of per-step advantages that differ (which
should be large from step 0, since that is the intended difference).

Reads only training trajectory dumps; no eval file, sealed or not.

PYTHONPATH=src python -m analysis.stage5_divergence [--pair s5_N4_C1L_s1 s5_N7_C0L_s1]
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import os

RES = os.environ.get("FX_RESULTS_DIR", "results/babel")
ANA = os.environ.get("FX_ANALYSIS_DIR", "analysis/babel")
W = os.environ.get("FX_WORK_DIR") or f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
OUT, MD = f"{RES}/stage5/divergence.json", f"{ANA}/STAGE5_DIVERGENCE.md"
# (label, arm A, arm B) — A and B differ only in the coupling kwarg named in the label
PAIRS = [("wave 2, seed 1 (same node)", "s5_N4_C1L_s1", "s5_N7_C0L_s1"),
         ("wave 1, seed 0 (different nodes)", "s5_N4_C1L_s0", "s5_N7_C0L_s0")]


def steps(run):
    out = {}
    for p in sorted(glob.glob(f"{W}/runs/{run}/fx/traj/step_*.jsonl.gz")):
        k = int(os.path.basename(p)[5:-9])
        out[k] = [json.loads(l) for l in gzip.open(p, "rt")]
    return out


def compare(a, b):
    """Per step, how much of the rollout stream is still shared."""
    rows = []
    for k in sorted(set(a) & set(b)):
        xs, ys = a[k], b[k]
        n = min(len(xs), len(ys))
        if not n:
            continue
        same = lambda f: sum(1 for x, y in zip(xs, ys) if x.get(f) == y.get(f)) / n
        adv_diff = sum(1 for x, y in zip(xs, ys) if x.get("adv") != y.get("adv")) / n
        rows.append(dict(step=k, n=n, game=same("game"), actions=same("actions"),
                         state_hash=same("state_hash"), success=same("success"),
                         outcome_adv=same("outcome_adv"), adv_differs=adv_diff))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", nargs=2, metavar=("A", "B"))
    args = ap.parse_args()
    pairs = [("custom", *args.pair)] if args.pair else PAIRS

    out = {}
    for label, ra, rb in pairs:
        a, b = steps(ra), steps(rb)
        if not a or not b:
            print(f"skip {label}: no dumps for {ra if not a else rb}")
            continue
        out[label] = dict(arm_a=ra, arm_b=rb, rows=compare(a, b))
        print(f"{label}: {len(out[label]['rows'])} shared steps")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)

    pc = lambda x: f"{100 * x:.0f}%"
    L = ["# Stage 5 · when do the paired arms stop being the same run? (auto-generated: "
         "`python -m analysis.stage5_divergence`)", "",
         "`N4 C1L` and `N7 C0L` are the same configuration except `beta` (0.25 vs 0.0), launched with the same "
         "seed, so they play the same game schedule. If they also land on the same node they generate identical "
         "rollouts at step 0 and differ only in the advantage the coupling assigns. Once each has taken its own "
         "update the rollouts separate. How fast that happens bounds how literally a small end-of-run difference "
         f"between the two can be read. Data: `{OUT}`.", ""]
    for label, d in out.items():
        L += [f"## {label}", "", f"`{d['arm_a']}` vs `{d['arm_b']}`", "",
              "| step | rollouts | same game | same actions | same states | same success | same outcome part | advantage differs |",
              "|---|---|---|---|---|---|---|---|"]
        for r in d["rows"]:
            L.append(f"| {r['step']} | {r['n']} | {pc(r['game'])} | **{pc(r['actions'])}** | {pc(r['state_hash'])} | "
                     f"{pc(r['success'])} | {pc(r['outcome_adv'])} | {pc(r['adv_differs'])} |")
        rows = d["rows"]
        if rows:
            first = rows[0]
            div = next((r["step"] for r in rows if r["actions"] < 0.999), None)
            L += ["", f"At the first shared step ({first['step']}) the two arms share {pc(first['actions'])} of their "
                  f"action sequences and {pc(first['adv_differs'])} of their per-step advantages already differ. "
                  + (f"Identity is lost from step {div}." if div is not None else "Identity holds across every shared step."), ""]
    L += ["## Reading", "",
          "- Identity at step 0 with differing advantages is the cleanest form this comparison can take: one "
          "policy, one rollout stream, two credit assignments.",
          "- Once the action sequences separate, the arms are two different paths through policy space that happen "
          "to share a starting point and a game schedule. A difference measured at step 50 is therefore a "
          "difference between runs, with run-to-run noise included, which is exactly why the confirmation needs "
          "several seeds (PREREG_v2 §4, §7.1).",
          "- Pairs that ran on different nodes never share rollouts at all: temperature-1.0 sampling with no "
          "per-request seed diverges after the first token once the arithmetic differs (D44).", ""]
    os.makedirs(os.path.dirname(MD), exist_ok=True)
    open(MD, "w").write("\n".join(L) + "\n")
    print(f"wrote {MD}")


if __name__ == "__main__":
    main()
