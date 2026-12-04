"""Tests for the track's invalid-action penalty hook (run: cd src && python -m pytest -q prm_track/test_inv_penalty.py)."""
from types import SimpleNamespace

import numpy as np
import pytest

from couplings import make_coupling
from fluxpo.types import PhiResult, Trajectory
from prm_track.inv_penalty import InvPenalty, apply_inv_penalty, install


def _traj(i, success, states, valid):
    T = len(valid)
    assert len(states) == T + 1
    return Trajectory("g", f"t{i}", "put a hot apple in fridge", [f"obs{s}" for s in states], [f"a{j}" for j in range(T)],
                      success, action_tokens=[10] * T, extras={"state_hash": [str(s) for s in states], "valid": list(valid)})


def _group():
    return [_traj(0, True, [0, 1, 2, 3], [True, True, True]),
            _traj(1, False, [0, 0, 1, 1, 0], [False, True, False, True]),     # invalid turns leave the state unchanged
            _traj(2, False, [0, 1, 0], [True, True])]


def _phis(g):   # a flat potential: C1L's progress term is zero, so beta=0 or not, only the penalties move credit
    return [PhiResult(np.zeros(t.T + 1)) for t in g]


def test_c0_plus_penalty_is_c0_minus_centred_invalid_indicator():
    g, c = _group(), 0.15
    base = make_coupling("C0")(g, _phis(g))
    out = InvPenalty(make_coupling("C0"), c)(g, _phis(g))
    inv = [np.zeros(3), np.array([1.0, 0, 1, 0]), np.zeros(2)]
    m = 2 / 9
    for a, b, v in zip(out.advantages, base.advantages, inv):
        assert np.allclose(a, b - c * (v - m))
    assert np.isclose(out.diagnostics["inv_rate"], m)
    added = np.concatenate([a - b for a, b in zip(out.advantages, base.advantages)])
    assert np.isclose(added.sum(), 0.0)                 # centred: moves credit, adds none


def test_anti_loop_plus_penalty_adds_exactly_the_same_term():
    g, c = _group(), 0.15
    cl = dict(beta=0.0, kappa=0.15)
    base = make_coupling("C1L", **cl)(g, _phis(g))
    out = InvPenalty(make_coupling("C1L", **cl), c)(g, _phis(g))
    m = 2 / 9
    for a, b, t in zip(out.advantages, base.advantages, g):
        v = 1.0 - np.asarray(t.extras["valid"], float)
        assert np.allclose(a, b - c * (v - m))
    assert "loop_rate" in out.diagnostics and "inv_rate" in out.diagnostics


def test_no_invalid_turns_leaves_advantages_unchanged():
    g = [_traj(0, True, [0, 1, 2], [True, True]), _traj(1, False, [0, 1, 0], [True, True])]
    base = make_coupling("C0")(g, _phis(g))
    out = apply_inv_penalty(g, make_coupling("C0")(g, _phis(g)), 0.15)
    for a, b in zip(out.advantages, base.advantages):
        assert np.allclose(a, b)


def test_wrapper_forwards_attributes():
    inner = make_coupling("C1L", beta=0.0, kappa=0.15)
    w = InvPenalty(inner, 0.15)
    assert w.kappa == 0.15 and w.order_preserving == inner.order_preserving
    assert w.name == "C1L+inv0.15"
    assert hasattr(w, "begin_batch") == hasattr(inner, "begin_batch")


def test_missing_valid_flags_fail_loudly():
    t = Trajectory("g", "t0", "x", ["a", "b"], ["go"], False, extras={"state_hash": ["0", "1"]})
    with pytest.raises(ValueError):
        apply_inv_penalty([t], make_coupling("C0")([t], _phis([t])), 0.15)


def test_install_wraps_fx_coupling_and_refuses_native(monkeypatch):
    import sys
    fake = SimpleNamespace(_STATE={"coupling": make_coupling("C0")})
    monkeypatch.setitem(sys.modules, "fluxpo_verl.patches", fake)
    import fluxpo_verl
    monkeypatch.setattr(fluxpo_verl, "patches", fake, raising=False)
    install(SimpleNamespace(fx={"inv_kappa": 0.15}))
    assert isinstance(fake._STATE["coupling"], InvPenalty)
    install(SimpleNamespace(fx={"inv_kappa": 0}))       # off: no second wrap
    assert not isinstance(fake._STATE["coupling"].inner, InvPenalty)
    fake._STATE["coupling"] = None
    with pytest.raises(ValueError):
        install(SimpleNamespace(fx={"inv_kappa": 0.15}))
