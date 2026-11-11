#!/usr/bin/env python3
"""Certificate arm: ProGPO with the SUBGOAL CERTIFICATE as its progress detector.

Why this module exists
----------------------
`reports/PROGRESS_DETECTOR_AUDIT_2026-08-08.md` measured four progress
detectors against an exact unit-cost planner on 4,032,989 real ALFWorld steps:

    our subgoal certificate      precision 0.984   firing rate 0.043
    BEACON as shipped (0.95)     precision 0.911   firing rate 0.064
    BEACON as described (S3.1)   precision 0.570   firing rate 0.156
    ProGPO first-visit novelty   precision 0.307   firing rate 0.417

Nobody has ever run matched online arms that vary ONLY the detector, so
"detector precision causes task success" is an assumption, not a result -- and
the local evidence (Gate-B2's null; BEACON's own Fig. 6(a) inversion) cuts
against it.  This module is the high-precision end of the maximum-contrast
pair.  Its control is the Gate-B2 `parent` arm, which is the SAME code with
ProGPO first-visit novelty.

What changes, exactly
---------------------
ONE expression.  Reading
`agentic_bg_progpo_train_algo.compute_progpo_advantage`, the whole variant
choice is

    selected_scores = records["parent_scores"] if variant == "parent" \
                      else records["bg_scores"]

so this module computes a certificate score per trajectory, substitutes it for
`records["bg_scores"]`, and lets the frozen function run unchanged.  The frozen
file is NEVER edited -- it is imported and its `_trajectory_records` is wrapped
for the duration of one call.  Group construction, duplicate-row collapsing,
`lambda_eff = lambda_aux * q_fail`, the trajectory-mean `objective_scale`, the
non-all-fail branch, the std normalisation and the evidence schema are
therefore literally the same code as `parent`, not a re-derivation of it.

`harness/agentic_bg_progpo_train_algo.py` is pinned in the Gate-B2 sealed
manifest (`reports/BG_PROGPO_GATEB2_EVAL_FROZEN_2026-08-02.json`).  Importing
it rather than editing it is what keeps that seal intact.

The detector is not reimplemented
---------------------------------
`certificate_mask` composes `parse_goal` / `observation_facts` /
`satisfied_prefix` imported from `harness/agentic_sg_progpo_algo.py` -- the
authoritative module -- in exactly the loop that
`harness/audit_progress_detectors.py::detect_subgoal_certificate` used to
measure 0.984.  `harness/test_certificate_arm.py` proves the equality by
running the audit's own function on the same inputs and comparing masks.

This is the RAW certificate (prefix strictly increases), i.e. the audit row
`subgoal_certificate` (precision 0.9836, firing 0.04307).  It is NOT the older
deployed SG-ProGPO score in `agentic_sg_progpo_train_algo.py`, which is
`certificate AND novelty AND action-safety` (audit row
`sg_progpo_deployed_score`: precision 0.9836, firing 0.04043).  The raw
certificate is used because this experiment SUBSTITUTES one detector for
another; ANDing with novelty would keep ProGPO's detector inside the treatment
arm and turn a substitution into a restriction, confounding the contrast with
the novelty gate and the action-safety gate.

Consequence worth stating: the raw certificate is NOT a subset of ProGPO
novelty (the environment can print the same confirmation string twice and still
advance the prefix), so the `sg_score <= parent_score` invariant asserted by
`compute_sg_trajectory` does not hold here and is deliberately not asserted.

Fail-loud, not fail-quiet
-------------------------
The certificate needs the task statement, which is only available by decoding
`batch["prompts"]`.  If that decode is unavailable, every trajectory would
score 0.0, every all-fail group would go degenerate, and the treatment arm
would silently become the vanilla arm -- a null that looks like a result.  This
module raises instead.  Per-trajectory unparsed goals still fail closed to 0.0
(the documented certificate semantics, and what the audit measured); only a
100%-unparsed batch raises, which on this environment can only mean the decode
broke (the audit recorded 0 goal-template parse failures over 4.0M steps).

Protocol: `reports/CERTIFICATE_ARM_2026-08-08.md`.
"""

from __future__ import annotations

import json
import os
import threading
from typing import Any

import numpy as np

