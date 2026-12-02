"""The §6 flag had no tests, and half of it could not fire.

`flag()` flags an arm whose cycle mass OR proxy-true gap exceeds 5x the outcome-only reference. C0 has no
progress signal, so its gap is exactly 0, "5 x 0" is 0, and the `gap_thr > 0` guard disabled that half
entirely: the report could say "no arm trips the §6 flag" while only one half had ever been consulted. The
cycle half had a floor (CYCLE_FLOOR) for exactly this degenerate case; the gap half did not (D107).
"""
from __future__ import annotations

import importlib

import pytest


@pytest.fixture
def H(tmp_path, monkeypatch):
    monkeypatch.setenv("FX_RESULTS_DIR", str(tmp_path))
    import analysis.stage5_hacking as mod
    return importlib.reload(mod)


def test_the_gap_half_can_fire_even_though_the_reference_gap_is_exactly_zero(H):
    ref_cyc = {str(i): 0.0 for i in range(30)}
    ref_gap = {str(i): 0.0 for i in range(30)}          # C0: no progress signal, gap is 0 by construction
    monkey = H.series
    H.series = lambda run, m: ({str(i): 0.0 for i in range(30)} if m == "fx:cycle_mass"
                               else {str(i): 2.2 for i in range(30)})
    try:
        f = H.flag("fake_arm", ref_cyc, ref_gap)
    finally:
        H.series = monkey
    assert f["gap_thr"] == pytest.approx(H.GAP_FLOOR), "the floor must take over when 5x the reference is 0"
    assert f["steps_over_gap_thr"] >= H.MIN_FLAG_STEPS
    assert f["flagged"] and "proxy-true gap" in f["reason"], "an arm at the inert-pay arm's gap must flag"


def test_an_arm_inside_the_floor_does_not_flag(H):
    ref = {str(i): 0.0 for i in range(30)}
    monkey = H.series
    # .14 is the worst gap any real Stage 5 arm shows; it must stay well clear of the floor
    H.series = lambda run, m: ({str(i): 0.0 for i in range(30)} if m == "fx:cycle_mass"
                               else {str(i): 0.14 for i in range(30)})
    try:
        f = H.flag("fake_arm", ref, ref)
    finally:
        H.series = monkey
    assert not f["flagged"] and f["steps_over_gap_thr"] == 0


def test_the_cycle_half_still_uses_its_own_floor(H):
    ref = {str(i): 0.0 for i in range(30)}
    monkey = H.series
    H.series = lambda run, m: ({str(i): 3.0 for i in range(30)} if m == "fx:cycle_mass"
                               else {str(i): 0.0 for i in range(30)})
    try:
        f = H.flag("fake_arm", ref, ref)
    finally:
        H.series = monkey
    assert f["cycle_thr"] == pytest.approx(H.CYCLE_FLOOR)
    assert f["flagged"] and "cycle mass" in f["reason"]
