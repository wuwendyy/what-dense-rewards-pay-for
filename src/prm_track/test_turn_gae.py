"""Tests for the teammate track's turn-level GAE (run: cd src && python -m pytest -q tests prm_track).

The numpy core runs anywhere; the verl glue tests need torch + verl and are skipped elsewhere (they run on Babel)."""
import gzip
import json

import numpy as np
import pytest

from prm_track.turn_gae import explained_variance, turn_diagnostics, turn_gae


# ------------------------------------------------------------------ numpy core
def test_known_answer_two_turns():
    adv, ret, delta = turn_gae([0.2, 0.5], outcome=1.0, gamma=0.99, lam=0.9)
    assert np.allclose(delta, [0.99 * 0.5 - 0.2, 1.0 - 0.5])
    assert np.allclose(adv, [0.295 + 0.99 * 0.9 * 0.5, 0.5])
    assert np.allclose(ret, adv + np.array([0.2, 0.5]))


def test_perfect_critic_gives_zero_td_error_and_zero_advantage():
    g, T = 0.99, 5
    for o in (0.0, 1.0):
        v = o * g ** (T - 1 - np.arange(T))         # true value of each turn under a known outcome
        adv, ret, delta = turn_gae(v, o, gamma=g, lam=0.9)
        assert np.allclose(delta, 0) and np.allclose(adv, 0) and np.allclose(ret, v)


def test_lambda_one_gamma_one_is_monte_carlo_with_baseline():
    # This is the target verl-agent's shipped PPO gives every turn (whole outcome, learned baseline), i.e. rung 2.
    v = np.array([0.1, 0.4, 0.3, 0.7])
    for o in (0.0, 1.0):
        adv, ret, _ = turn_gae(v, o, gamma=1.0, lam=1.0)
        assert np.allclose(adv, o - v) and np.allclose(ret, o)


def test_all_fail_trajectory_still_gets_nonzero_credit_from_value_differences():
    # Outcome-only GRPO gives exactly zero here; a critic that rates turn 2 higher than turn 1 does not.
    adv, _, delta = turn_gae([0.05, 0.20, 0.10], outcome=0.0, gamma=0.99, lam=0.9)
    assert delta[0] > 0 > delta[1] and np.any(np.abs(adv) > 1e-3)


def test_lambda_zero_is_one_step_td():
    v = np.array([0.3, 0.1, 0.6])
    adv, _, delta = turn_gae(v, 1.0, gamma=0.9, lam=0.0)
    assert np.allclose(adv, delta)


def test_empty_trajectory():
    adv, ret, delta = turn_gae([], 1.0)
    assert adv.size == ret.size == delta.size == 0


def test_explained_variance():
    t = np.array([0.0, 1.0, 0.0, 1.0])
    assert explained_variance(t, t) == pytest.approx(1.0)
    assert explained_variance(np.full(4, t.mean()), t) == pytest.approx(0.0)
    assert explained_variance(t, np.zeros(4)) is None


class _T:
    def __init__(self, gid, ok):
        self.group_id, self.success = gid, ok


def test_diagnostics_isolate_all_fail_groups():
    trajs = [_T("a", False), _T("a", False), _T("b", True), _T("b", False)]
    vals = [np.array([0.1, 0.2]), np.array([0.3]), np.array([0.6, 0.9]), np.array([0.2, 0.1])]
    advs = [np.array([0.5, -0.5]), np.array([0.25]), np.array([1.0, 1.0]), np.array([-1.0, -1.0])]
    d = turn_diagnostics(trajs, vals, advs, advs)
    assert d["turn_allfail_frac_traj"] == 0.5                 # group "a" fails on every attempt
    assert d["turn_allfail_adv_abs_mean"] == pytest.approx((0.5 + 0.5 + 0.25) / 3)
    assert d["turn_v0_mean_success"] == pytest.approx(0.6)
    assert d["turn_v0_mean_fail"] == pytest.approx((0.1 + 0.3 + 0.2) / 3)


