#!/usr/bin/env python3

from __future__ import annotations

import copy
import os
import sys
import unittest

import numpy as np


HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from agentic_regret_algo import compute_exact_regret_advantage  # noqa: E402
from agentic_regretshield_algo import (  # noqa: E402
    compute_regretshield_advantage,
)
from test_agentic_regret_algo import FakeData  # noqa: E402


LAYOUT = {
    "world_size": 1,
    "ppo_mini_batch_size": 6,
    "ppo_micro_batch_size_per_gpu": 6,
    "use_dynamic_bsz": False,
    "loss_agg_mode": "token-mean",
    "multi_turn": False,
    "policy_loss_mode": "vanilla",
    "actor_rollout_n": 1,
}


def rows():
    return [
        # Complete trajectory with progress then neutral.
        dict(
            prompt="p",
            trajectory="complete",
            turn=0,
            outcome=0,
            regret=0,
            h_after=1,
            tokens=1,
        ),
        dict(
            prompt="p",
            trajectory="complete",
            turn=1,
            outcome=0,
            regret=1,
            h_after=1,
            tokens=2,
        ),
        # Incomplete trajectory: regression, missing, progress.
        dict(
            prompt="p",
            trajectory="partial",
            turn=0,
            outcome=0,
            regret=2,
            h_after=2,
            tokens=1,
        ),
        dict(
            prompt="p",
            trajectory="partial",
            turn=1,
            outcome=0,
            regret=np.nan,
            h_after=np.nan,
            tokens=1,
        ),
        dict(
            prompt="p",
            trajectory="partial",
            turn=2,
            outcome=0,
            regret=0,
            h_after=1,
            tokens=1,
        ),
        # A second complete trajectory makes group structure nondegenerate.
        dict(
            prompt="p",
            trajectory="complete2",
            turn=0,
            outcome=1,
            regret=0,
            h_after=0,
            tokens=1,
        ),
    ]


def sequence(data):
    result = []
    mask = data.batch["response_mask"].bool()
    for index in range(mask.shape[0]):
        result.append(
            float(data.batch["advantages"][index][mask[index]][0])
        )
    return np.asarray(result)


class RegretShieldAlgorithmTest(unittest.TestCase):
    def test_complete_matches_lexiflux_and_partial_is_negative_only(self):
        source = rows()
        baseline = FakeData(copy.deepcopy(source))
        compute_exact_regret_advantage(
            baseline,
            beta=0.25,
            cost_cap=2.0,
            variant="progress_flux_global_complete",
            loss_layout=LAYOUT,
        )
        candidate = FakeData(copy.deepcopy(source))
        compute_regretshield_advantage(
            candidate,
            beta=0.25,
            cost_cap=2.0,
            loss_layout=LAYOUT,
        )
        baseline_sequence = sequence(baseline)
        candidate_sequence = sequence(candidate)
        np.testing.assert_allclose(
            candidate_sequence[[0, 1, 5]],
            baseline_sequence[[0, 1, 5]],
            atol=1e-7,
        )
        # The exact regression is lower than the shared failed-trajectory
        # outcome coordinate; missing and progress have equal zero fallback.
        self.assertLess(candidate_sequence[2], candidate_sequence[3])
        self.assertAlmostEqual(
            candidate_sequence[3], candidate_sequence[4], places=7
        )
        diagnostics = candidate.meta_info["exact_regret_diagnostics"]
        self.assertEqual(diagnostics["fallback_rows"], 1)
        self.assertEqual(
            diagnostics["incomplete_positive_process_rows"], 0
        )
        self.assertEqual(diagnostics["missing_nonzero_process_rows"], 0)


if __name__ == "__main__":
    unittest.main()
