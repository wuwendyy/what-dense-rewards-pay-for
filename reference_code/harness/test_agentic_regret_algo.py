#!/usr/bin/env python3
"""Deterministic unit checks for the exact-regret advantage overlay."""

from __future__ import annotations

import copy
import os
import sys
import unittest

import numpy as np
import torch


HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from agentic_regret_algo import (  # noqa: E402
    _global_optimizer_minibatch_token_mean_measure,
    _rotate_within_strata,
    compute_exact_regret_advantage,
)
import agentic_evidence  # noqa: E402


class FakeData:
    def __init__(self, rows):
        trajectory_lengths = {}
        for row in rows:
            trajectory_lengths[row["trajectory"]] = max(
                trajectory_lengths.get(row["trajectory"], 0),
                row["turn"] + 1,
            )
        width = max(row.get("tokens", 1) for row in rows)
        response_mask = torch.zeros((len(rows), width), dtype=torch.float32)
        for index, row in enumerate(rows):
            response_mask[index, : row.get("tokens", 1)] = 1
        self.batch = {
            "response_mask": response_mask,
            "token_level_rewards": torch.zeros_like(response_mask),
        }
        self.non_tensor_batch = {
            "uid": np.asarray([row["prompt"] for row in rows], dtype=object),
            "traj_uid": np.asarray(
                [row["trajectory"] for row in rows], dtype=object
            ),
            "turn_step": np.asarray(
                [row["turn"] for row in rows], dtype=np.int64
            ),
            "episode_rewards": np.asarray(
                [10.0 if row["outcome"] else 0.0 for row in rows],
                dtype=np.float32,
            ),
            "exact_regret": np.asarray(
                [row["regret"] for row in rows], dtype=np.float32
            ),
            "exact_hstar": np.asarray(
                [row["h_after"] for row in rows], dtype=np.float32
            ),
            "exact_planner_status_before": np.asarray(
                [
                    "exact" if np.isfinite(row["regret"]) else "timeout"
                    for row in rows
                ],
                dtype=object,
            ),
            "exact_planner_status_after": np.asarray(
                [
                    "exact" if np.isfinite(row["h_after"]) else "timeout"
                    for row in rows
                ],
                dtype=object,
            ),
            "exact_planner_seconds": np.asarray(
                [0.1 for _ in rows], dtype=np.float32
            ),
            "exact_planner_cache_hit": np.zeros(len(rows), dtype=bool),
            "exact_oracle_transition_valid": np.asarray(
                [np.isfinite(row["regret"]) for row in rows],
                dtype=bool,
            ),
            "episode_lengths": np.asarray(
                [
                    trajectory_lengths[row["trajectory"]]
                    for row in rows
                ],
                dtype=np.float32,
            ),
            "is_action_valid": np.ones(len(rows), dtype=bool),
            "state_hash_before": np.asarray(
                [
                    f"{row['trajectory']}:{row['turn']}"
                    for row in rows
                ],
                dtype=object,
            ),
            "state_hash_after": np.asarray(
                [
                    f"{row['trajectory']}:{row['turn'] + 1}"
                    for row in rows
                ],
                dtype=object,
            ),
            "core_state_hash_before": np.asarray(
                [
                    f"core:{row['trajectory']}:{row['turn']}"
                    for row in rows
                ],
                dtype=object,
            ),
            "core_state_hash_after": np.asarray(
                [
                    f"core:{row['trajectory']}:{row['turn'] + 1}"
                    for row in rows
                ],
                dtype=object,
            ),
        }
        self.meta_info = {}


