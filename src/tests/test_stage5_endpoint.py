"""PREREG_v2 §4-5 wiring: the seal manifest and the one-shot unseal, on synthetic sealed files.

Checks the parts that must not be wrong on the day the real files land: the manifest hashes every
selected run without reading a success field, a changed sealed file is refused, Holm runs over the
full set of 2 x arms comparisons, and a pooled effect whose seeds disagree in sign is reported as
seed-dependent rather than claimed.
"""
import importlib
import json
import os
import hashlib

import pytest


def _write_eval(path, per_game):
    path = str(path)
    """One sealed eval file: 4 attempts per game, success rate per game as given."""
    with open(path, "w") as f:
        for g, rate in per_game.items():
            for a in range(4):
                f.write(json.dumps({"game": g, "attempt": a, "success": a < round(rate * 4)}) + "\n")
    json.dump({"split": "valid_unseen", "temperature": 0.4, "n_games": len(per_game)}, open(path + ".meta.json", "w"))


@pytest.fixture()
def env(tmp_path, monkeypatch):
    w, res, ana = tmp_path / "work", tmp_path / "results", tmp_path / "analysis"
    (w / "eval").mkdir(parents=True)
    (res / "stage5").mkdir(parents=True)
    ana.mkdir(parents=True)
    monkeypatch.setenv("FX_WORK_DIR", str(w))
    monkeypatch.setenv("FX_RESULTS_DIR", str(res))
    monkeypatch.setenv("FX_ANALYSIS_DIR", str(ana))
    monkeypatch.setenv("FLUXPO_UNSEAL", "1")
    json.dump({"selection_wave2": ["s5_A_s0", "s5_B_s0"]}, open(res / "stage5" / "screen_summary.json", "w"))
    games = [f"g{i}" for i in range(40)]
    # arm A beats both references on every seed; arm B is positive pooled but flips sign across seeds
    for seed in (1, 2, 3):
        _write_eval(w / "eval" / f"sealed_s5_A_s{seed}_step50.jsonl", {g: 0.75 for g in games})
        _write_eval(w / "eval" / f"sealed_s5_B_s{seed}_step50.jsonl", {g: (0.75 if seed < 3 else 0.0) for g in games})
        _write_eval(w / "eval" / f"sealed_s2_01_C0_s{seed}_step50.jsonl", {g: 0.25 for g in games})
        _write_eval(w / "eval" / f"sealed_s2_04_E3C1_s{seed}_step50.jsonl", {g: 0.5 for g in games})
    import analysis.stage5_endpoint as se
    return importlib.reload(se)


def test_manifest_hashes_every_selected_run_and_matches_the_bytes(env):
    env.manifest()
    man = json.load(open(env.MAN))
    assert sorted(man["runs"]) == [f"s5_{a}_s{s}" for a in "AB" for s in (1, 2, 3)]
    assert not man["missing"]
    for k, m in man["runs"].items():
        raw = open(f"{env.W}/eval/{m['file']}", "rb").read()
        assert m["sha256"] == hashlib.sha256(raw).hexdigest()
        assert m["n_lines"] == 160
        assert "success" not in m["meta"]          # sealing: the manifest never records an outcome


def test_unseal_refuses_a_sealed_file_that_changed_after_sealing(env):
    env.manifest()
    p = f"{env.W}/eval/sealed_s5_A_s1_step50.jsonl"
    open(p, "a").write(json.dumps({"game": "g0", "attempt": 9, "success": True}) + "\n")
    with pytest.raises(SystemExit, match="HASH MISMATCH"):
        env.unseal()


def test_unseal_refuses_without_the_explicit_flag(env, monkeypatch):
    env.manifest()
    monkeypatch.delenv("FLUXPO_UNSEAL")
    with pytest.raises(SystemExit, match="FLUXPO_UNSEAL"):
        env.unseal()


def test_holm_covers_both_comparisons_of_every_arm(env):
    env.manifest()
    env.unseal()
    out = json.load(open(env.OUT))
    assert out["n_comparisons"] == 4                     # 2 arms x (P1 vs C0, P2 vs E3C1)
    assert sorted(out["comparisons"]) == ["s5_A - C0", "s5_A - E3C1", "s5_B - C0", "s5_B - E3C1"]
    # the strictest Holm alpha is alpha/m over the four comparisons, not alpha/2 per arm
    assert min(r["holm_alpha"] for r in out["comparisons"].values()) == pytest.approx(0.05 / 4)


def test_consistent_arm_is_beneficial_and_the_sign_flipping_arm_is_reported_seed_dependent(env):
    env.manifest()
    env.unseal()
    c = json.load(open(env.OUT))["comparisons"]
    a = c["s5_A - C0"]
    assert a["diff"] == pytest.approx(0.5, abs=1e-6) and a["claim"] == "beneficial"
    assert not a["seed_dependent"] and a["holm_lower"] > 0
    b = c["s5_B - C0"]
    assert b["diff"] > 0 and b["seed_dependent"] and b["claim"].startswith("seed-dependent")


