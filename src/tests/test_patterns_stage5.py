"""The Stage 5 pattern report's data layer and renderer, checked before any wave-2 run exists.

Two things can be verified now: that repointing analysis.patterns at Stage 5 run names composes the right
paths (including the C0 reference that still comes from Stage 2), and that the generic family renderer handles
the real result structure. The renderer is exercised against the committed Stage 2 result file, which has
exactly the shape Stage 5 will produce.
"""
import json
from pathlib import Path

import pytest

import analysis.patterns as P
import analysis.patterns_stage5 as P5

REAL = Path(__file__).resolve().parents[2] / "results/babel/patterns/stage2_patterns.json"


@pytest.fixture(autouse=True)
def _restore():
    keep = {k: getattr(P, k) for k in ("PREFIX", "ARM_PREFIX", "STEP", "REF", "METHODS", "OTHERS", "ARMS", "LABEL")}
    yield
    for k, v in keep.items():
        setattr(P, k, v)


def test_stage2_run_names_are_unchanged_by_the_refactor():
    assert P.run_name("01_C0", 2) == "s2_01_C0_s2"


def test_stage5_arms_resolve_to_s5_runs_while_the_reference_stays_in_stage2(monkeypatch):
    monkeypatch.setattr(P, "PREFIX", "s5_")
    monkeypatch.setattr(P, "ARM_PREFIX", {"01_C0": "s2_"})
    assert P.run_name("N4_C1L", 1) == "s5_N4_C1L_s1"
    assert P.run_name("01_C0", 1) == "s2_01_C0_s1"           # reused, never re-run (PREREG_v2 §2)


def test_eval_path_follows_the_configured_prefix_and_step(monkeypatch, tmp_path):
    monkeypatch.setattr(P, "PREFIX", "s5_")
    monkeypatch.setattr(P, "STEP", 50)
    monkeypatch.setattr(P, "W", str(tmp_path))
    (tmp_path / "eval").mkdir()
    f = tmp_path / "eval" / "seen_s5_N7_C0L_s3_step50.jsonl"
    f.write_text("")
    assert P.eval_path("seen", "N7_C0L", 3) == str(f)


@pytest.mark.skipif(not REAL.exists(), reason="needs the committed Stage 2 pattern result")
def test_renderer_builds_a_table_per_family_from_the_real_result_shape():
    res = json.load(open(REAL))
    arms = ["04_E3C1", "11_E3C6l025"]
    P5.LABEL5 = {"01_C0": "C0", "04_E3C1": "E3C1", "11_E3C6l025": "E3C6"}
    md = P5.render(res, arms)
    assert "## Pattern families" in md
    # every family whose diffs exist in the result gets a heading; one that does not is skipped, not crashed on
    present = [t for b, path, t in P5.FAMILIES if P5._dig(res, b, path)]
    assert len(present) >= 4
    for t in present:
        assert f"### {t}" in md
    for b, path, t in P5.FAMILIES:
        if not P5._dig(res, b, path):
            assert f"### {t}" not in md
    hdr = [l for l in md.splitlines() if l.startswith("| metric |")]
    assert hdr and all(l.count("|") == len(arms) + 3 for l in hdr)
    # a diff whose interval excludes zero is marked, and per-seed values are shown
    assert "**" in md and md.count("(+") + md.count("(-") > 10


@pytest.mark.skipif(not REAL.exists(), reason="needs the committed Stage 2 pattern result")
def test_renderer_flags_quick_mode_so_a_dev_run_cannot_be_mistaken_for_a_result():
    res = json.load(open(REAL))
    res["meta"]["quick"] = True
    assert "QUICK mode" in P5.render(res, ["04_E3C1"])


def test_family6_pools_nothing_instead_of_crashing_when_no_method_has_paired_games():
    """D59: PREREG_v2 §6a lets an arm lose every seed, and Stage 5's evals simply may not exist yet. With no
    method arm present, pd.concat raised "No objects to concatenate" and took the whole pattern analysis
    down - the §4 secondary deliverable would have died on exactly the case the pre-registration allows."""
    import pandas as pd
    import analysis.patterns as P
    cols = ["arm", "game", "seed", "success", "mix_examine", "mix_go to", "T", "noop", "no_new_state"]
    # only the reference arm is present; every method arm is absent
    seen = pd.DataFrame([[P.REF, "g1", 1, 1.0, .1, .5, 10, .2, .7],
                         [P.REF, "g2", 1, 0.0, .1, .5, 12, .3, .8]], columns=cols)
    res = P.family6(seen)
    assert res["pooled_methods"]["method_wins"]["n_pairs"] == 0
    assert "nothing to pool" in res["pooled_methods"]["method_wins"]["note"]
    assert res["pooled_methods"]["c0_wins"]["n_pairs"] == 0
