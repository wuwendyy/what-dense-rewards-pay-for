"""The three-way split of what the anti-loop term penalises, on a hand-built trajectory.

The classification is the whole point of the module, so it is checked against a trajectory where every case is
placed deliberately: an ineffective action, an information-gathering action, a genuine return, and a step that
is not penalised at all. The h* false-positive count is checked on the same trajectory.
"""
import gzip
import json
import importlib

import pytest


@pytest.fixture()
def run(tmp_path, monkeypatch):
    d = tmp_path / "runs" / "arm" / "fx" / "traj"
    d.mkdir(parents=True)
    # states:      A    B    B    B    C    A
    # transitions:   0:A->B  1:B->B  2:B->B  3:B->C  4:C->A
    #   0 new state B                      -> not penalised
    #   1 self-loop, env said nothing      -> ineffective
    #   2 self-loop, env answered          -> information
    #   3 new state C                      -> not penalised
    #   4 back to A, seen at turn 0        -> genuine return; h* drops here, so a false positive
    rec = dict(step=7, T=5, game="g", task="t", success=False,
               state_hash=["A", "B", "B", "B", "C", "A"],
               actions=["go to shelf 1", "take mug 1", "examine shelf 1", "go to desk 1", "go to shelf 1"],
               noop=[False, True, False, False, False],
               hstar=[5, 4, 4, 4, 4, 3])
    with gzip.open(d / "step_007.jsonl.gz", "wt") as f:
        f.write(json.dumps(rec) + "\n")
    monkeypatch.setenv("FX_RESULTS_DIR", str(tmp_path / "res"))
    monkeypatch.setenv("FX_ANALYSIS_DIR", str(tmp_path / "ana"))
    import analysis.stage5_mechanism as m
    m = importlib.reload(m)
    monkeypatch.setattr(m, "W", str(tmp_path))
    return m


def test_each_penalty_kind_is_counted_once(run):
    c = run.analyse("arm", steps=6)["counts"]
    assert c["transitions"] == 5
    assert c["penalised"] == 3
    assert c["ineffective"] == 1          # self-loop with "Nothing happens"
    assert c["information"] == 1          # self-loop where the environment did answer
    assert c["genuine_return"] == 1       # back to a state seen earlier
    assert c["ineffective"] + c["information"] + c["genuine_return"] == c["penalised"]


def test_a_penalised_step_that_made_real_progress_is_counted_as_such(run):
    c = run.analyse("arm", steps=6)["counts"]
    assert c["pen_hstar_known"] == 3
    assert c["pen_hstar_down"] == 1       # only the genuine return lowered h*, 5->4 happens on an unpenalised step


def test_the_information_bucket_keeps_the_action_that_caused_it(run):
    v = run.analyse("arm", steps=6)["verbs"]
    assert v["information"] == {"examine": 1}
    assert v["ineffective"] == {"take": 1}
    assert v["genuine_return"] == {"go to": 1}


def test_a_trajectory_without_state_hashes_is_skipped_not_crashed_on(tmp_path, run, monkeypatch):
    import gzip as gz
    p = tmp_path / "runs" / "arm" / "fx" / "traj" / "step_008.jsonl.gz"
    with gz.open(p, "wt") as f:
        f.write(json.dumps(dict(step=8, T=2, actions=["go to a", "go to b"])) + "\n")
    c = run.analyse("arm", steps=6)["counts"]
    assert c["transitions"] == 5          # unchanged: the record with no state_hash contributes nothing


# ---------------------------------------------------------------- divergence: step index parsing
def test_divergence_parses_every_step_index_distinctly(tmp_path, monkeypatch):
    """A slice that drops one character too many maps step_003 to 0, silently collapsing all steps onto one key
    and comparing different steps as if they were the same one. That is how this module first read 0% identity
    on a pair that is in fact identical."""
    import gzip as gz
    import importlib
    d = tmp_path / "runs" / "arm" / "fx" / "traj"
    d.mkdir(parents=True)
    for k in (0, 3, 12, 49):
        with gz.open(d / f"step_{k:03d}.jsonl.gz", "wt") as f:
            f.write(json.dumps(dict(step=k, actions=["a"], game="g")) + "\n")
    monkeypatch.setenv("FX_WORK_DIR", str(tmp_path))
    import analysis.stage5_divergence as dv
    dv = importlib.reload(dv)
    assert sorted(dv.steps("arm")) == [0, 3, 12, 49]