def test_verify_passes_on_untouched_files_and_fails_on_a_changed_one(env, capsys):
    env.manifest()
    env.verify()
    out = capsys.readouterr().out
    assert "6 byte-identical" in out and "0 changed" in out
    open(f"{env.W}/eval/sealed_s5_A_s2_step50.jsonl", "a").write("\n")
    with pytest.raises(SystemExit, match="does not match"):
        env.verify()


def test_verify_refuses_before_a_manifest_exists(env):
    with pytest.raises(SystemExit, match="does not exist yet"):
        env.verify()


def test_a_seed_that_stopped_short_is_reported_not_silently_dropped(env, capsys):
    """The autopilot tags an eval with the real step count, so a run short of 50 lands as _step49. Finding
    nothing and moving on would delete a seed from the comparison without a trace."""
    import os
    os.rename(f"{env.W}/eval/sealed_s5_A_s3_step50.jsonl", f"{env.W}/eval/sealed_s5_A_s3_step49.jsonl")
    os.rename(f"{env.W}/eval/sealed_s5_A_s3_step50.jsonl.meta.json", f"{env.W}/eval/sealed_s5_A_s3_step49.jsonl.meta.json")
    assert env.sealed_path("s5_A", 3) is None
    out = capsys.readouterr().out
    assert "EXCLUDED s5_A_s3" in out and "step 49" in out and "§6a" in out
    env.manifest()
    man = json.load(open(env.MAN))
    # §6a EXCLUDES it, which is not the same as "still waiting": it must not be in `missing`, or the
    # manifest can never be committed and the chain stalls forever on a seed that will never arrive (D102).
    assert "s5_A_s3" not in man["runs"] and not man["missing"]
    assert any("s5_A_s3" in e for e in man["excluded"])


def test_stage5_cut_is_single_sourced():
    """The §6a cut lives in two places that must agree: the analysis and the autopilot that submits the
    sealed evals. If they drift, one of them silently applies a different rule than the pre-registration."""
    import pathlib
    import analysis.stage5_endpoint as se
    sbatch = (pathlib.Path(__file__).resolve().parents[1] / "train" / "autopilot.sbatch").read_text()
    assert f"FX_STAGE5_CUT:-{se.CUT_ISO}" in sbatch, (se.CUT_ISO, "autopilot.sbatch holds a different cut")


def test_a_run_that_finished_after_the_cut_is_excluded_even_with_a_valid_step50_file(env, monkeypatch):
    """§6a excludes on time, not only on the step tag. Without this the autopilot would keep submitting
    sealed evals after the cut and those runs would quietly join the primary comparison."""
    import os
    import time
    d = f"{env.W}/runs/s5_A_s1/final_hf"
    os.makedirs(d, exist_ok=True)
    monkeypatch.setattr(env, "CUT_ISO", "2000-01-01 00:00:00")      # everything finished "after" the cut
    os.utime(d, (time.time(), time.time()))
    assert env.finished_after_cut("s5_A", 1) is True
    env.manifest()
    man = json.load(open(env.MAN))
    assert "s5_A_s1" not in man["runs"] and not man["missing"]
    assert any("s5_A_s1" in e for e in man["excluded"])
    # a run with no merged actor at all is not misreported as a late finisher
    assert env.finished_after_cut("s5_A", 2) is False


def test_an_arm_that_lost_every_seed_leaves_the_holm_scope_instead_of_crashing(tmp_path):
    """PREREG_v2 §6a explicitly allows an arm to lose every seed. Before this was handled, compare() died
    with an opaque TypeError out of pooled([]) — during the one-shot unseal, after the manifest was already
    committed. The arm must leave the Holm scope, and the reduced scope must be announced, because a smaller
    scope raises every survivor's adjusted threshold."""
    import json as _j
    import pytest as _pt
    from analysis.stage5_endpoint import compare

    def mk(name, p):
        fp = tmp_path / name
        fp.write_text("\n".join(_j.dumps({"game": f"g{g}", "success": int(g % 10 < p * 10)})
                                for g in range(40)))
        return str(fp)

    arms = {"A": [mk("a1.jsonl", .4), mk("a2.jsonl", .4)],
            "C0": [mk("c1.jsonl", .2), mk("c2.jsonl", .2)],
            "GONE": []}
    # the guard refuses clearly instead of dying inside pooled()
    with _pt.raises(ValueError, match="no per-seed files"):
        compare(arms, [("A", "C0"), ("GONE", "C0")], n_boot=200)
    # and with the dead arm left out, the remaining comparison still runs
    res = compare({k: v for k, v in arms.items() if v}, [("A", "C0")], n_boot=200)
    assert "A - C0" in res and res["A - C0"]["holm_alpha"] is not None


def test_a_seed_that_has_not_finished_yet_still_blocks_the_manifest(env, capsys):
    """The other half of D102: `excluded` must not block, but a seed whose sealed eval has simply not been
    written yet MUST — otherwise the manifest gets committed before the data it is meant to seal."""
    os.remove(f"{env.W}/eval/sealed_s5_A_s3_step50.jsonl")      # seed 3 of arm A not evaluated yet
    env.manifest()
    man = json.load(open(env.MAN))
    assert "s5_A_s3" in man["missing"], "an unfinished seed must block the manifest"
    assert not man.get("excluded"), "nothing is excluded in this scenario"
    assert "STILL MISSING" in capsys.readouterr().out


