"""The Stage 5 status command: does it name the right next action, and does it notice a lost run?

The value of this command is that a hand-over costs one command instead of an archaeology session, so what
matters is that each gate moves the "next action" to the right place, and that a run which is neither
finished nor queued is called out rather than counted as merely waiting.
"""
import importlib
import json
import os

import pytest


def _run_dir(root, run, steps, final=False):
    d = root / "runs" / run / "fx" / "traj"
    d.mkdir(parents=True, exist_ok=True)
    for k in range(steps):
        (d / f"step_{k:03d}.jsonl.gz").write_bytes(b"")
    if final:
        (root / "runs" / run / "final_hf").mkdir(parents=True, exist_ok=True)


@pytest.fixture()
def st(tmp_path, monkeypatch, capsys):
    res = tmp_path / "res"
    (res / "stage5").mkdir(parents=True)
    (res / "stage5" / "selection.txt").write_text("s5_A\n")
    (tmp_path / "eval").mkdir()
    monkeypatch.setenv("FX_RESULTS_DIR", str(res))
    monkeypatch.setenv("FX_WORK_DIR", str(tmp_path))
    import analysis.stage5_status as m
    m = importlib.reload(m)
    m.SEEDS = (1, 2)
    return m, tmp_path, res, capsys


def test_waiting_while_runs_are_short(st):
    m, work, res, cap = st
    _run_dir(work, "s5_A_s1", 10)
    _run_dir(work, "s5_A_s2", 0)
    m.queue = lambda: {"fx_s5_A_s1": ("RUNNING", "node1", "1:00:00", "111"), "fx_s5_A_s2": ("PENDING", "", "0:00", "112")}
    m.main()
    out = cap.readouterr().out
    assert "2 run(s) short of step 50" in out and "§5.1" in out
    assert "ATTENTION" not in out


def test_a_run_that_is_neither_finished_nor_queued_is_called_out(st):
    m, work, res, cap = st
    _run_dir(work, "s5_A_s1", 10)
    _run_dir(work, "s5_A_s2", 50, final=True)
    m.queue = lambda: {}                      # s5_A_s1 vanished from the queue unfinished
    m.main()
    out = cap.readouterr().out
    assert "ATTENTION" in out and "fx_s5_A_s1" in out
    assert "1 run(s) already at step 50" in out


def test_all_complete_points_at_the_manifest_then_the_unseal(st):
    m, work, res, cap = st
    for s in (1, 2):
        _run_dir(work, f"s5_A_s{s}", 50, final=True)
    m.queue = lambda: {}
    m.main()
    out = cap.readouterr().out
    assert "stage5_endpoint manifest" in out and "COMMIT" in out
    assert "short of step" not in out


def test_a_complete_manifest_points_at_verify_and_unseal(st):
    m, work, res, cap = st
    for s in (1, 2):
        _run_dir(work, f"s5_A_s{s}", 50, final=True)
    json.dump({"runs": {"s5_A_s1": {}, "s5_A_s2": {}}, "missing": []}, open(m.MAN, "w"))
    m.queue = lambda: {}
    m.main()
    out = cap.readouterr().out
    assert "verify" in out and "FLUXPO_UNSEAL=1" in out
    assert "2 hashed, 0 still missing" in out


def test_an_incomplete_manifest_says_so_instead_of_unsealing(st):
    m, work, res, cap = st
    for s in (1, 2):
        _run_dir(work, f"s5_A_s{s}", 50, final=True)
    json.dump({"runs": {"s5_A_s1": {}}, "missing": ["s5_A_s2"]}, open(m.MAN, "w"))
    m.queue = lambda: {}
    m.main()
    out = cap.readouterr().out
    assert "1 missing file(s)" in out and "FLUXPO_UNSEAL" not in out


def test_no_frozen_selection_is_refused_clearly(st):
    m, work, res, cap = st
    os.remove(m.SEL_TXT)
    m.main()
    assert "no frozen selection" in cap.readouterr().out