def base_rows():
    # All h_before values are reconstructed as 1 + h_after - regret.
    return [
        dict(prompt="p", trajectory="s1", turn=0, outcome=1,
             regret=0, h_after=1, tokens=2),
        dict(prompt="p", trajectory="s1", turn=1, outcome=1,
             regret=0, h_after=0, tokens=1),
        dict(prompt="p", trajectory="s2", turn=0, outcome=1,
             regret=2, h_after=3, tokens=1),
        dict(prompt="p", trajectory="s2", turn=1, outcome=1,
             regret=0, h_after=2, tokens=2),
        dict(prompt="p", trajectory="s2", turn=2, outcome=1,
             regret=0, h_after=1, tokens=1),
        dict(prompt="p", trajectory="s2", turn=3, outcome=1,
             regret=0, h_after=0, tokens=1),
        dict(prompt="p", trajectory="f1", turn=0, outcome=0,
             regret=1, h_after=2, tokens=1),
        dict(prompt="p", trajectory="f1", turn=1, outcome=0,
             regret=1, h_after=2, tokens=2),
        dict(prompt="p", trajectory="f2", turn=0, outcome=0,
             regret=2, h_after=3, tokens=1),
        dict(prompt="p", trajectory="f2", turn=1, outcome=0,
             regret=1, h_after=3, tokens=1),
        # A homogeneous failed prompt must still receive process signal.
        dict(prompt="q", trajectory="q1", turn=0, outcome=0,
             regret=0, h_after=1, tokens=1),
        dict(prompt="q", trajectory="q2", turn=0, outcome=0,
             regret=1, h_after=2, tokens=1),
    ]


def run_variant(rows, variant, beta=0.25, loss_layout=None):
    data = FakeData(rows)
    if "progress_flux" in variant and loss_layout is None:
        # A single actor microbatch is the limiting case in which the
        # microbatch-aware measure reduces to the former global-token formula.
        loss_layout = {
            "world_size": 1,
            "ppo_mini_batch_size": len(rows),
            "ppo_micro_batch_size_per_gpu": len(rows),
            "use_dynamic_bsz": False,
            "loss_agg_mode": "token-mean",
            "multi_turn": False,
            "policy_loss_mode": "vanilla",
        }
    compute_exact_regret_advantage(
        data,
        beta=beta,
        cost_cap=2.0,
        variant=variant,
        loss_layout=loss_layout,
    )
    mask = data.batch["response_mask"].bool()
    sequence_advantage = []
    for index in range(len(rows)):
        sequence_advantage.append(
            float(data.batch["advantages"][index][mask[index]][0])
        )
    return np.asarray(sequence_advantage), data.meta_info[
        "exact_regret_diagnostics"
    ]


