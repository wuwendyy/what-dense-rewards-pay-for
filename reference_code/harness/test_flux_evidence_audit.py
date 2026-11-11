#!/usr/bin/env python3
"""End-to-end schema-v4 audit for unequal actor microbatch denominators."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest


HERE = os.path.dirname(os.path.abspath(__file__))


def fixture_rows(step, global_measure=False):
    specifications = [
        # trajectory, turn, regret, h_before, h_after, tokens, denominator,
        # multiplicity, action loss weight, reference, process, state pair
        (
            "f1",
            0,
            2.0,
            2.0,
            3.0,
            2.0,
            7.0,
            1.0,
            2.0 / 7.0,
            2.0 / 7.0,
            -1.0,
            ("s2", "s3"),
        ),
        (
            "f1",
            1,
            0.0,
            3.0,
            2.0,
            5.0,
            7.0,
            2.0,
            32.0 / 35.0,
            2.0 / 7.0,
            0.3125,
            ("s3", "s2"),
        ),
        # Exact copy of the preceding action, but in microbatch 1.
        (
            "f1",
            1,
            0.0,
            3.0,
            2.0,
            5.0,
            25.0,
            2.0,
            32.0 / 35.0,
            2.0 / 7.0,
            0.3125,
            ("s3", "s2"),
        ),
        (
            "z",
            0,
            1.0,
            1.0,
            1.0,
            20.0,
            25.0,
            1.0,
            0.8,
            0.8,
            0.0,
            ("z", "z"),
        ),
    ]
    rows = []
    for (
        trajectory,
        turn,
        regret,
        h_before,
        h_after,
        tokens,
        denominator,
        multiplicity,
        measure_weight,
        reference,
        process,
        state_pair,
    ) in specifications:
        if global_measure:
            denominator = 32.0
            if trajectory == "f1" and turn == 0:
                measure_weight = 2.0 / 32.0
                reference = 2.0 / 32.0
                process = -1.0
            elif trajectory == "f1":
                measure_weight = 10.0 / 32.0
                reference = 2.0 / 32.0
                process = 0.2
            else:
                measure_weight = 20.0 / 32.0
                reference = 20.0 / 32.0
                process = 0.0
        prompt = "cycle" if trajectory == "f1" else "filler"
        delta = h_before - h_after
        row = {
            "input": (
                f"{trajectory}:{turn}\n"
                "Your admissible actions of the current situation are: "
                "['look'].\n\nNow it's your turn"
            ),
            "output": "<think>inspect</think><action>look</action>",
            "score": 0.0,
            "step": step,
            "audit_schema_version": 4,
            "audit_split": "train",
            "audit_prompt_uid": prompt,
            "audit_trajectory_uid": trajectory,
            "audit_turn": turn,
            "audit_episode_reward": 0.0,
            "audit_episode_length": 2 if trajectory == "f1" else 1,
            "audit_action_valid": True,
            "audit_exact_regret": regret,
            "audit_exact_hstar_before": h_before,
            "audit_exact_hstar_after": h_after,
            "audit_state_hash_before": state_pair[0],
            "audit_state_hash_after": state_pair[1],
            "audit_core_state_hash_before": state_pair[0],
            "audit_core_state_hash_after": state_pair[1],
            "audit_outcome": 0.0,
            "audit_outcome_advantage": 0.0,
            "audit_raw_quality": 1.0 - regret / 2.0,
            "audit_estimator_quality": delta,
            "audit_process_advantage": process,
            "audit_sequence_advantage": 0.25 * process,
            "audit_peer_valid": False,
            "audit_process_eligible": True,
            "audit_response_tokens": tokens,
            "audit_variant": (
                "progress_flux_global_complete"
                if global_measure
                else "progress_flux_complete"
            ),
            "audit_beta": 0.25,
            "audit_cost_cap": 2.0,
            "audit_exact_planner_status_before": "exact",
            "audit_exact_planner_status_after": "exact",
            "audit_exact_planner_seconds": 0.1,
            "audit_exact_planner_cache_hit": False,
            "audit_exact_oracle_transition_valid": True,
            "audit_raw_potential_delta": delta,
            "audit_loss_copy_multiplicity": multiplicity,
            "audit_loss_microbatch_token_denominator": denominator,
            "audit_loss_measure_weight": measure_weight,
            "audit_potential_scale": 1.0,
            "audit_loss_measure_reference": reference,
            "audit_loss_layout_world_size": 1,
            "audit_loss_layout_ppo_mini_batch_size": 4,
            "audit_loss_layout_ppo_micro_batch_size_per_gpu": 2,
            "audit_loss_layout_use_dynamic_bsz": False,
            "audit_loss_layout_loss_agg_mode": "token-mean",
            "audit_loss_layout_multi_turn": False,
            "audit_loss_layout_policy_loss_mode": "vanilla",
            "audit_loss_layout_actor_rollout_n": 1,
        }
        rows.append(row)
    return rows


class FluxEvidenceAuditTest(unittest.TestCase):
    def _run_schema4_audit_and_smoke_gate(self, global_measure):
        with tempfile.TemporaryDirectory() as run_dir:
            rollout_dir = os.path.join(run_dir, "rollouts")
            os.makedirs(rollout_dir)
            for step in (1, 2):
                with open(
                    os.path.join(rollout_dir, f"{step}.jsonl"),
                    "w",
                    encoding="utf-8",
                ) as output:
                    for row in fixture_rows(
                        step,
                        global_measure=global_measure,
                    ):
                        output.write(json.dumps(row) + "\n")

            audit = subprocess.run(
                [
                    sys.executable,
                    os.path.join(HERE, "audit_exact_evidence.py"),
                    "--run-dir",
                    run_dir,
                    "--allow-no-validation",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)
            with open(
                os.path.join(run_dir, "evidence_audit.json"),
                encoding="utf-8",
            ) as source:
                summary = json.load(source)
            self.assertTrue(summary["passed"])
            self.assertEqual(
                summary["flux_microbatch_denominator_failures"],
                0,
            )
            self.assertEqual(
                summary["flux_loss_measure_weight_failures"],
                0,
            )
            self.assertEqual(
                summary["full_state_cycles"][
                    "nonzero_process_mass_cycles"
                ],
                0,
            )

            gate = subprocess.run(
                [
                    sys.executable,
                    os.path.join(HERE, "gate_bounded_smoke.py"),
                    "--run-dir",
                    run_dir,
                    "--planner-budget",
                    "5",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(gate.returncode, 0, gate.stdout + gate.stderr)

            if global_measure:
                reward_json = os.path.join(run_dir, "reward.json")
                reward_md = os.path.join(run_dir, "reward.md")
                reward_audit = subprocess.run(
                    [
                        sys.executable,
                        os.path.join(
                            HERE,
                            "audit_online_reward_channels.py",
                        ),
                        "--run",
                        f"real={run_dir}",
                        "--output-json",
                        reward_json,
                        "--output-md",
                        reward_md,
                    ],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(
                    reward_audit.returncode,
                    0,
                    reward_audit.stdout + reward_audit.stderr,
                )
                with open(reward_json, encoding="utf-8") as source:
                    reward_summary = json.load(source)["runs"][0]["overall"]
                self.assertAlmostEqual(
                    reward_summary[
                        "global_process_actor_measure_mass"
                    ],
                    0.0,
                )
                self.assertEqual(
                    reward_summary["full_state"][
                        "positive_effective_process_cycles"
                    ],
                    0,
                )
                self.assertEqual(
                    reward_summary["admissible_action_rate"],
                    1.0,
                )
                with open(reward_md, encoding="utf-8") as source:
                    self.assertIn("Audit status: **PASS**", source.read())

    def test_schema4_legacy_micro_audit_and_smoke_gate(self):
        self._run_schema4_audit_and_smoke_gate(False)

    def test_schema4_global_mini_audit_and_smoke_gate(self):
        self._run_schema4_audit_and_smoke_gate(True)

    def test_validation_auditor_pairs_arbitrary_labels(self):
        with tempfile.TemporaryDirectory() as root:
            run_dirs = {}
            outcomes = {
                "global_flux": [1.0, 0.0],
                "global_flux_shuffled": [0.0, 0.0],
            }
            for label, rewards in outcomes.items():
                run_dir = os.path.join(root, label)
                validation_dir = os.path.join(run_dir, "validation")
                os.makedirs(validation_dir)
                run_dirs[label] = run_dir
                with open(
                    os.path.join(validation_dir, "5_0000.jsonl"),
                    "w",
                    encoding="utf-8",
                ) as output:
                    for index, reward in enumerate(rewards):
                        output.write(
                            json.dumps(
                                {
                                    "input": (
                                        f"matched-task-{index}\n"
                                        "Your admissible actions of the "
                                        "current situation are: ['look'].\n\n"
                                        "Now it's your turn"
                                    ),
                                    "output": (
                                        "<think>inspect</think>"
                                        "<action>look</action>"
                                    ),
                                    "audit_trajectory_uid": (
                                        f"{label}-trajectory-{index}"
                                    ),
                                    "audit_turn": 0,
                                    "audit_episode_reward": reward,
                                    "audit_episode_length": 1.0,
                                    "audit_action_valid": True,
                                }
                            )
                            + "\n"
                        )
            output_json = os.path.join(root, "validation.json")
            output_md = os.path.join(root, "validation.md")
            audit = subprocess.run(
                [
                    sys.executable,
                    os.path.join(HERE, "audit_matched_validation.py"),
                    "--run",
                    f"global_flux={run_dirs['global_flux']}",
                    "--run",
                    (
                        "global_flux_shuffled="
                        f"{run_dirs['global_flux_shuffled']}"
                    ),
                    "--output-json",
                    output_json,
                    "--output-md",
                    output_md,
                    "--bootstrap-samples",
                    "100",
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(audit.returncode, 0, audit.stdout + audit.stderr)
            with open(output_json, encoding="utf-8") as source:
                result = json.load(source)
            comparison = result["steps"]["5"]["comparisons"][
                "global_flux - global_flux_shuffled"
            ]
            self.assertEqual(comparison["difference"], 0.5)
            self.assertEqual(comparison["unique_tasks"], 2)
            self.assertEqual(comparison["duplicate_positions"], 0)
            self.assertEqual(
                comparison["unique_task_equal_weight_difference"],
                0.5,
            )
            with open(output_md, encoding="utf-8") as source:
                markdown = source.read()
            self.assertIn(
                "## Protocol and environment-action validity",
                markdown,
            )
            self.assertIn("global_flux protocol valid", markdown)
            self.assertIn(
                "global_flux action in admissible set",
                markdown,
            )
            self.assertEqual(
                result["steps"]["5"]["arms"]["global_flux"][
                    "admissible_action_rate"
                ],
                1.0,
            )
            self.assertEqual(
                comparison["outcome_strata"]["left_only_success"]["n"],
                1,
            )
            self.assertEqual(
                comparison["outcome_strata"]["both_failure"]["n"],
                1,
            )


if __name__ == "__main__":
    unittest.main()
