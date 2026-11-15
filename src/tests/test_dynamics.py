"""analysis.dynamics derived metrics on synthetic trajectory records."""
from analysis.dynamics import acquisition_retention, traj_step_metrics


def _rec(uid, success, h, adv, oadv, hashes, actions, game="pick_and_place_simple-x/trial_1"):
    return dict(uid=uid, game=game, task="t", success=success, outcome=None, T=len(adv), hstar=h,
                state_hash=hashes, valid=[True] * len(adv), tokens=[5.0] * len(adv), actions=actions,
                phi=[0.0] * len(h), adv=adv, outcome_adv=oadv, noop=[False, True][:len(adv)])


def test_traj_step_metrics_credit_fidelity_and_state_groups():
    a = _rec("u", True, [3, 2, 1, 0], [1.0, 1.0, 1.0], [0.5, 0.5, 0.5], ["s0", "s1", "s2", "G"], ["a", "b", "c"])
    # failure: progress turn gets negative adv, backward turn gets positive adv, closes a cycle s0->s1->s0
    b = _rec("u", False, [3, 2, 3, 3], [-1.0, 0.5, -0.5], [-0.5, -0.5, -0.5], ["s0", "s1", "s0", "s0"], ["a", "x", "y"])
    m = traj_step_metrics([a, b])
    assert m["vivo_neg_on_progress"] == 0.25          # 4 progress turns, one with negative advantage
    assert m["vivo_pos_on_backward"] == 1.0           # the single backward turn got positive advantage
    assert m["fail_cycle_count"] == 2 and m["fail_positive_credit_share"] == 0.25
    assert m["state_group_return_tied"] == 0.0        # (u,s0) and (u,s1) shared by a success and a failure
    assert m["task_success/pick_and_place"] == 0.5 and m["games_solved_any"] == 1.0


def test_acquisition_retention():
    vg = {10: {"g1": dict(won=True), "g2": dict(won=False), "g3": dict(won=True)},
          20: {"g1": dict(won=True), "g2": dict(won=True), "g3": dict(won=False)}}
    rows, _ = acquisition_retention(vg)
    assert rows[0]["gained"] == 1 and rows[0]["lost"] == 1 and rows[0]["kept"] == 1 and rows[0]["retention"] == .5