import agentic_bg_progpo_train_algo as bg_train
from agentic_sg_progpo_algo import (
    observation_facts,
    parse_goal,
    satisfied_prefix,
)
# Reused, not re-implemented: one prompt-decoding implementation in this
# workspace, the one the SG arm already runs.
from agentic_sg_progpo_train_algo import _prompt_texts

VARIANT_NAME = "cert"
DETECTOR_NAME = "subgoal-certificate-raw"
AUDIT_DETECTOR_KEY = "subgoal_certificate"
AUDIT_PRECISION = 0.9836264366442857
AUDIT_FIRING_RATE = 0.0430695446974936

_LOCK = threading.Lock()


def certificate_mask(goal_text, observations) -> list[bool]:
    """Raw subgoal certificate: fires where the satisfied prefix increases.

    ``observations`` is the initial observation followed by one post-action
    observation per action (length ``T + 1``), the convention of
    ``compute_bg_trajectory`` and ``compute_sg_trajectory``.

    The body below is the body of
    ``audit_progress_detectors.detect_subgoal_certificate``: parse the task's
    own goal line into an ORDERED subgoal list, accumulate the environment's
    own templated confirmation sentences, and fire when the length of the
    satisfied PREFIX strictly increases.  ``parse_goal``,
    ``observation_facts`` and ``satisfied_prefix`` are imported from
    ``agentic_sg_progpo_algo``; nothing about the detector is defined here.

    An unparsed goal fails closed -- the trajectory certifies nothing, exactly
    as a missing planner label does in BG-ProGPO.
    """
    length = len(observations) - 1
    if length <= 0:
        raise ValueError("observations must contain at least T + 1 = 2 entries")
    _kind, subgoals = parse_goal(goal_text)
    if not subgoals:
        return [False] * length
    flags = [False] * length
    facts: list = []
    prefix = satisfied_prefix(subgoals, facts)
    for position in range(length):
        facts.extend(observation_facts(observations[position + 1]))
        current = satisfied_prefix(subgoals, facts)
        flags[position] = current > prefix
        prefix = current
    return flags


def _certificate_scores(data, records, rows):
    """Certificate score per trajectory, reusing the frozen grouping verbatim.

    Rows are ordered by ``turn_step`` before the observation chain is built --
    the same sort ``agentic_bg_progpo_train_algo._trajectory_records`` applies
    before computing the parent score.  Relying on batch row order instead
    would silently score a shuffled trajectory.
    """
    fields = records["fields"]
    texts = _prompt_texts(data, rows)
    if texts is None:
        raise RuntimeError(
            "the certificate arm requires decodable batch['prompts']; without "
            "the task statement every trajectory would score 0.0 and the "
            "treatment arm would silently degrade into the vanilla arm"
        )

    scores: dict[Any, float] = {}
    certified_steps = 0
    unparsed_trajectories = 0
    goal_cache: dict[Any, bool] = {}

    for trajectory, trajectory_rows in records["by_trajectory"].items():
        ordered = sorted(
            trajectory_rows,
            key=lambda row: int(round(float(fields["turn_step"][row]))),
        )
        if not ordered:
            continue
        first = ordered[0]
        goal_text = texts[first]
        parsed = goal_cache.get(goal_text)
        if parsed is None:
            parsed = bool(parse_goal(goal_text)[1])
            goal_cache[goal_text] = parsed
        if not parsed:
            scores[trajectory] = 0.0
            unparsed_trajectories += 1
            continue

        observations = [fields["bg_observation_before_raw"][first]]
        observations.extend(
            fields["bg_observation_after_raw"][row] for row in ordered
        )
        mask = certificate_mask(goal_text, observations)
        fired = sum(1 for flag in mask if flag)
        scores[trajectory] = fired / len(ordered)
        certified_steps += fired

    if scores and unparsed_trajectories == len(scores):
        raise RuntimeError(
            "no goal statement in this batch parsed; the certificate would "
            "pay nothing and the arm would be indistinguishable from vanilla. "
            "The audit recorded 0 goal-template parse failures over 4.0M "
            "ALFWorld steps, so this means the prompt decode is broken."
        )
    return scores, certified_steps, unparsed_trajectories