# ------------------------------------------------------------------ verl glue (Babel)
def _fake_with_values(seed=0):
    torch = pytest.importorskip("torch")
    pytest.importorskip("verl")
    from tests.test_fx_patch import _batch
    rng = np.random.default_rng(seed)
    d = _batch(rng)                                   # 3 groups x 4 trajectories + one padding copy
    d.batch["values"] = torch.tensor(rng.uniform(0, 1, size=tuple(d.batch["response_mask"].shape)),
                                     dtype=torch.float32)
    return d


def test_apply_turn_gae_matches_core_and_copies_share_targets():
    torch = pytest.importorskip("torch")
    from fluxpo_verl.patches import rows_to_groups
    from prm_track.turn_gae import apply_turn_gae
    d = _fake_with_values()
    v0 = d.batch["values"][:, 0].numpy().astype(float)
    diag = apply_turn_gae(d, gamma=0.99, lam=0.9)
    adv, ret, mask = d.batch["advantages"], d.batch["returns"], d.batch["response_mask"]
    assert adv.shape == ret.shape == mask.shape
    assert torch.allclose(ret[-1], ret[-2]) and torch.allclose(adv[-1], adv[-2])   # padding copy
    groups, rows = rows_to_groups(d)
    raw, got = [], []
    for g in groups:
        for t in g:
            keys = t.extras["row_keys"]
            a, r, _ = turn_gae([v0[rows[k][0]] for k in keys], 1.0 if t.success else 0.0, 0.99, 0.9)
            for k, ah, rh in zip(keys, a, r):
                row = rows[k][0]
                assert ret[row, 0].item() == pytest.approx(rh, abs=1e-5)       # critic target = A + v
                raw.append(ah); got.append((adv[row] * mask[row]).sum().item() / mask[row].sum().item())
    # whitening is a positive affine map of the raw turn advantages
    assert np.corrcoef(raw, got)[0, 1] > 0.999
    assert diag["turn_gamma"] == 0.99 and "turn_ev_vs_outcome" in diag


def test_install_wraps_native_path_and_logs_turn_diagnostics(tmp_path):
    pytest.importorskip("torch")
    from omegaconf import OmegaConf
    import verl.trainer.ppo.ray_trainer as RT
    import fluxpo_verl.patches as P
    from estimators import make_estimator
    from prm_track.turn_gae import install
    cfg = OmegaConf.create({"fx": {"log_dir": str(tmp_path), "coupling": "native", "prm": "turn_gae"},
                            "algorithm": {"adv_estimator": "gae"}})
    P._STATE.update(config=cfg, estimator=make_estimator("E3"), coupling=None, step=0)
    saved = RT.compute_advantage
    try:
        install(cfg)
        d = RT.compute_advantage(_fake_with_values(), "gae")
    finally:
        RT.compute_advantage = saved
    assert "advantages" in d.batch and "returns" in d.batch
    rec = json.loads(open(tmp_path / "fx_steps.jsonl").readline())
    assert "turn_v0_mean" in rec and "turn_allfail_adv_abs_mean" in rec
    traj = [json.loads(x) for x in gzip.open(tmp_path / "traj" / "step_000.jsonl.gz", "rt")]
    assert all(r.get("adv_native") is not None for r in traj)        # analysis.dynamics reads these


def test_install_refuses_wrong_configuration():
    pytest.importorskip("verl")
    from omegaconf import OmegaConf
    from prm_track.turn_gae import install
    with pytest.raises(ValueError):
        install(OmegaConf.create({"fx": {"prm": "turn_gae", "coupling": "C1"}, "algorithm": {"adv_estimator": "gae"}}))
    with pytest.raises(ValueError):
        install(OmegaConf.create({"fx": {"prm": "turn_gae", "coupling": "native"}, "algorithm": {"adv_estimator": "grpo"}}))