def test_per_seed_stats_pair_by_seed_number_not_by_position(tmp_path):
    """§6a lets an arm lose its MIDDLE seed, giving [1, 3] against a reference's [1, 2, 3]. Pairing by
    position then compares seed 3 with seed 2 and drops the rest, and since the seed-sign rule is computed
    from these entries, a mispairing can flip a verdict either way with nothing in the output to show it.

    The first fix for this parsed the seed with a loose `_s(\\d+)`, which matched the ARM prefix instead -
    5 from `sealed_s5_A_s1_...` - so the seed maps shared no keys, the per-seed list came out EMPTY and
    `seed_dependent` could never fire again. That is the direction that makes every arm look cleaner, which
    is why this test checks the seed numbers themselves and not just that something came back.
    """
    from analysis.endpoint import _seed_map, compare

    def mk(name, p):
        fp = tmp_path / name
        fp.write_text("\n".join(json.dumps({"game": f"g{g}", "success": int(g % 10 < p * 10)})
                                for g in range(40)))
        return str(fp)

    arm = [mk("sealed_s5_A_s1_step50.jsonl", .5), mk("sealed_s5_A_s3_step50.jsonl", .5)]
    ref = [mk("sealed_s2_01_C0_s1_step50.jsonl", .2), mk("sealed_s2_01_C0_s2_step50.jsonl", .2),
           mk("sealed_s2_01_C0_s3_step50.jsonl", .2)]
    assert sorted(_seed_map(arm)) == [1, 3] and sorted(_seed_map(ref)) == [1, 2, 3]
    res = compare({"A": arm, "C0": ref}, [("A", "C0")], n_boot=200)["A - C0"]
    assert [x["seed"] for x in res["seed_level"]] == [1, 3]
    # and a path with no seed tag falls back to positional pairing rather than silently emptying the list
    plain = [mk("a.jsonl", .5), mk("b.jsonl", .5)]
    assert _seed_map(plain) == {}
    assert len(compare({"A": plain, "C0": plain}, [("A", "C0")], n_boot=200)["A - C0"]["seed_level"]) == 2


def test_the_whole_chain_runs_with_a_seed_excluded_by_the_cut(env, capsys):
    """End-to-end over the §6a path: manifest → verify → unseal with one seed excluded.

    Every piece has its own test, but the pieces had never been run in sequence on this path, and that is
    where the two stalls of D102 lived: `manifest` put an excluded seed in `missing`, and the autopilot gate
    re-derived the same decision differently. If this ever regresses, the symptom in production is silence.
    """
    # arm B loses seed 3: its merged actor appears after the cut
    os.remove(f"{env.W}/eval/sealed_s5_B_s3_step50.jsonl")
    os.makedirs(f"{env.W}/runs/s5_B_s3/final_hf", exist_ok=True)
    os.utime(f"{env.W}/runs/s5_B_s3/final_hf", (2 ** 31, 2 ** 31))   # far future => after any cut

    env.manifest()
    man = json.load(open(env.MAN))
    assert not man["missing"], "an excluded seed must not block the manifest"
    assert any("s5_B_s3" in e for e in man["excluded"])
    assert "s5_B_s3" not in man["runs"] and len(man["runs"]) == 5

    env.verify()
    out = capsys.readouterr().out
    assert "0 changed" in out or "byte-identical" in out

    env.unseal()
    res = json.load(open(env.OUT))["comparisons"]
    # both arms still tested; B now pools 2 seeds, and its per-seed entries are labelled 1 and 2
    assert "s5_A - C0" in res and "s5_B - C0" in res
    assert [x["seed"] for x in res["s5_B - C0"]["seed_level"]] == [1, 2]
    assert [x["seed"] for x in res["s5_A - C0"]["seed_level"]] == [1, 2, 3]
    # And the point of §6a's warning, visible here: arm B flips sign on seed 3, so excluding that seed turns
    # it from seed-dependent into plainly beneficial. The machinery is right; the REPORT has to say which
    # seeds each arm actually pooled, which is why seed_level now carries its seed number (D103).
    assert not res["s5_B - C0"]["seed_dependent"]


def test_a_committed_manifest_refuses_to_be_rewritten(env, monkeypatch, capsys):
    """The manifest's protective value is that its COMMIT dates the hashes. Rewriting a committed one
    destroys that silently: re-hashing a changed sealed file makes `verify` pass against the new bytes.
    An untracked manifest is the normal build-until-complete loop and must stay rewritable."""
    import pytest as _pt
    env.manifest()                                  # untracked: builds fine
    assert os.path.exists(env.MAN)
    env.manifest()                                  # still untracked: still fine
    monkeypatch.setattr(env, "_git_tracked", lambda p: True)
    with _pt.raises(SystemExit) as e:
        env.manifest()
    assert "REFUSING" in str(e.value) and "verify" in str(e.value)
    monkeypatch.setenv("FX_REMANIFEST", "1")
    env.manifest()                                  # explicit override works