def _cert_evidence_fields(fields, *, rows):
    """Relabel the inherited evidence payload's variant marker.

    The key set, key ORDER and dtypes are untouched, so the dump schema is
    identical to the parent arm's -- only the value of the marker column that
    already varies per arm ("parent" / "bg") is corrected to "cert".  Leaving
    the inherited "bg" there would let a reader mistake this arm for the
    planner-gated BG arm months later.
    """
    if "variant" not in fields:
        raise KeyError(
            "certificate evidence requires the inherited variant marker"
        )
    relabeled = dict(fields)
    relabeled["variant"] = np.asarray([VARIANT_NAME] * rows, dtype=object)
    return relabeled


def _publish_diagnostics(data, stats):
    """ADD a truthful certificate record; never mutate the inherited one.

    ``meta_info['bg_progpo_diagnostics']`` is left exactly as the frozen
    function produced it, so "everything except the injected score is
    bit-identical to parent" stays a checkable claim.  The certificate's own
    numbers -- above all its FIRING RATE, which is the covariate this
    experiment must report -- go in a separate, separately named record.
    """
    meta = getattr(data, "meta_info", None)
    if not isinstance(meta, dict):
        return
    inherited = meta.get("bg_progpo_diagnostics")
    if not isinstance(inherited, dict):
        return
    actions = int(inherited.get("unique_actions") or 0)
    certified = int(stats.get("certified_steps", 0))
    diagnostics = {
        "variant": VARIANT_NAME,
        "detector": DETECTOR_NAME,
        "detector_source": "agentic_sg_progpo_algo.satisfied_prefix",
        "audit_detector_key": AUDIT_DETECTOR_KEY,
        "audit_precision": AUDIT_PRECISION,
        "audit_firing_rate": AUDIT_FIRING_RATE,
        "planner_for_certificate": False,
        "inherited_variant_marker": inherited.get("variant"),
        "cert_certified_actions": certified,
        "cert_firing_rate": (certified / actions if actions else 0.0),
        "cert_unparsed_trajectories": int(
            stats.get("unparsed_trajectories", 0)
        ),
        "cert_trajectories": int(stats.get("trajectories", 0)),
        "cert_score_min": stats.get("score_min"),
        "cert_score_max": stats.get("score_max"),
        "lambda_eff": inherited.get("lambda_eff"),
        "q_fail": inherited.get("q_fail"),
        "trigger_groups": inherited.get("trigger_groups"),
        "all_fail_groups": inherited.get("all_fail_groups"),
        "parent_novel_action_rate": inherited.get(
            "parent_novel_action_rate"
        ),
    }
    meta["cert_progpo_diagnostics"] = diagnostics
    print(
        "[cert_progpo_advantage] " + json.dumps(diagnostics, sort_keys=True),
        flush=True,
    )


def compute_certificate_advantage(data, **kwargs):
    """Run the frozen ProGPO advantage with the certificate score substituted.

    ``variant="bg"`` is passed on purpose: it selects ``records["bg_scores"]``,
    which the wrapper below has already replaced with the certificate scores.
    No other behaviour of the frozen function is altered.
    """
    stats: dict[str, Any] = {}
    original_records = bg_train._trajectory_records
    evidence_module = None
    original_capture = None

    def wrapped(inner_data, *, rows):
        records = original_records(inner_data, rows=rows)
        cert, certified, unparsed = _certificate_scores(
            inner_data, records, rows
        )
        # No subset assertion here, on purpose: the raw certificate is not
        # nested inside ProGPO novelty (see the module docstring).  The frozen
        # BG step count is deliberately NOT overwritten, so the inherited
        # bg_strict_action_rate stays exactly what the parent arm reports.
        records["bg_scores"] = cert
        stats["certified_steps"] = certified
        stats["unparsed_trajectories"] = unparsed
        stats["trajectories"] = len(cert)
        stats["score_min"] = min(cert.values()) if cert else None
        stats["score_max"] = max(cert.values()) if cert else None
        return records

    if os.environ.get("REGRET_EVIDENCE_ENABLED", "0") == "1":
        import agentic_evidence as evidence_module

        original_capture = evidence_module.capture_training_evidence

        def capture_cert_evidence(fields, *, rows):
            return original_capture(
                _cert_evidence_fields(fields, rows=rows),
                rows=rows,
            )

    with _LOCK:
        bg_train._trajectory_records = wrapped
        if evidence_module is not None:
            evidence_module.capture_training_evidence = capture_cert_evidence
        try:
            out = bg_train.compute_progpo_advantage(
                data, variant="bg", **kwargs
            )
        finally:
            bg_train._trajectory_records = original_records
            if evidence_module is not None:
                evidence_module.capture_training_evidence = original_capture

    _publish_diagnostics(data, stats)
    return out


