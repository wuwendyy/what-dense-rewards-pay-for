"""Offline test of the verl advantage patch on a fake batch (no Ray/GPU)."""
import numpy as np
import pytest

torch = pytest.importorskip("torch")
from omegaconf import OmegaConf

import fluxpo_verl.patches as P
from couplings import make_coupling
from estimators import make_estimator


class FakeData:
    def __init__(self, nt, mask):
        self.non_tensor_batch = nt
        self.batch = {"response_mask": mask}

    def __len__(self):
        return self.batch["response_mask"].shape[0]


def _batch(rng, n_groups=3, G=4, dup_last=True):
    rows = []
    for g in range(n_groups):
        for i in range(G):
            T = int(rng.integers(2, 6)); h = [5]
            for _ in range(T):
                h.append(max(0, h[-1] + int(rng.choice([-1, 0, 1]))))
            ok = bool(rng.random() < 0.4)
            obs = [f"You arrive at loc {k}. Your task is to: put a hot apple in fridge." for k in range(T + 1)]
            for s in range(T):
                rows.append(dict(uid=f"u{g}", traj_uid=f"t{g}{i}", fx_step=s, anchor_obs=obs[s], fx_next_obs=obs[s + 1],
                                 fx_hstar_before=float(h[s]), fx_hstar_after=float(h[s + 1]),
                                 fx_hash_before=str(h[s]), fx_hash_after=str(h[s + 1]), fx_cmd="go to x",
                                 fx_task="put a hot apple in fridge", episode_rewards=10.0 * ok,
                                 is_action_valid=True, tok=int(rng.integers(3, 9))))
    if dup_last:
        rows.append(dict(rows[-1]))   # distributed padding copy
    nt = {k: np.array([r[k] for r in rows], dtype=object) for k in rows[0] if k != "tok"}
    nt["fx_step"] = np.array([r["fx_step"] for r in rows])
    L = 10
    mask = torch.zeros(len(rows), L)
    for j, r in enumerate(rows):
        mask[j, :r["tok"]] = 1
    return FakeData(nt, mask)


@pytest.mark.parametrize("est,cp,kw", [("E1", "C1", {"beta": 0.25}), ("E3", "C2", {"eta": 0.25}),
                                        ("E1~shuffle", "C1", {}), ("E3", "C5", {"c": 0.5})])
def test_fx_compute_advantage_runs_and_copies_share_advantage(tmp_path, est, cp, kw):
    rng = np.random.default_rng(0)
    P._STATE.update(config=OmegaConf.create({"fx": {"log_dir": str(tmp_path), "coupling": cp}}),
                    estimator=make_estimator(est), coupling=make_coupling(cp, **kw), step=0)
    d = _batch(rng)
    out = P.fx_compute_advantage(d, "grpo")
    adv = out.batch["advantages"]
    assert adv.shape == d.batch["response_mask"].shape
    a = (adv * d.batch["response_mask"]).sum(-1) / d.batch["response_mask"].sum(-1)
    assert torch.isclose(a[-1], a[-2])            # padding copy gets the same advantage
    assert (tmp_path / "fx_steps.jsonl").exists()
    import gzip, json
    recs = [json.loads(x) for x in gzip.open(tmp_path / "traj" / "step_000.jsonl.gz", "rt")]
    assert len(recs) == 12 and all(len(r["adv"]) == r["T"] == len(r["valid"]) for r in recs)
    assert all(len(r["phi"]) == len(r["hstar"]) == r["T"] + 1 for r in recs)


def test_val_track_writes_per_game_records(tmp_path):
    P._STATE.update(config=OmegaConf.create({"fx": {"log_dir": str(tmp_path)}}), step=10)

    class M:
        pass
    m = M()
    m.fx_val = [dict(game=P._game({"extra.gamefile": f"/a/b/task{k}/trial_{k}/game.tw-pddl"}), won=False, T=0,
                     done=False, invalid=0) for k in range(3)]
    P._val_track(m, [dict(won=False, is_action_valid=False)] * 3, [False] * 3, [0] * 3)
    P._val_track(m, [dict(won=True), dict(won=False), dict(won=False)], [True, False, False], [10, 0, 0])
    P._val_track(m, [dict(won=False)] * 3, [True, True, False], [0, 0, 0])
    import json
    r = [json.loads(x) for x in open(tmp_path / "val" / "val_step010.jsonl")]
    assert r[0]["game"] == "task0/trial_0" and r[0]["won"] and r[0]["T"] == 2 and r[0]["invalid"] == 1
    assert (not r[1]["won"]) and r[1]["T"] == 3 and r[2]["T"] == 3
