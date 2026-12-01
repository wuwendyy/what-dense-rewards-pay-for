"""Export per-game success of every UNSEALED end-of-run evaluation, for collaborators without work-dir access.

Without these files a collaborator cannot run a game-paired comparison against our arms, and from Stage 5 on
the anti-loop arms are the bar any new method has to clear — so `s5_*` has to be in here, which the 2026-11-28
hand export missed (request `2026-12-01_stage5_cut_and_autopilot_zh.md` §4). This replaces that hand export
with something re-runnable, so the next wave costs one command.

Sealing: only `seen_*` and `probe_*` are read. `sealed_*` is refused explicitly rather than merely not matched,
so a future glob change cannot quietly start exporting the sealed split.

PYTHONPATH=src python -m analysis.export_pergame [--prefix s5_]
"""
from __future__ import annotations

import argparse
import glob
import json
import os

from analysis.endpoint import per_game

W = os.environ.get("FX_WORK_DIR") or f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
OUT = os.path.join(os.environ.get("FX_RESULTS_DIR", "results/babel"), "eval_pergame")
README = """Per-game success (mean over attempts) of every unsealed end-of-run evaluation (valid_seen = `seen_*`,
train-probe = `probe_*`), exported so collaborators without read access to the work dir can run game-paired
comparisons (`analysis.endpoint.paired_diff`). Sealed valid_unseen files are not exported.

Regenerate with `PYTHONPATH=src python -m analysis.export_pergame` (see `src/analysis/export_pergame.py`).
Each file is `{"source": <jsonl name>, "n_games": int, "per_game_success": {game: mean over attempts}}`.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefix", default="", help="only export runs whose name starts with this, e.g. s5_")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    written = skipped = 0
    for split in ("seen", "probe"):
        for p in sorted(glob.glob(f"{W}/eval/{split}_{a.prefix}*.jsonl")):
            name = os.path.basename(p)
            if name.startswith("sealed_") or "_sealed" in name:
                raise SystemExit(f"refusing to export a sealed file: {name}")
            if not os.path.getsize(p):
                skipped += 1
                continue
            pg = per_game(p)
            if not pg:
                skipped += 1
                continue
            dest = os.path.join(OUT, name.replace(".jsonl", ".json"))
            prev = json.load(open(dest)) if os.path.exists(dest) else None
            payload = {"source": name, "n_games": len(pg), "per_game_success": pg}
            if prev == payload:
                continue
            with open(dest, "w") as fh:
                json.dump(payload, fh, indent=1)
            written += 1
    with open(os.path.join(OUT, "README.md"), "w") as fh:
        fh.write(README)
    print(f"{OUT}: {written} file(s) written or updated, {skipped} empty source(s) skipped, "
          f"{len(glob.glob(os.path.join(OUT, '*.json')))} total")


if __name__ == "__main__":
    main()
