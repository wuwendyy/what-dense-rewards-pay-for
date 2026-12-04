"""Put the unsealed Stage 5 primary endpoint into the progress page's data file.

This is the result the whole project exists to produce, and until now the page showed only Stage 2's
endpoint and wave-1's unsealed screen - the ranking PREREG_v2 §7.1 forbids reporting on its own. It reads
`primary_endpoint.json`, which the one-shot unseal wrote, so the page cannot drift from it.

Writes `s5_ep` and leaves every other key untouched.

PYTHONPATH=src python -m analysis.site_data_endpoint
"""
from __future__ import annotations

import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(REPO, "results/babel/stage5/primary_endpoint.json")
DATA = os.path.join(REPO, "analysis/babel/site/data.json")
LABEL = {"s5_B3_MVPO": "MVPO 式", "s5_N4_C1L": "C1L：进度 + 反绕圈",
         "s5_N7_C0L": "C0L：只有反绕圈（β=0）"}
REF = {"C0": "C0（仅结果奖励）", "E3C1": "E3·C1（FluxPO）"}


def main():
    if not os.path.exists(SRC):
        print(f"{SRC} absent - not unsealed yet; data.json left unchanged")
        return
    js = json.load(open(SRC))
    rows = {}
    for key, r in (js.get("comparisons") or {}).items():
        arm, ref = (key.split(" - ") + [""])[:2]
        arm, ref = arm.strip(), ref.strip()
        rows.setdefault(arm, {"arm": arm, "label": LABEL.get(arm, arm),
                              "mean": r.get("mean_a"), "vs": {}})
        rows[arm]["vs"][ref] = {"ref_label": REF.get(ref, ref), "ref_mean": r.get("mean_b"),
                                "diff": r.get("diff"), "ci": r.get("ci95"),
                                "holm_lower": r.get("holm_lower"),
                                "per_seed": r.get("per_seed"), "claim": r.get("claim")}
    out = {"rows": [rows[a] for a in sorted(rows, key=lambda a: -(rows[a]["mean"] or 0))],
           "n_comparisons": js.get("n_comparisons"), "seeds": js.get("seeds"),
           "holm_scope": js.get("holm_scope")}
    data = json.load(open(DATA))
    data["s5_ep"] = out
    with open(DATA, "w") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"), default=float)
    for r in out["rows"]:
        print(f"  {r['label']:26} {r['mean']:.3f}  " +
              "  ".join(f"vs {k}: {v['diff']*100:+.1f} (Holm-lb {v['holm_lower']*100:+.1f})"
                        for k, v in r["vs"].items()))
    print(f"wrote {DATA}  (s5_ep: {len(out['rows'])} arms, {out['n_comparisons']} comparisons)")


if __name__ == "__main__":
    main()
