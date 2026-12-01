"""Put the Stage 2 behaviour-pattern headlines into the progress page's data file.

The quality question - *what do the methods that work actually reinforce?* - was asked for explicitly and
is the most communicable part of this study: concrete behaviours rather than another interval. It was in
`PATTERNS_STAGE2.md` and on nothing the page showed (D76), so the page could not carry it to the poster
session. This derives the four headline rows from the same json the report quotes, so the page stays
reproducible from the repo and cannot drift from it.

Source: results/babel/patterns/stage2_patterns.json   (valid_seen, seeds pooled, game-paired bootstrap)
Writes: analysis/babel/site/data.json  key `s2_pat`   (every other key untouched)

PYTHONPATH=src python -m analysis.site_data_patterns
"""
from __future__ import annotations

import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(REPO, "results/babel/patterns/stage2_patterns.json")
DATA = os.path.join(REPO, "analysis/babel/site/data.json")

# (key, block, window-path, metric, label, higher-is-better)
ROWS = [
    ("held", "f2_subgoals", ("seen", "diffs"), "held",
     "拿到目标物的局占比", True),
    ("locate_to_hold", "f3_search", ("seen", "all", "diffs"), "locate_to_hold",
     "从第一次看到目标到拿起的步数", False),
    ("finish_given_ready", "f2_subgoals", ("seen", "diffs"), "finish_given_ready",
     "物体就绪后真正完成的比例", True),
    ("wrong_take", "f2_subgoals", ("seen", "diffs"), "wrong_take",
     "每局拿起的非目标物个数", False),
]


def main():
    d = json.load(open(SRC))
    meta = d["meta"]
    arms = list(meta["methods"]) + list(meta["others"])
    out = {"arms": arms, "labels": {a: meta.get("labels", {}).get(a, a) for a in arms}, "rows": []}
    for key, blk, path, metric, label, up in ROWS:
        o = d[blk]
        for p in path:
            o = o[p]
        cells = o.get(metric)
        if not cells:
            print(f"  {key}: absent from {blk}, skipped")
            continue
        ref = next((cells[a]["ref_mean"] for a in arms if a in cells), None)
        row = {"key": key, "label": label, "higher_better": up, "c0": ref, "arms": {}}
        for a in arms:
            v = cells.get(a)
            if not v:
                continue
            row["arms"][a] = {"diff": v["diff"], "ci": v["ci95"],
                              "per_seed": v.get("per_seed"), "robust": bool(v.get("robust"))}
        out["rows"].append(row)
        print(f"  {key:19} C0={ref:.3f}  " + "  ".join(f"{a.split('_', 1)[1]}={row['arms'][a]['diff']:+.3f}"
                                                      for a in arms if a in row["arms"]))
    data = json.load(open(DATA))
    data["s2_pat"] = out
    with open(DATA, "w") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"), default=float)
    print(f"wrote {DATA}  (s2_pat: {len(out['rows'])} rows x {len(arms)} arms)")


if __name__ == "__main__":
    main()