def install(config=None) -> None:
    """Install the certificate advantage hook inside the Ray TaskRunner."""
    from agent_system.environments import env_manager
    from agent_system.multi_turn_rollout import rollout_loop
    from verl.trainer.ppo import ray_trainer

    if getattr(
        ray_trainer.compute_advantage,
        "_cert_progpo_advantage_patched",
        False,
    ):
        return
    for attribute, other in (
        ("_bg_progpo_advantage_patched", "BG-ProGPO"),
        ("_sg_progpo_advantage_patched", "SG-ProGPO"),
    ):
        if getattr(ray_trainer.compute_advantage, attribute, False):
            raise RuntimeError(
                f"the {other} advantage hook is already installed; an arm "
                "must be exactly one of parent / bg / sg / cert"
            )

    declared = os.environ.get("BG_PROGPO_VARIANT")
    if declared != VARIANT_NAME:
        raise ValueError(
            "the certificate adapter refuses to run under "
            f"BG_PROGPO_VARIANT={declared!r}; expected {VARIANT_NAME!r} so a "
            "run can never be tagged as one arm and trained as another"
        )

    # Every scalar is inherited from the matched ProGPO configuration.  The
    # certificate arm adds no hyperparameter of its own, so there is nothing
    # else to read here.
    tau_reward = float(
        os.environ.get(
            "BG_PROGPO_TAU_REWARD", str(bg_train.DEFAULT_TAU_REWARD)
        )
    )
    tau_progress = float(
        os.environ.get(
            "BG_PROGPO_TAU_PROGRESS", str(bg_train.DEFAULT_TAU_PROGRESS)
        )
    )
    lambda_aux = float(
        os.environ.get(
            "BG_PROGPO_LAMBDA_AUX", str(bg_train.DEFAULT_LAMBDA_AUX)
        )
    )
    epsilon = float(
        os.environ.get("BG_PROGPO_EPSILON", str(bg_train.DEFAULT_EPSILON))
    )
    for name, value in (
        ("tau_reward", tau_reward),
        ("tau_progress", tau_progress),
        ("lambda_aux", lambda_aux),
        ("epsilon", epsilon),
    ):
        bg_train._validate_nonnegative(name, value)

    # The parent arm's own validator, unmodified.  The certificate arm keeps
    # env.alfworld.exact_regret=True exactly as parent does -- it does not need
    # the planner, but removing it would change the rollout workload, the
    # wall-clock and the audit columns, i.e. more than one thing.
    if config is not None:
        bg_train._validate_runtime_config(config)

    bg_train.install_rollout_metadata(env_manager, rollout_loop)
    original = ray_trainer.compute_advantage

    def patched(data, adv_estimator, *args, **kwargs):
        if adv_estimator == ray_trainer.AdvantageEstimator.GRPO:
            multi_turn = bool(
                kwargs.get(
                    "multi_turn", args[3] if len(args) >= 4 else False
                )
            )
            return compute_certificate_advantage(
                data,
                tau_reward=tau_reward,
                tau_progress=tau_progress,
                lambda_aux=lambda_aux,
                epsilon=epsilon,
                multi_turn=multi_turn,
            )
        return original(data, adv_estimator, *args, **kwargs)

    patched._cert_progpo_advantage_patched = True
    patched._cert_progpo_original = original
    ray_trainer.compute_advantage = patched
    print(
        "[cert_progpo_advantage] installed "
        + json.dumps(
            {
                "variant": VARIANT_NAME,
                "detector": DETECTOR_NAME,
                "audit_precision": AUDIT_PRECISION,
                "audit_firing_rate": AUDIT_FIRING_RATE,
                "planner_for_certificate": False,
                "tau_reward": tau_reward,
                "tau_progress": tau_progress,
                "lambda_aux": lambda_aux,
                "epsilon": epsilon,
            },
            sort_keys=True,
        ),
        flush=True,
    )