class ExactRegretAdvantageTest(unittest.TestCase):
    def test_global_optimizer_minibatch_measure_matches_synced_ranks(self):
        tokens = np.asarray(
            [1, 3, 2, 2, 4, 1, 5, 1],
            dtype=np.float64,
        )
        layout = {
            "world_size": 2,
            "ppo_mini_batch_size": 4,
            "ppo_micro_batch_size_per_gpu": 1,
            "use_dynamic_bsz": False,
            "loss_agg_mode": "token-mean",
            "multi_turn": False,
            "policy_loss_mode": "vanilla",
            "actor_rollout_n": 1,
        }
        denominator, measure, mini_ids, normalized = (
            _global_optimizer_minibatch_token_mean_measure(
                tokens,
                layout,
            )
        )
        np.testing.assert_allclose(
            denominator,
            [9, 9, 10, 10, 9, 9, 10, 10],
        )
        np.testing.assert_allclose(measure, tokens / denominator)
        np.testing.assert_array_equal(
            mini_ids,
            [0, 0, 1, 1, 0, 0, 1, 1],
        )
        self.assertEqual(
            normalized["runtime_local_ppo_mini_batch_size"],
            2,
        )
        self.assertEqual(
            normalized["global_optimizer_mini_batch_size"],
            4,
        )

        # The corrected objective is independent of local microbatch cuts.
        layout["ppo_micro_batch_size_per_gpu"] = 2
        second = _global_optimizer_minibatch_token_mean_measure(
            tokens,
            layout,
        )
        np.testing.assert_allclose(second[0], denominator)
        np.testing.assert_allclose(second[1], measure)
        np.testing.assert_array_equal(second[2], mini_ids)

    def test_gmloo_is_centered_under_global_optimizer_measure(self):
        rows = base_rows()
        layout = {
            "world_size": 1,
            "ppo_mini_batch_size": 4,
            "ppo_micro_batch_size_per_gpu": 1,
            "use_dynamic_bsz": False,
            "loss_agg_mode": "token-mean",
            "multi_turn": False,
            "policy_loss_mode": "vanilla",
            "actor_rollout_n": 1,
        }
        advantages, diagnostics = run_variant(
            rows,
            "progress_gmloo_complete",
            loss_layout=layout,
        )
        self.assertTrue(np.all(np.isfinite(advantages)))
        self.assertLessEqual(
            abs(
                diagnostics[
                    "global_optimizer_minibatch_loss_measure_process_sum"
                ]
            ),
            1e-12,
        )
        self.assertEqual(
            diagnostics["peer_coordinate"],
            "global_optimizer_minibatch_hstar_loo",
        )
        self.assertGreater(
            diagnostics["process_nonzero_rate"],
            0.0,
        )

    def test_placebo_rotation_maximizes_cross_trajectory_donors(self):
        values = np.asarray([0.0, 0.5, 1.0, 0.25])
        trajectories = np.asarray(["a", "a", "b", "b"], dtype=object)
        shuffled, diagnostics = _rotate_within_strata(
            values,
            {"g": [0, 1, 2, 3]},
            trajectories,
        )
        np.testing.assert_array_equal(
            np.sort(shuffled),
            np.sort(values),
        )
        self.assertEqual(
            diagnostics["placebo_cross_trajectory_donor_rate"],
            1.0,
        )
        self.assertEqual(
            diagnostics[
                "placebo_peer_capable_cross_trajectory_donor_rate"
            ],
            1.0,
        )

    def test_progress_loo_is_bounded_safe_and_conservative(self):
        rows = base_rows()
        advantage, diagnostics = run_variant(rows, "progress_loo")
        outcomes = np.asarray([row["outcome"] for row in rows])
        prompt_p = np.asarray([row["prompt"] == "p" for row in rows])
        self.assertGreater(
            float(np.min(advantage[prompt_p & (outcomes == 1)])),
            float(np.max(advantage[prompt_p & (outcomes == 0)])),
        )
        self.assertGreaterEqual(
            diagnostics["minimum_success_failure_margin"], 0.5 - 1e-7
        )
        self.assertLessEqual(diagnostics["process_abs_max"], 1.0 + 1e-7)
        self.assertLess(
            diagnostics["equal_trajectory_stratum_residual_max"], 1e-7
        )
        self.assertGreater(diagnostics["process_nonzero_rate"], 0)
        self.assertEqual(diagnostics["peer_coordinate"], "hstar_before")

    def test_focal_trajectory_cannot_lower_its_own_baseline(self):
        rows = base_rows()
        original, _ = run_variant(rows, "progress_loo")
        augmented_rows = copy.deepcopy(rows)
        augmented_rows.append(
            dict(
                prompt="p",
                trajectory="s2",
                turn=4,
                outcome=1,
                regret=2,
                h_after=3,
                tokens=3,
            )
        )
        augmented, _ = run_variant(augmented_rows, "progress_loo")
        # The appended row revisits s2's h_before=2 stratum.  Its own peer
        # baseline contains only other trajectories, so existing s2 credit is
        # exactly unchanged even though s1's baseline may change.
        s2_indices = [
            index
            for index, row in enumerate(rows)
            if row["trajectory"] == "s2"
        ]
        np.testing.assert_allclose(
            original[s2_indices], augmented[s2_indices], atol=1e-7
        )

    def test_progress_placebo_preserves_safety_not_labels(self):
        rows = base_rows()
        real, _ = run_variant(rows, "progress_loo")
        shuffled, diagnostics = run_variant(
            rows, "progress_loo_shuffled"
        )
        self.assertFalse(np.allclose(real, shuffled))
        self.assertLessEqual(diagnostics["process_abs_max"], 1.0 + 1e-7)
        self.assertGreaterEqual(
            diagnostics["minimum_success_failure_margin"], 0.5 - 1e-7
        )

    def test_mass_balanced_loo_conserves_actual_token_weight(self):
        rows = base_rows()
        real, diagnostics = run_variant(rows, "progress_mass_loo")
        self.assertLess(
            abs(diagnostics["global_token_weighted_process_sum"]), 1e-7
        )
        self.assertLessEqual(diagnostics["process_abs_max"], 1.0 + 1e-7)
        self.assertGreaterEqual(
            diagnostics["minimum_success_failure_margin"], 0.5 - 1e-7
        )

        augmented_rows = copy.deepcopy(rows)
        augmented_rows.append(
            dict(
                prompt="p",
                trajectory="s2",
                turn=4,
                outcome=1,
                regret=2,
                h_after=3,
                tokens=3,
            )
        )
        augmented, augmented_diagnostics = run_variant(
            augmented_rows, "progress_mass_loo"
        )
        self.assertLess(
            abs(
                augmented_diagnostics[
                    "global_token_weighted_process_sum"
                ]
            ),
            1e-7,
        )
        self.assertFalse(np.allclose(real, augmented[: len(real)]))

    def test_mass_balanced_placebo_is_also_conservative(self):
        rows = base_rows()
        real, _ = run_variant(rows, "progress_mass_loo")
        shuffled, diagnostics = run_variant(
            rows, "progress_mass_loo_shuffled"
        )
        self.assertFalse(np.allclose(real, shuffled))
        self.assertLess(
            abs(diagnostics["global_token_weighted_process_sum"]), 1e-7
        )
        self.assertGreaterEqual(
            diagnostics["minimum_success_failure_margin"], 0.5 - 1e-7
        )

    def test_mass_balanced_placebo_is_exact_copy_invariant(self):
        rows = base_rows()
        rows.append(copy.deepcopy(rows[1]))
        shuffled, diagnostics = run_variant(
            rows,
            "progress_mass_loo_shuffled",
        )
        self.assertAlmostEqual(shuffled[1], shuffled[-1], places=7)
        self.assertEqual(diagnostics["placebo_exact_copy_rows"], 1)
        self.assertAlmostEqual(
            diagnostics["placebo_exact_copy_rate"],
            1 / len(rows),
            places=7,
        )
        self.assertLess(
            abs(diagnostics["global_token_weighted_process_sum"]),
            1e-7,
        )

    def test_invalid_reconstructed_hstar_is_rejected(self):
        rows = base_rows()
        rows[0]["h_after"] = 1.25
        with self.assertRaises(AssertionError):
            run_variant(rows, "progress_loo")

    def test_missing_oracle_label_is_explicit_outcome_only_fallback(self):
        rows = base_rows()
        rows[0]["regret"] = np.nan
        rows[0]["h_after"] = np.nan
        advantage, diagnostics = run_variant(
            rows, "progress_mass_loo"
        )
        # Prompt p has two successful and two failed trajectories, so this
        # successful row's outcome-GRPO component is exactly +0.5.
        self.assertAlmostEqual(advantage[0], 0.5, places=7)
        self.assertAlmostEqual(
            diagnostics["oracle_coverage"],
            (len(rows) - 1) / len(rows),
            places=7,
        )
        self.assertEqual(
            diagnostics["planner_status_after_counts"]["timeout"],
            1,
        )

    def test_complete_trajectory_variant_masks_entire_incomplete_path(self):
        rows = base_rows()
        rows[0]["regret"] = np.nan
        rows[0]["h_after"] = np.nan
        advantage, diagnostics = run_variant(
            rows,
            "progress_mass_loo_complete",
        )
        # Both rows of s1 fall back to its +0.5 outcome advantage, including
        # the otherwise exact second transition, because one transition in
        # the trajectory lacks an exact oracle label.
        self.assertAlmostEqual(advantage[0], 0.5, places=7)
        self.assertAlmostEqual(advantage[1], 0.5, places=7)
        self.assertAlmostEqual(
            diagnostics["oracle_coverage"],
            (len(rows) - 1) / len(rows),
            places=7,
        )
        self.assertAlmostEqual(
            diagnostics["process_eligible_coverage"],
            (len(rows) - 2) / len(rows),
            places=7,
        )
        self.assertAlmostEqual(
            diagnostics["complete_success_trajectory_rate"],
            0.5,
            places=7,
        )
        self.assertAlmostEqual(
            diagnostics["complete_failure_trajectory_rate"],
            1.0,
            places=7,
        )
        self.assertLess(
            abs(diagnostics["global_token_weighted_process_sum"]),
            1e-7,
        )

    def test_loss_conservative_flux_cancels_token_and_copy_weighted_cycle(self):
        rows = [
            dict(
                prompt="cycle",
                trajectory="f1",
                turn=0,
                outcome=0,
                regret=2,
                h_after=3,
                tokens=2,
            ),
            dict(
                prompt="cycle",
                trajectory="f1",
                turn=1,
                outcome=0,
                regret=0,
                h_after=2,
                tokens=5,
            ),
            # Exact loss-row copy of the second action, as introduced by
            # distributed batch padding.
            dict(
                prompt="cycle",
                trajectory="f1",
                turn=1,
                outcome=0,
                regret=0,
                h_after=2,
                tokens=5,
            ),
        ]
        advantage, diagnostics = run_variant(
            rows,
            "progress_flux_complete",
        )
        process = advantage / 0.25
        np.testing.assert_allclose(
            process,
            np.asarray([-1.0, 0.2, 0.2]),
            atol=1e-7,
        )
        token_mass = sum(
            row["tokens"] * process[index]
            for index, row in enumerate(rows)
        )
        self.assertAlmostEqual(token_mass, 0.0, places=7)
        self.assertEqual(diagnostics["loss_exact_copy_rows"], 1)
        self.assertAlmostEqual(
            diagnostics["loss_exact_copy_rate"],
            1 / 3,
            places=7,
        )
        self.assertLess(
            diagnostics["endpoint_identity_residual_max"],
            1e-7,
        )
        self.assertEqual(
            diagnostics["peer_coordinate"],
            "microbatch_token_mean_hstar_flux",
        )

    def test_flux_uses_actual_unequal_microbatch_denominators(self):
        rows = [
            # Cycle edge with Delta h=-1 in microbatch 0.
            dict(
                prompt="cycle",
                trajectory="f1",
                turn=0,
                outcome=0,
                regret=2,
                h_after=3,
                tokens=2,
            ),
            # The +1 edge has one copy in each microbatch.
            dict(
                prompt="cycle",
                trajectory="f1",
                turn=1,
                outcome=0,
                regret=0,
                h_after=2,
                tokens=5,
            ),
            dict(
                prompt="cycle",
                trajectory="f1",
                turn=1,
                outcome=0,
                regret=0,
                h_after=2,
                tokens=5,
            ),
            # This unrelated row changes only microbatch 1's denominator.
            dict(
                prompt="filler",
                trajectory="z",
                turn=0,
                outcome=0,
                regret=1,
                h_after=1,
                tokens=20,
            ),
        ]
        layout = {
            "world_size": 1,
            "ppo_mini_batch_size": 4,
            "ppo_micro_batch_size_per_gpu": 2,
            "use_dynamic_bsz": False,
            "loss_agg_mode": "token-mean",
            "multi_turn": False,
            "policy_loss_mode": "vanilla",
        }
        advantage, diagnostics = run_variant(
            rows,
            "progress_flux_complete",
            loss_layout=layout,
        )
        process = advantage / 0.25
        np.testing.assert_allclose(
            process[:3],
            np.asarray([-1.0, 0.3125, 0.3125]),
            atol=1e-7,
        )
        denominators = np.asarray([7.0, 7.0, 25.0, 25.0])
        actual_cycle_mass = sum(
            process[row] * rows[row]["tokens"] / denominators[row]
            for row in range(3)
        )
        global_token_mass = sum(
            process[row] * rows[row]["tokens"]
            for row in range(3)
        )
        self.assertAlmostEqual(actual_cycle_mass, 0.0, places=7)
        self.assertGreater(abs(global_token_mass), 1e-3)
        self.assertAlmostEqual(process[1], process[2], places=7)
        self.assertEqual(
            diagnostics["loss_microbatch_token_denominator_min"],
            7.0,
        )
        self.assertEqual(
            diagnostics["loss_microbatch_token_denominator_max"],
            25.0,
        )

    def test_global_flux_is_invariant_to_microbatch_partition(self):
        rows = [
            dict(
                prompt="cycle",
                trajectory="f1",
                turn=0,
                outcome=0,
                regret=2,
                h_after=3,
                tokens=2,
            ),
            dict(
                prompt="cycle",
                trajectory="f1",
                turn=1,
                outcome=0,
                regret=0,
                h_after=2,
                tokens=5,
            ),
            dict(
                prompt="cycle",
                trajectory="f1",
                turn=1,
                outcome=0,
                regret=0,
                h_after=2,
                tokens=5,
            ),
            dict(
                prompt="filler",
                trajectory="z",
                turn=0,
                outcome=0,
                regret=1,
                h_after=1,
                tokens=20,
            ),
        ]
        common = {
            "world_size": 1,
            "ppo_mini_batch_size": 4,
            "use_dynamic_bsz": False,
            "loss_agg_mode": "token-mean",
            "multi_turn": False,
            "policy_loss_mode": "vanilla",
        }
        observed = []
        for micro in (1, 2, 4):
            layout = {
                **common,
                "ppo_micro_batch_size_per_gpu": micro,
            }
            advantage, diagnostics = run_variant(
                rows,
                "progress_flux_global_complete",
                loss_layout=layout,
            )
            observed.append(advantage)
            self.assertEqual(
                diagnostics["actor_loss_measure"],
                "corrected-global-mini",
            )
            self.assertEqual(
                diagnostics["peer_coordinate"],
                "global_optimizer_minibatch_hstar_flux",
            )
            self.assertLess(
                diagnostics["endpoint_identity_residual_max"],
                1e-12,
            )
        for advantage in observed[1:]:
            np.testing.assert_allclose(
                advantage,
                observed[0],
                atol=1e-12,
                rtol=0,
            )

        process = observed[0] / 0.25
        denominator = sum(row["tokens"] for row in rows)
        cycle_mass = sum(
            process[index] * rows[index]["tokens"] / denominator
            for index in range(3)
        )
        self.assertLess(abs(cycle_mass), 1e-8)

    def test_loss_conservative_flux_masks_incomplete_path_and_is_safe(self):
        rows = base_rows()
        rows[0]["regret"] = np.nan
        rows[0]["h_after"] = np.nan
        advantage, diagnostics = run_variant(
            rows,
            "progress_flux_complete",
        )
        self.assertAlmostEqual(advantage[0], 0.5, places=7)
        self.assertAlmostEqual(advantage[1], 0.5, places=7)
        self.assertLessEqual(diagnostics["process_abs_max"], 1.0 + 1e-7)
        self.assertGreaterEqual(
            diagnostics["minimum_success_failure_margin"],
            0.5 - 1e-7,
        )
        self.assertAlmostEqual(
            diagnostics["process_eligible_coverage"],
            (len(rows) - 2) / len(rows),
            places=7,
        )

    def test_loss_conservative_flux_placebo_breaks_alignment_not_bounds(self):
        rows = base_rows()
        real, real_diagnostics = run_variant(
            rows,
            "progress_flux_complete",
        )
        shuffled, shuffled_diagnostics = run_variant(
            rows,
            "progress_flux_complete_shuffled",
        )
        self.assertFalse(np.allclose(real, shuffled))
        for diagnostics in (real_diagnostics, shuffled_diagnostics):
            self.assertLessEqual(
                diagnostics["process_abs_max"],
                1.0 + 1e-7,
            )
            self.assertGreaterEqual(
                diagnostics["minimum_success_failure_margin"],
                0.5 - 1e-7,
            )

    def test_loss_conservative_flux_placebo_is_exact_copy_invariant(self):
        rows = base_rows()
        rows.append(copy.deepcopy(rows[1]))
        shuffled, diagnostics = run_variant(
            rows,
            "progress_flux_complete_shuffled",
        )
        self.assertAlmostEqual(shuffled[1], shuffled[-1], places=7)
        self.assertEqual(diagnostics["loss_exact_copy_rows"], 1)
        self.assertAlmostEqual(
            diagnostics["loss_exact_copy_rate"],
            1 / len(rows),
            places=7,
        )

    def test_evidence_payload_captures_raw_and_estimator_values(self):
        previous = os.environ.get("REGRET_EVIDENCE_ENABLED")
        os.environ["REGRET_EVIDENCE_ENABLED"] = "1"
        agentic_evidence._PENDING_TRAINING = None
        try:
            data = FakeData(base_rows())
            compute_exact_regret_advantage(
                data,
                beta=0.25,
                cost_cap=2.0,
                variant="progress_mass_loo_shuffled",
            )
            payload = agentic_evidence.pop_training_evidence(
                len(base_rows())
            )
        finally:
            if previous is None:
                os.environ.pop("REGRET_EVIDENCE_ENABLED", None)
            else:
                os.environ["REGRET_EVIDENCE_ENABLED"] = previous
            agentic_evidence._PENDING_TRAINING = None

        required = {
            "audit_prompt_uid",
            "audit_trajectory_uid",
            "audit_turn",
            "audit_exact_regret",
            "audit_exact_hstar_before",
            "audit_exact_hstar_after",
            "audit_state_hash_before",
            "audit_state_hash_after",
            "audit_core_state_hash_before",
            "audit_core_state_hash_after",
            "audit_raw_quality",
            "audit_estimator_quality",
            "audit_process_advantage",
            "audit_sequence_advantage",
            "audit_response_tokens",
            "audit_exact_planner_status_before",
            "audit_exact_planner_status_after",
            "audit_exact_planner_seconds",
            "audit_exact_planner_cache_hit",
            "audit_exact_oracle_transition_valid",
            "audit_process_eligible",
        }
        self.assertFalse(required.difference(payload))
        self.assertNotEqual(
            payload["audit_raw_quality"],
            payload["audit_estimator_quality"],
        )

    def test_flux_evidence_captures_loss_measure_factors(self):
        previous = os.environ.get("REGRET_EVIDENCE_ENABLED")
        os.environ["REGRET_EVIDENCE_ENABLED"] = "1"
        agentic_evidence._PENDING_TRAINING = None
        try:
            data = FakeData(base_rows())
            compute_exact_regret_advantage(
                data,
                beta=0.25,
                cost_cap=2.0,
                variant="progress_flux_complete",
                loss_layout={
                    "world_size": 1,
                    "ppo_mini_batch_size": len(base_rows()),
                    "ppo_micro_batch_size_per_gpu": len(base_rows()),
                    "use_dynamic_bsz": False,
                    "loss_agg_mode": "token-mean",
                    "multi_turn": False,
                    "policy_loss_mode": "vanilla",
                },
            )
            payload = agentic_evidence.pop_training_evidence(
                len(base_rows())
            )
        finally:
            if previous is None:
                os.environ.pop("REGRET_EVIDENCE_ENABLED", None)
            else:
                os.environ["REGRET_EVIDENCE_ENABLED"] = previous
            agentic_evidence._PENDING_TRAINING = None

        required = {
            "audit_raw_potential_delta",
            "audit_loss_copy_multiplicity",
            "audit_loss_microbatch_token_denominator",
            "audit_loss_measure_weight",
            "audit_potential_scale",
            "audit_loss_measure_reference",
            "audit_loss_layout_world_size",
            "audit_loss_layout_ppo_mini_batch_size",
            "audit_loss_layout_ppo_micro_batch_size_per_gpu",
            "audit_loss_layout_use_dynamic_bsz",
            "audit_loss_layout_loss_agg_mode",
            "audit_loss_layout_multi_turn",
            "audit_loss_layout_policy_loss_mode",
            "audit_process_eligible",
        }
        self.assertFalse(required.difference(payload))
        self.assertTrue(
            all(
                value >= 1.0
                for value in payload["audit_loss_copy_multiplicity"]
            )
        )


if __name__ == "__main__":
    unittest.main()
