#!/usr/bin/env python3
"""Audit LexiFlux process credit on information-gathering action proxies.

ALFWorld is partially observed from the policy's perspective, while the exact
shortest-path potential sees the complete TextWorld state.  Consequently, an
action can add useful information to the language-model history without
changing the latent-state shortest-path distance.  This read-only audit asks a
narrow question:

    When raw h* progress is zero, does LexiFlux centering assign negative
    process pressure to first-time information-gathering actions?

The action classes are deliberately transparent proxies, not semantic ground
truth.  A first-time ``open``, ``examine``, ``look``, or ``inventory`` action
is a stronger information proxy; first-time ``go to`` is reported separately.
Successful trajectories are separated from failures, but success does not
prove that any individual exploratory action was necessary.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import glob
import json
import math
import os
import re
from pathlib import Path
from typing import Any


ACTION_RE = re.compile(r"<action>\s*(.*?)\s*</action>", re.I | re.S)
INFO_VERBS = {"open", "examine", "look", "inventory"}
NAV_VERBS = {"go"}
MANIPULATION_VERBS = {
    "take",
    "move",
    "close",
    "clean",
    "cool",
    "heat",
    "use",
    "put",
    "toggle",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True)
    parser.add_argument("--max-step", type=int)
    parser.add_argument("--json-out", required=True)
    parser.add_argument("--md-out", required=True)
    return parser.parse_args()


def projected_action(row: dict[str, Any]) -> str:
    match = ACTION_RE.search(str(row.get("output", "")))
    return " ".join(match.group(1).lower().split()) if match else ""


def action_parts(action: str) -> tuple[str, str]:
    if action.startswith("go to "):
        return "go", action[len("go to ") :]
    pieces = action.split(maxsplit=1)
    if not pieces:
        return "<parse>", ""
    return pieces[0], pieces[1] if len(pieces) == 2 else ""


def load_unique_rows(run_dir: Path, max_step: int | None) -> list[dict[str, Any]]:
    paths = glob.glob(str(run_dir / "rollouts" / "*.jsonl"))
    paths.sort(key=lambda path: int(os.path.basename(path).split(".", 1)[0]))
    unique: dict[tuple[int, str, int], dict[str, Any]] = {}
    for path in paths:
        step = int(os.path.basename(path).split(".", 1)[0])
        if max_step is not None and step > max_step:
            continue
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                key = (
                    int(row["step"]),
                    str(row["audit_trajectory_uid"]),
                    int(row["audit_turn"]),
                )
                unique.setdefault(key, row)
    return list(unique.values())


def classify(rows: list[dict[str, Any]]) -> None:
    trajectories: dict[tuple[int, str], list[dict[str, Any]]] = (
        collections.defaultdict(list)
    )
    for row in rows:
        trajectories[
            (int(row["step"]), str(row["audit_trajectory_uid"]))
        ].append(row)
    for trajectory in trajectories.values():
        trajectory.sort(key=lambda row: int(row["audit_turn"]))
        seen_actions: set[tuple[str, str]] = set()
        for row in trajectory:
            action = projected_action(row)
            verb, target = action_parts(action)
            action_key = (verb, target)
            first_action = action_key not in seen_actions
            seen_actions.add(action_key)
            row["_action"] = action
            row["_verb"] = verb
            row["_target"] = target
            row["_first_action"] = first_action
            row["_first_info"] = first_action and verb in INFO_VERBS
            row["_repeat_info"] = (not first_action) and verb in INFO_VERBS
            row["_first_go"] = first_action and verb in NAV_VERBS
            row["_manipulation"] = verb in MANIPULATION_VERBS


def safe_div(num: float, den: float) -> float | None:
    return num / den if den else None


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    signed_mass = 0.0
    abs_mass = 0.0
    negative_mass = 0.0
    positive_mass = 0.0
    weighted_effective = 0.0
    total_weight = 0.0
    counts = collections.Counter()
    raw = collections.Counter()
    verbs = collections.Counter()
    for row in rows:
        beta = float(row["audit_beta"])
        process = float(row["audit_process_advantage"])
        effective = beta * process
        weight = float(row["audit_loss_measure_weight"])
        mass = effective * weight
        signed_mass += mass
        abs_mass += abs(mass)
        negative_mass += max(-mass, 0.0)
        positive_mass += max(mass, 0.0)
        weighted_effective += effective * weight
        total_weight += weight
        verbs[str(row["_verb"])] += 1

        if effective < -1e-12:
            counts["negative"] += 1
        elif effective > 1e-12:
            counts["positive"] += 1
        else:
            counts["zero"] += 1

        delta = float(row["audit_raw_potential_delta"])
        if delta < -1e-12:
            raw["regression"] += 1
        elif delta > 1e-12:
            raw["progress"] += 1
        else:
            raw["zero"] += 1
        if abs(delta) <= 1e-12 and effective < -1e-12:
            counts["zero_raw_negative_effective"] += 1
        if (
            str(row["audit_state_hash_before"])
            == str(row["audit_state_hash_after"])
        ):
            counts["state_self_loop"] += 1

    n = len(rows)
    return {
        "rows": n,
        "trajectories": len(
            {
                (int(row["step"]), str(row["audit_trajectory_uid"]))
                for row in rows
            }
        ),
        "effective_process_row_rates": {
            key: safe_div(counts[key], n)
            for key in ("negative", "zero", "positive")
        },
        "zero_raw_negative_effective_row_rate": safe_div(
            counts["zero_raw_negative_effective"], n
        ),
        "raw_potential_row_rates": {
            key: safe_div(raw[key], n)
            for key in ("regression", "zero", "progress")
        },
        "state_self_loop_rate": safe_div(counts["state_self_loop"], n),
        "loss_measure_weighted_effective_mean": safe_div(
            weighted_effective, total_weight
        ),
        "signed_process_actor_mass": signed_mass,
        "absolute_process_actor_mass": abs_mass,
        "negative_absolute_mass_fraction": safe_div(negative_mass, abs_mass),
        "positive_absolute_mass_fraction": safe_div(positive_mass, abs_mass),
        "verb_counts": dict(verbs.most_common()),
    }


def selected(
    rows: list[dict[str, Any]],
    *,
    category: str,
    outcome: float | None,
) -> list[dict[str, Any]]:
    def category_match(row: dict[str, Any]) -> bool:
        if category == "all_valid":
            return bool(row["audit_action_valid"])
        if category == "first_info":
            return bool(row["_first_info"]) and bool(row["audit_action_valid"])
        if category == "repeat_info":
            return bool(row["_repeat_info"]) and bool(row["audit_action_valid"])
        if category == "first_go":
            return bool(row["_first_go"]) and bool(row["audit_action_valid"])
        if category == "manipulation":
            return bool(row["_manipulation"]) and bool(row["audit_action_valid"])
        raise ValueError(category)

    return [
        row
        for row in rows
        if category_match(row)
        and (outcome is None or float(row["audit_outcome"]) == outcome)
        and bool(row["audit_process_eligible"])
        and row.get("audit_raw_potential_delta") is not None
    ]


def fmt(value: float | None, digits: int = 3) -> str:
    if value is None or not math.isfinite(value):
        return "NA"
    return f"{value:.{digits}f}"


def pct(value: float | None) -> str:
    if value is None or not math.isfinite(value):
        return "NA"
    return f"{100 * value:.1f}%"


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# LexiFlux information-credit audit",
        "",
        f"Generated: {report['generated_utc']}.",
        "",
        "This is a diagnostic of a specific partial-observability risk. "
        "First-time `open`, `examine`, `look`, and `inventory` actions are "
        "transparent information-gathering proxies; first-time navigation is "
        "reported separately. They are not labels of causal necessity.",
        "",
        "Process actor mass is `beta × process_advantage × "
        "audit_loss_measure_weight` after distributed copies are folded to one "
        "behavior action.",
        "",
        "| outcome | action class | rows | process −/0/+ | raw h* −/0/+ | "
        "raw=0 but process<0 | self-loop | weighted process mean | negative "
        "mass share |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    labels = {
        "all": "all",
        "success": "success",
        "failure": "failure",
    }
    categories = {
        "all_valid": "all valid",
        "first_info": "first information",
        "repeat_info": "repeated information",
        "first_go": "first navigation",
        "manipulation": "manipulation",
    }
    for outcome_key in ("all", "success", "failure"):
        for category in categories:
            value = report["groups"][f"{outcome_key}:{category}"]
            effective = value["effective_process_row_rates"]
            raw = value["raw_potential_row_rates"]
            lines.append(
                f"| {labels[outcome_key]} | {categories[category]} | "
                f"{value['rows']} | "
                f"{pct(effective['negative'])}/{pct(effective['zero'])}/"
                f"{pct(effective['positive'])} | "
                f"{pct(raw['regression'])}/{pct(raw['zero'])}/"
                f"{pct(raw['progress'])} | "
                f"{pct(value['zero_raw_negative_effective_row_rate'])} | "
                f"{pct(value['state_self_loop_rate'])} | "
                f"{fmt(value['loss_measure_weighted_effective_mean'], 4)} | "
                f"{pct(value['negative_absolute_mass_fraction'])} |"
            )

    success_info = report["groups"]["success:first_info"]
    all_info = report["groups"]["all:first_info"]
    success_go = report["groups"]["success:first_go"]
    observed_anti_information = bool(
        (success_info["zero_raw_negative_effective_row_rate"] or 0.0) > 0.0
    )
    lines += [
        "",
        "## Interpretation gate",
        "",
        (
            f"Among successful-trajectory first-information proxies, "
            f"{pct(success_info['zero_raw_negative_effective_row_rate'])} of "
            f"rows have zero raw h* progress but negative effective process "
            f"credit; their negative share of nonzero absolute process mass is "
            f"{pct(success_info['negative_absolute_mass_fraction'])}."
        ),
        "",
        (
            f"Across both outcomes the corresponding row rate is "
            f"{pct(all_info['zero_raw_negative_effective_row_rate'])}."
        ),
        "",
        (
            "**Observed anti-information proxy pressure.** This downgrades the "
            "current LexiFlux interpretation and motivates a history-aware "
            "uncertainty shield."
            if observed_anti_information
            else "**The narrow anti-information proxy gate passes:** no "
            "first-information action with zero raw h* progress received "
            "negative effective process credit in this sample."
        ),
        "",
        (
            f"Successful first-navigation actions have raw/effective regression "
            f"rate {pct(success_go['raw_potential_row_rates']['regression'])}; "
            f"these cases still require qualitative inspection because "
            f"navigation can reveal a new location."
        ),
        "",
        "This does not prove that the privileged potential is unbiased in a "
        "POMDP. The lexical proxy is not a causal necessity label, and the "
        "audit should not be used to delete outcome credit.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    args = parse_args()
    rows = load_unique_rows(Path(args.run), args.max_step)
    classify(rows)
    groups: dict[str, Any] = {}
    outcomes = {"all": None, "success": 1.0, "failure": 0.0}
    categories = (
        "all_valid",
        "first_info",
        "repeat_info",
        "first_go",
        "manipulation",
    )
    for outcome_key, outcome in outcomes.items():
        for category in categories:
            groups[f"{outcome_key}:{category}"] = summarize(
                selected(rows, category=category, outcome=outcome)
            )
    report = {
        "schema_version": 1,
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "run": os.path.abspath(args.run),
        "max_step": args.max_step,
        "steps": sorted({int(row["step"]) for row in rows}),
        "unique_behavior_rows": len(rows),
        "groups": groups,
        "limitations": [
            "Action classes are lexical proxies, not necessity labels.",
            "Success association is not action-level causality.",
            "The audit does not yet include independent training seeds.",
        ],
    }
    Path(args.json_out).write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    Path(args.md_out).write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps(report["groups"]["success:first_info"], indent=2))
    print(f"wrote {args.json_out}")
    print(f"wrote {args.md_out}")


if __name__ == "__main__":
    main()
