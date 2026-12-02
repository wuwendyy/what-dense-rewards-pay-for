"""PREREG_v2 §4-5: seal manifest and the one-shot unsealing of the Stage 5 primary endpoint.

  python -m analysis.stage5_endpoint manifest
      Hash every sealed Stage 5 eval file; write results/babel/stage5/sealed_manifest.json.
      Reads *.meta.json and the file bytes for sha256 only -- it never parses a success field.
      The manifest is committed BEFORE any sealed file is opened (§5.2).

  FLUXPO_UNSEAL=1 python -m analysis.stage5_endpoint unseal
      Verifies the hashes against the committed manifest, then computes the §4 statistics for all
      selected arms at once -> results/babel/stage5/primary_endpoint.json + analysis/babel/STAGE5_ENDPOINT.md

Primary endpoint: sealed valid_unseen success after step 50, per-game success = mean of 4 attempts,
seeds pooled by averaging per-game success over seeds, 10,000-replicate game-paired bootstrap.
Primary comparisons, in order, for every selected arm X:
    P1: X - C0        does the method beat outcome-only GRPO?
    P2: X - E3C1      does it beat the arm PREREG_v1 confirmed?
Holm correction runs over the FULL set of P1 and P2 comparisons (2 x number of selected arms).
The C0 and E3C1 references are Stage 2's seed-1-3 sealed files, reused with their original manifests
and never re-hashed or re-evaluated (§2, §5 last paragraph).

A pooled effect whose seeds disagree in sign is reported as seed-dependent and is NOT claimed as a
method effect, whatever the pooled interval says (§4 decision rule).
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import sys

from analysis.endpoint import compare

W = os.environ.get("FX_WORK_DIR") or f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
RES = os.environ.get("FX_RESULTS_DIR", "results/babel")
ANA = os.environ.get("FX_ANALYSIS_DIR", "analysis/babel")
MAN = f"{RES}/stage5/sealed_manifest.json"
OUT = f"{RES}/stage5/primary_endpoint.json"
MD = f"{ANA}/STAGE5_ENDPOINT.md"
SCREEN = f"{RES}/stage5/screen_summary.json"
SEEDS = (1, 2, 3)
# The §6a deadline cut, as amended by PREREG_v3 (2026-12-05 00:00 ET; v2 had 2026-12-02, calibrated against
# the poster-printing date rather than the 2026-12-07 report deadline). §6a excludes a run that has not
# reached step 50 by this moment "whatever step it reached", so it is a deadline on TIME, not only on the
# eval step tag: a run that reaches 50 afterwards must not enter the primary comparison.
# src/train/autopilot.sbatch holds the same value (FX_STAGE5_CUT) and tests/test_stage5_endpoint.py asserts
# the two agree. Change it only through a new committed PREREG version.
CUT_ISO = os.environ.get("FX_STAGE5_CUT", "2026-12-05 00:00:00")
# references reused from Stage 2 (not re-run, not re-hashed)
REFS = {"C0": "s2_01_C0", "E3C1": "s2_04_E3C1"}
LABEL = {"s5_B3_MVPO": "MVPO-style", "s5_N4_C1L": "C1L (FluxPO + anti-loop)",
         "s5_N7_C0L": "C0 + anti-loop only", "C0": "C0 (GRPO)", "E3C1": "E3·C1 (FluxPO)"}


def selected():
    """The arms the frozen wave-1 rule picked, as run-name stems without the seed suffix."""
    d = json.load(open(SCREEN))
    sel = d.get("selection_wave2") or d.get("provisional_selection") or []
    if not d.get("selection_wave2"):
        print("WARNING: wave-1 selection is not final in screen_summary.json; using the provisional list")
    return [re.sub(r"_s\d+$", "", s) for s in sel]


def sealed_path(stem, seed):
    """Sealed eval file for one run, accepting the plain and the _step50 form the autopilot writes.

    The autopilot tags an eval with the run's REAL step count, so a run that stopped one step short is
    written as `_step49` and would simply not be found here — the seed would vanish from the comparison
    with no trace. That silent drop is worse than an excluded seed, so anything tagged with a step other
    than 50 is reported loudly and then excluded (PREREG_v2 §6a excludes it either way).
    """
    for cand in (f"{W}/eval/sealed_{stem}_s{seed}_step50.jsonl", f"{W}/eval/sealed_{stem}_s{seed}.jsonl"):
        if os.path.exists(cand):
            return cand
    others = sorted(glob.glob(f"{W}/eval/sealed_{stem}_s{seed}_step*.jsonl"))
    for o in others:
        m = re.search(r"_step(\d+)\.jsonl$", o)
        print(f"EXCLUDED {stem}_s{seed}: sealed eval is tagged step {m.group(1) if m else '?'}, not 50 "
              f"({os.path.basename(o)}) — the run did not reach step 50, so PREREG_v2 §6a excludes it")
    return None


def cut_epoch():
    import datetime
    return datetime.datetime.fromisoformat(CUT_ISO).timestamp()


def finished_after_cut(stem, seed):
    """§6a is a deadline on time: a run whose merged actor appeared after the cut is excluded even if it
    later reached step 50 and so carries a valid _step50 sealed file."""
    d = f"{W}/runs/{stem}_s{seed}/final_hf"
    if not os.path.isdir(d):
        return False
    if os.path.getmtime(d) <= cut_epoch():
        return False
    import datetime
    print(f"EXCLUDED {stem}_s{seed}: merged actor appeared "
          f"{datetime.datetime.fromtimestamp(os.path.getmtime(d)):%Y-%m-%d %H:%M}, after the PREREG_v2 §6a "
          f"cut ({CUT_ISO}) — §6a excludes it whatever step it reached")
    return True


def _git_tracked(path):
    """True if git tracks this path, i.e. the manifest has been committed."""
    import subprocess
    try:
        rel = os.path.relpath(os.path.abspath(path), os.path.dirname(os.path.dirname(
            os.path.dirname(os.path.abspath(__file__)))))
        r = subprocess.run(["git", "ls-files", "--error-unmatch", rel],
                           capture_output=True, text=True, timeout=20)
        return r.returncode == 0
    except Exception:
        return False      # cannot tell -> do not block the normal build


def manifest():
    """`missing` and `excluded` are different things and must not share a list.

    A run still finishing its sealed eval must BLOCK the manifest; a run that §6a has excluded never will
    have one, and blocking on it stalls the chain forever. Both used to land in `missing`, so any seed that
    missed the cut - the case the pre-registration explicitly provides for - would have left the manifest
    permanently uncommittable and produced no endpoint at all, with a symptom indistinguishable from "still
    waiting" (the D56 and D81 pattern again).
    """
    man, missing, excluded = {}, [], []
    for stem in selected():
        for s in SEEDS:
            run = f"{stem}_s{s}"
            if finished_after_cut(stem, s):
                excluded.append(f"{run} (merged actor appeared after the {CUT_ISO} cut)")
                continue
            p = sealed_path(stem, s)
            if not p:
                # sealed_path already printed why if it found an eval tagged at the wrong step
                if glob.glob(f"{W}/eval/sealed_{stem}_s{s}_step*.jsonl"):
                    excluded.append(f"{run} (sealed eval tagged at a step other than 50)")
                else:
                    missing.append(run)
                continue
            if not os.path.exists(p + ".meta.json"):
                print(f"skip (eval still writing, no meta yet): {os.path.basename(p)}")
                missing.append(run)
                continue
            meta = json.load(open(p + ".meta.json"))
            man[f"{stem}_s{s}"] = dict(file=os.path.basename(p), sha256=hashlib.sha256(open(p, "rb").read()).hexdigest(),
                                       n_lines=sum(1 for _ in open(p)), meta={k: meta[k] for k in sorted(meta) if k != "success"})
    # The whole protective value of the manifest is that it was COMMITTED before anyone saw a number: the
    # commit is what dates the hashes. Rewriting a committed manifest destroys that, and silently - if a
    # sealed eval had changed in the meantime, re-hashing it makes `verify` pass against the new bytes and
    # the change becomes invisible. So once the file is git-tracked, refuse. An untracked file is the normal
    # build-until-complete loop and is rewritten freely.
    if os.path.exists(MAN) and _git_tracked(MAN) and os.environ.get("FX_REMANIFEST") != "1":
        sys.exit(f"REFUSING to rewrite {MAN}: it is committed, and that commit is the evidence that the "
                 f"hashes were fixed before any number was read.\n"
                 f"  To check the sealed files against it, run `verify` - that is what it is for.\n"
                 f"  If re-sealing is genuinely intended (e.g. a seed was excluded after the cut), set "
                 f"FX_REMANIFEST=1 and record why in DECISIONS; the new commit will be dated accordingly.")
    os.makedirs(os.path.dirname(MAN), exist_ok=True)
    json.dump(dict(runs=man, seeds=list(SEEDS), reused_from_stage2=REFS, missing=missing,
                   excluded=excluded), open(MAN, "w"), indent=1)
    print(f"wrote {MAN}: {len(man)} sealed files hashed" + (f"; STILL MISSING {missing}" if missing else "; complete"))
    for e in excluded:
        print(f"  EXCLUDED under §6a, not blocking: {e}")
    if excluded:
        print(f"  {len(excluded)} seed(s) excluded. An arm that loses EVERY seed is reported as not confirmed and "
              f"leaves the Holm scope (§6a); `unseal` prints that and the reduced scope — put it in the report.")
    if missing:
        print("PREREG_v2 §5.1: do not unseal until every selected wave-2 run has reached step 50 or been killed under §6.")


def unseal():
    if os.environ.get("FLUXPO_UNSEAL") != "1":
        sys.exit("refusing: set FLUXPO_UNSEAL=1 (PREREG_v2 §5)")
    man = json.load(open(MAN))["runs"]
    if not man:
        sys.exit(f"{MAN} has no hashed files; run `manifest` first and commit it before unsealing")
    # 1. verify every hash against the committed manifest BEFORE reading any success field
    for k, m in sorted(man.items()):
        p = f"{W}/eval/{m['file']}"
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h != m["sha256"]:
            sys.exit(f"HASH MISMATCH for {k}: manifest {m['sha256'][:12]} vs file {h[:12]} — the sealed file changed after sealing")
    print(f"verified {len(man)} sealed hashes against {MAN}")

    arms = {}
    for stem in selected():
        paths = [f"{W}/eval/{man[f'{stem}_s{s}']['file']}" for s in SEEDS if f"{stem}_s{s}" in man]
        if len(paths) != len(SEEDS):
            print(f"NOTE {stem}: {len(paths)} of {len(SEEDS)} seeds (PREREG_v2 §6 budget cut; shortfall reported)")
        arms[stem] = paths
    for name, stem in REFS.items():
        arms[name] = [p for s in SEEDS if (p := f"{W}/eval/sealed_{stem}_s{s}_step50.jsonl") and os.path.exists(p)]
        if len(arms[name]) != len(SEEDS):
            arms[name] = [f"{W}/eval/sealed_{stem}_s{s}.jsonl" for s in SEEDS]

    # 2. all primary comparisons in one call, so Holm runs over the full set (2 x arms).
    # §6a allows an arm to lose EVERY seed. Such an arm has no data to compare, so it cannot enter P1/P2:
    # it is reported as not confirmed and its two comparisons leave the Holm scope. That has to be said out
    # loud, because a smaller scope raises every surviving arm's adjusted threshold and so flatters it.
    # Before this guard, compare() died on exactly that case with an opaque TypeError out of pooled([]) -
    # during a one-shot unseal, after the manifest was already committed.
    dropped = [stem for stem in selected() if not arms.get(stem)]
    live = [stem for stem in selected() if arms.get(stem)]
    for stem in dropped:
        print(f"NOT CONFIRMED {stem}: no seed reached step 50 by the cut (PREREG_v2 §6a). Its P1 and P2 "
              f"comparisons are OUT of the Holm scope; the wave-1 number is NOT promoted.")
    if dropped:
        print(f"Holm scope is therefore {2 * len(live)} comparisons, not {2 * len(selected())} - a smaller "
              f"scope raises each surviving arm's adjusted threshold, so state this in the report.")
    if not live:
        sys.exit("every selected arm lost every seed; there is no primary endpoint to compute")
    pairs = [(stem, ref) for stem in live for ref in ("C0", "E3C1")]
    res = compare(arms, pairs)
    for k, r in res.items():
        signs = {1 if s["diff"] > 0 else (-1 if s["diff"] < 0 else 0) for s in r["seed_level"]}
        r["seed_dependent"] = bool(len({x for x in signs if x}) > 1)
        r["claim"] = ("seed-dependent (not claimed as a method effect)" if r["seed_dependent"]
                      else "beneficial" if r["beneficial"] else "null")
    out = dict(comparisons=res, arms={k: [os.path.basename(p) for p in v] for k, v in arms.items()},
               n_comparisons=len(pairs), holm_scope="all P1 and P2 comparisons together", seeds=list(SEEDS))
    json.dump(out, open(OUT, "w"), indent=1, default=float)

    f = lambda v: f"{100 * v:+.1f}"
    L = ["# Stage 5 primary endpoint (auto-generated: `python -m analysis.stage5_endpoint unseal`)", "",
         "Sealed `valid_unseen` after step 50, 4 attempts per game at T = 0.4, seeds pooled by averaging per-game "
         f"success over seeds {list(SEEDS)}; 10,000-replicate game-paired bootstrap; Holm over all {len(pairs)} "
         "comparisons together (PREREG_v2 §4). The C0 and E3·C1 references are Stage 2's sealed runs, reused. "
         f"Hashes verified against `{MAN}` before any success field was read. Data: `{OUT}`.", "",
         "| comparison | pooled diff | 95% CI | Holm α | Holm lower bound | per-seed diffs | verdict |",
         "|---|---|---|---|---|---|---|"]
    for k, r in res.items():
        a, b = k.split(" - ")
        seeds = ", ".join(f(s["diff"]) for s in r["seed_level"])
        L.append(f"| **{LABEL.get(a, a)}** − {LABEL.get(b, b)} | {f(r['diff'])} | [{f(r['ci95'][0])}, {f(r['ci95'][1])}] | "
                 f"{r['holm_alpha']:.4f} | {f(r['holm_lower'])} | {seeds} | {r['claim']} |")
    L += ["", "A pooled effect whose seeds disagree in sign is reported as seed-dependent and is not claimed as a method "
          "effect, whatever the pooled interval says. The three evaluation splits overlap 97.9–99.1% in game templates "
          "and are not independent replications."]
    os.makedirs(os.path.dirname(MD), exist_ok=True)
    open(MD, "w").write("\n".join(L) + "\n")
    print(f"wrote {MD}")
    for k, r in res.items():
        print(f"  {k:34} {f(r['diff'])} [{f(r['ci95'][0])}, {f(r['ci95'][1])}] Holm-lb {f(r['holm_lower'])}  {r['claim']}")


def verify():
    """Re-check the Stage 5 sealed files against the committed manifest. sha256 only, no success parsed, no
    flag needed — run it before unsealing and again when writing the report."""
    if not os.path.exists(MAN):
        sys.exit(f"{MAN} does not exist yet; run `manifest` once every selected run has reached step 50")
    man = json.load(open(MAN))["runs"]
    ok = bad = miss = 0
    for k, m in sorted(man.items()):
        p = f"{W}/eval/{m['file']}"
        if not os.path.exists(p):
            miss += 1; print(f"   MISSING {k}: {m['file']}"); continue
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h == m["sha256"]:
            ok += 1
        else:
            bad += 1; print(f"   MISMATCH {k}: manifest {m['sha256'][:12]} vs file {h[:12]}")
    print(f"{len(man)} hashed: {ok} byte-identical, {bad} changed, {miss} missing")
    if bad or miss:
        sys.exit("sealed evidence does not match the committed manifest")


if __name__ == "__main__":
    {"manifest": manifest, "unseal": unseal, "verify": verify}[(sys.argv[1:] or ["manifest"])[0]]()
