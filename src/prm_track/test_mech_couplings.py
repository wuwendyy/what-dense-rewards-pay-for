"""Tests for the anti-loop mechanism arms (run: cd src && python -m pytest -q prm_track/test_mech_couplings.py)."""
import numpy as np

import prm_track.mech_couplings  # noqa: F401  (registers C1Lself, C1Lshuf)
from couplings import make_coupling
from fluxpo.types import PhiResult, Trajectory


def _traj(i, success, states):
    T = len(states) - 1
    return Trajectory("g7", f"t{i}", "put a hot apple in fridge", [f"o{s}" for s in states], [f"a{j}" for j in range(T)],
                      success, action_tokens=[10] * T, extras={"state_hash": [str(s) for s in states]})


def _group():
    # t1: a self-loop (1->1), a genuine return (2->1), another self-loop (1->1); t2: return to start; t0 clean.
    return [_traj(0, True, [0, 1, 2, 3]),
            _traj(1, False, [0, 1, 1, 2, 1, 1]),
            _traj(2, False, [0, 1, 0])]


def _phis(g):
    return [PhiResult(np.zeros(t.T + 1)) for t in g]


def _added(name, g, **kw):
    """The per-turn term the coupling adds on top of C0 (flat Phi, so beta contributes nothing)."""
    base = make_coupling("C0")(g, _phis(g)).advantages
    out = make_coupling(name, beta=0.0, kappa=0.15, **kw)(g, _phis(g))
    return [a - b for a, b in zip(out.advantages, base)], out


def test_self_and_returns_split_the_anti_loop_term_exactly():
    g = _group()
    full, _ = _added("C1L", g)
    selfp, _ = _added("C1Lself", g)
    ret, _ = _added("C1Lret", g)
    for f, s, r in zip(full, selfp, ret):
        assert np.allclose(f, s + r)
    assert not all(np.allclose(s, 0) for s in selfp) and not all(np.allclose(r, 0) for r in ret)


def test_self_fires_only_on_unchanged_state():
    g = _group()
    selfp, out = _added("C1Lself", g)
    x = [np.zeros(3), np.array([0, 1, 0, 0, 1.0]), np.zeros(2)]
    m = 2 / 10
    for s, xi in zip(selfp, x):
        assert np.allclose(s, -0.15 * (xi - m))
    assert np.isclose(out.diagnostics["loop_rate"], m)


def test_placebo_keeps_count_and_mean_but_moves_targets():
    g = _group()
    full, _ = _added("C1L", g)
    shuf, out = _added("C1Lshuf", g)
    assert np.allclose(np.sort(np.concatenate(full)), np.sort(np.concatenate(shuf)))   # same multiset of terms
    assert np.isclose(np.concatenate(shuf).sum(), 0.0)                                 # centred: adds no credit
    again, _ = _added("C1Lshuf", g)
    assert all(np.allclose(a, b) for a, b in zip(shuf, again))                         # deterministic
    moved = [not all(np.allclose(a, b) for a, b in zip(_added("C1Lshuf", g, seed=s)[0], full)) for s in range(10)]
    assert any(moved)                                                                  # targets are not the real ones
    assert 0.0 <= out.diagnostics["shuf_on_real_revisit"] <= 1.0


def test_registered_and_order_preserving_like_c1l():
    for n in ("C1Lself", "C1Lshuf", "C1Lrn"):
        c = make_coupling(n, beta=0.0, kappa=0.15)
        assert c.name == n and c.order_preserving == make_coupling("C1L", beta=0.0, kappa=0.15).order_preserving


def _traj_obs(i, success, states, obs):
    T = len(states) - 1
    return Trajectory("g8", f"t{i}", "clean some apple and put it in fridge", obs, [f"a{j}" for j in range(T)], success,
                      action_tokens=[10] * T, extras={"state_hash": [str(x) for x in states]})


def test_returns_plus_noops_exempts_information_gathering_only():
    # t0: 0->1 move, 1->1 "Nothing happens.", 1->1 examine (env answers, key unchanged), 1->0 genuine return
    g = [_traj_obs(0, False, [0, 1, 1, 1, 0], ["start", "You arrive.", "Nothing happens.", "On the shelf you see a cup.", "You arrive."]),
         _traj_obs(1, True, [0, 1, 2], ["start", "You arrive.", "You pick up the apple."])]
    rn, out = _added("C1Lrn", g)
    x = [np.array([0, 1, 0, 1.0]), np.zeros(2)]
    m = 2 / 6
    for a, xi in zip(rn, x):
        assert np.allclose(a, -0.15 * (xi - m))
    assert np.isclose(out.diagnostics["info_exempt_rate"], 1 / 6)
    full, _ = _added("C1L", g)                       # C1L also hits the examine step
    assert not np.allclose(full[0], rn[0])


def test_returns_plus_noops_equals_full_anti_loop_when_every_unchanged_step_is_a_noop():
    g = [_traj_obs(0, False, [0, 1, 1, 0], ["start", "You arrive.", "Nothing happens.", "You arrive."]),
         _traj_obs(1, True, [0, 1, 2], ["start", "You arrive.", "You pick up the apple."])]
    full, _ = _added("C1L", g)
    rn, _ = _added("C1Lrn", g)
    for f, r in zip(full, rn):
        assert np.allclose(f, r)