def test_failure_flag_reads_only_the_current_jobs_log(st):
    """D58: globbing every arm_fx_<run>_*.out replayed failures from cancelled, already-resubmitted jobs, so
    the flag cried wolf after every resubmission - and a stale alarm is what hides a real one."""
    m, work, res, cap = st
    logs = work / "logs"
    logs.mkdir()
    _run_dir(work, "s5_A_s1", 0)
    (logs / "arm_fx_s5_A_s1_111.out").write_text("[launch] auto-requeue after rc=1 on babel-bad-01\n")   # old, cancelled
    (logs / "arm_fx_s5_A_s1_222.out").write_text("starting up, no failure yet\n")                        # current
    m.queue = lambda: {"fx_s5_A_s1": ("PENDING", "", "0:00", "222")}
    m.SEEDS = (1,)
    m.main()
    out = cap.readouterr().out
    assert "babel-bad-01" not in out, "a cancelled job's failure was replayed as if current"
    # and the flag still fires when the CURRENT job is the one failing
    (logs / "arm_fx_s5_A_s1_222.out").write_text("[launch] auto-requeue after rc=1 on babel-bad-02\n" * 2)
    m.main()
    out = cap.readouterr().out
    assert "2 requeue(s) after failure, 2 on babel-bad-02" in out


def test_cut_projection_flags_a_run_that_cannot_finish(tmp_path, monkeypatch, capsys):
    """The projection exists to catch a seed that was never going to finish BEFORE the cut drops it, so the
    case that must not be silent is the one that misses."""
    import glob as _g
    import os as _o
    import time as _t
    import importlib
    import analysis.stage5_status as st
    importlib.reload(st)
    w = tmp_path / "work"
    (w / "runs/s5_X_s1/fx/traj").mkdir(parents=True)
    # three dumps 3 hours apart -> 180 min/step; 47 steps left is ~141 h, far past any near cut
    now = _t.time()
    for i, k in enumerate((0, 1, 2)):
        p = w / f"runs/s5_X_s1/fx/traj/step_{k}.jsonl.gz"
        p.write_text("")
        _o.utime(p, (now - (2 - i) * 10800, now - (2 - i) * 10800))
    monkeypatch.setattr(st, "W", str(w))
    monkeypatch.setattr(st, "SEEDS", (1,))
    monkeypatch.setattr("analysis.stage5_endpoint.CUT_ISO",
                        __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    st.deadline_lines(["s5_X"], {"fx_s5_X_s1": ("RUNNING", "n1", "1:00", "1")})
    out = capsys.readouterr().out
    assert "WILL MISS THE CUT" in out and "180 min/step" in out


@pytest.mark.parametrize("node,exc,want", [
    ("babel-m5-32", "babel-m5-32,babel-p5-24", True),
    ("babel-m5-32", "babel-m5-[16,32],babel-p5-24", True),
    ("babel-m5-32", "babel-m5-[16-40]", True),
    ("babel-m5-32", "babel-m5-[16,24],babel-p5-24", False),
    ("babel-u9-20", "babel-m5-32,babel-p5-[16,24,28]", False),
    ("babel-u9-20", "babel-u9-[16,20]", True),
])
def test_covered_expands_scontrol_ranges(node, exc, want):
    """scontrol collapses node lists, so a plain substring test would call babel-m5-32 protected by
    babel-m5-[16,24]. Getting this backwards would hide exactly the failure it exists to catch."""
    from analysis.stage5_status import _covered
    assert _covered(node, exc) is want


def test_stale_exclude_is_reported(monkeypatch, capsys):
    """A job keeps the --exclude it was submitted with across every requeue (D85), so the tool must say
    which bad nodes an in-flight job is still exposed to. Silence here is what cost two days."""
    import analysis.stage5_status as st

    class _R:
        stdout = "ExcNodeList=babel-p5-24"

    monkeypatch.setattr(st.subprocess, "run", lambda *a, **k: _R())
    st.stale_exclude_lines({st.ALL: [("fx_s5_FAKE_s1", "PENDING", "", "", "999")]})
    out = capsys.readouterr().out
    assert "stale node excludes" in out and "babel-m5-32" in out and "scontrol update" in out
