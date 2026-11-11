#!/usr/bin/env python3
"""Analyze the frozen paired ALFWorld valid_unseen endpoint.

The script refuses to read either arm until both SEALED_COMPLETED markers
exist.  Pairing is by the fixed, unique gamefile identity, never collector
position.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections import defaultdict
from pathlib import Path

import numpy as np


EXPECTED_GAMES = 134
MANIFEST_SHA256 = (
    "f51bd929b4248a6cfd83fed3982ca87cc0f031bcb579a091d5fff6b6c77c11ec"
)
VALIDATION_DIR = "validation_DO_NOT_READ_UNTIL_PAIR_COMPLETE"
ADMISSIBLE_MARKER = "Your admissible actions of the current situation are:"
ADMISSIBLE_END = "].\n\nNow"
QUOTED_ACTION_RE = re.compile(r"'([^']*)'")


def projected_action(output: str) -> str:
    lowered = output.lower()
    start = lowered.find("<action>")
    end = lowered.find("</action>")
    if start < 0 or end < 0:
        return lowered[-30:].strip()
    return lowered[start + len("<action>") : end].strip()


def advertised_actions(prompt: str) -> set[str]:
    start = prompt.find(ADMISSIBLE_MARKER)
    if start < 0:
        return set()
    end = prompt.find(ADMISSIBLE_END, start)
    if end < 0:
        return set()
    return {
        value.lower()
        for value in QUOTED_ACTION_RE.findall(prompt[start : end + 1])
    }


def task_text(prompt: str) -> str:
    matches = re.findall(r"Your task is to:\s*([^\n]+)", prompt)
    if not matches:
        raise ValueError("task text absent")
    return matches[-1].strip()


def task_type(task: str) -> str:
    lowered = task.lower()
    if lowered.startswith("look at") or "examine" in lowered:
        return "look"
    if "clean" in lowered:
        return "clean"
    if "cool" in lowered:
        return "cool"
    if "heat" in lowered:
        return "heat"
    if "two " in lowered or lowered.startswith("put two"):
        return "two"
    return "place"


def observation_text(prompt: str) -> str | None:
    match = re.search(
        r"Your current observation is:\s*(.*?)\n\n(?:Your task is to:|"
        r"Your admissible actions)",
        prompt,
        flags=re.DOTALL,
    )
    if match is None:
        return None
    return " ".join(match.group(1).split()).lower()


def _manifest_hash(gamefiles: list[str]) -> str:
    payload = "".join(f"{path}\n" for path in sorted(gamefiles)).encode()
    return hashlib.sha256(payload).hexdigest()


def load_arm(arm_dir: Path) -> dict[str, dict]:
    if not (arm_dir / "SEALED_COMPLETED").is_file():
        raise ValueError(f"sealed completion marker absent: {arm_dir}")
    validation_dir = arm_dir / VALIDATION_DIR
    files = sorted(validation_dir.glob("50_*.jsonl"))
    if not files:
        raise ValueError(f"validation artifacts absent: {validation_dir}")

    grouped: dict[str, list[dict]] = defaultdict(list)
    for path in files:
        with path.open(encoding="utf-8") as source:
            for line_number, line in enumerate(source, 1):
                row = json.loads(line)
                for key in (
                    "audit_trajectory_uid",
                    "audit_gamefile",
                    "audit_turn",
                    "audit_episode_reward",
                    "audit_episode_length",
                    "audit_action_valid",
                    "input",
                    "output",
                ):
                    if key not in row:
                        raise ValueError(
                            f"{path}:{line_number} missing {key}"
                        )
                grouped[str(row["audit_trajectory_uid"])].append(row)

    records: dict[str, dict] = {}
    for uid, rows in grouped.items():
        rows.sort(key=lambda row: int(row["audit_turn"]))
        turns = [int(row["audit_turn"]) for row in rows]
        if turns != list(range(len(turns))):
            raise ValueError(f"nonconsecutive turns for {uid}")
        gamefiles = {str(row["audit_gamefile"]) for row in rows}
        rewards = {float(row["audit_episode_reward"]) for row in rows}
        lengths = {float(row["audit_episode_length"]) for row in rows}
        if len(gamefiles) != 1 or len(rewards) != 1 or len(lengths) != 1:
            raise ValueError(f"trajectory metadata changed for {uid}")
        gamefile = next(iter(gamefiles))
        if gamefile in records:
            raise ValueError(f"duplicate fixed gamefile: {gamefile}")
        actions = [projected_action(str(row["output"])) for row in rows]
        admissible = [
            action in advertised_actions(str(row["input"]))
            for action, row in zip(actions, rows)
        ]
        observations = [
            observation_text(str(row["input"])) for row in rows
        ]
        observed = [value for value in observations if value is not None]
        repeated_observations = len(observed) - len(set(observed))
        records[gamefile] = {
            "gamefile": gamefile,
            "task": task_text(str(rows[0]["input"])),
            "task_type": task_type(task_text(str(rows[0]["input"]))),
            "success": float(next(iter(rewards))) > 0.0,
            "length": float(next(iter(lengths)),
            ),
            "actions": len(actions),
            # Retain the complete immutable action trace for post-completion
            # behavior casebooks.  The sealed aggregate analyzer continues to
            # use ``actions`` as the numeric turn count, so this is additive
            # and does not change its endpoint statistics.
            "action_sequence": actions,
            "protocol_valid_rate": float(
                np.mean(
                    [bool(row["audit_action_valid"]) for row in rows]
                )
            ),
            "admissible_action_rate": float(np.mean(admissible)),
            "repeated_action_rate": (
                1.0 - len(set(actions)) / len(actions) if actions else 0.0
            ),
            "observation_revisit_rate": (
                repeated_observations / len(observed) if observed else None
            ),
        }

    if len(records) != EXPECTED_GAMES:
        raise ValueError(
            f"{arm_dir}: {len(records)} games != {EXPECTED_GAMES}"
        )
    actual_manifest = _manifest_hash(list(records))
    if actual_manifest != MANIFEST_SHA256:
        raise ValueError(
            f"{arm_dir}: manifest {actual_manifest} != {MANIFEST_SHA256}"
        )
    return records


def exact_paired_binary_pvalue(left_only: int, right_only: int) -> float:
    discordant = left_only + right_only
    if discordant == 0:
        return 1.0
    tail = min(left_only, right_only)
    probability = sum(
        math.comb(discordant, value) for value in range(tail + 1)
    ) / (2**discordant)
    return min(1.0, 2.0 * probability)


def bootstrap_intervals(
    differences: np.ndarray,
    strata: list[str],
    *,
    samples: int,
    seed: int,
) -> dict:
    rng = np.random.default_rng(seed)
    n = len(differences)
    indices = rng.integers(0, n, size=(samples, n))
    game_boot = differences[indices].mean(axis=1)

    task_names = sorted(set(strata))
    task_values = {
        name: differences[
            np.asarray([value == name for value in strata], dtype=bool)
        ]
        for name in task_names
    }
    task_boot = np.zeros(samples, dtype=np.float64)
    for index in range(samples):
        drawn = rng.choice(task_names, size=len(task_names), replace=True)
        sampled = np.concatenate([task_values[name] for name in drawn])
        task_boot[index] = sampled.mean()
    return {
        "paired_gamefile_bootstrap_ci95": np.quantile(
            game_boot, [0.025, 0.975]
        ).tolist(),
        "paired_gamefile_bootstrap_one_sided_95_lower": float(
            np.quantile(game_boot, 0.05)
        ),
        "task_cluster_bootstrap_ci95": np.quantile(
            task_boot, [0.025, 0.975]
        ).tolist(),
        "task_cluster_bootstrap_one_sided_95_lower": float(
            np.quantile(task_boot, 0.05)
        ),
    }


def analyze(
    candidate: dict[str, dict],
    control: dict[str, dict],
    *,
    samples: int,
    seed: int,
    noninferiority_margin: float,
) -> dict:
    if set(candidate) != set(control):
        raise ValueError("candidate/control gamefile sets differ")
    games = sorted(candidate)
    candidate_values = np.asarray(
        [float(candidate[game]["success"]) for game in games]
    )
    control_values = np.asarray(
        [float(control[game]["success"]) for game in games]
    )
    differences = candidate_values - control_values
    strata = [candidate[game]["task_type"] for game in games]
    if any(
        candidate[game]["task_type"] != control[game]["task_type"]
        for game in games
    ):
        raise ValueError("paired task types differ")
    intervals = bootstrap_intervals(
        differences, strata, samples=samples, seed=seed
    )
    candidate_only = int(
        np.sum((candidate_values == 1.0) & (control_values == 0.0))
    )
    control_only = int(
        np.sum((candidate_values == 0.0) & (control_values == 1.0))
    )
    point = float(differences.mean())
    lower = intervals["paired_gamefile_bootstrap_one_sided_95_lower"]

    per_task = {}
    for name in sorted(set(strata)):
        selected = [game for game in games if candidate[game]["task_type"] == name]
        per_task[name] = {
            "n": len(selected),
            "candidate_success_rate": float(
                np.mean([candidate[game]["success"] for game in selected])
            ),
            "control_success_rate": float(
                np.mean([control[game]["success"] for game in selected])
            ),
        }
        per_task[name]["difference"] = (
            per_task[name]["candidate_success_rate"]
            - per_task[name]["control_success_rate"]
        )

    diagnostics = {}
    for label, arm in (("candidate", candidate), ("control", control)):
        diagnostics[label] = {
            key: float(
                np.mean(
                    [
                        record[key]
                        for record in arm.values()
                        if record[key] is not None
                    ]
                )
            )
            for key in (
                "length",
                "protocol_valid_rate",
                "admissible_action_rate",
                "repeated_action_rate",
                "observation_revisit_rate",
            )
        }

    return {
        "schema_version": 1,
        "games": len(games),
        "manifest_sha256": _manifest_hash(games),
        "candidate_successes": int(candidate_values.sum()),
        "control_successes": int(control_values.sum()),
        "candidate_success_rate": float(candidate_values.mean()),
        "control_success_rate": float(control_values.mean()),
        "candidate_minus_control": point,
        "candidate_only_successes": candidate_only,
        "control_only_successes": control_only,
        "mcnemar_exact_two_sided_p": exact_paired_binary_pvalue(
            candidate_only, control_only
        ),
        **intervals,
        "noninferiority_margin": noninferiority_margin,
        "noninferiority_passed": (
            point >= 0.0 and lower > -noninferiority_margin
        ),
        "superiority_passed": (
            intervals["paired_gamefile_bootstrap_ci95"][0] > 0.0
        ),
        "per_task": per_task,
        "diagnostics": diagnostics,
        "discordant_games": [
            {
                "gamefile": game,
                "task_type": candidate[game]["task_type"],
                "candidate_success": candidate[game]["success"],
                "control_success": control[game]["success"],
            }
            for game in games
            if candidate[game]["success"] != control[game]["success"]
        ],
        "limitations": [
            "one training seed; intervals condition on fixed checkpoints",
            "audit_action_valid is protocol-format validity, not environment admissibility",
            "exact latent-state hashes are absent from frozen validation rows; observation revisit is only a prompt-observation proxy",
        ],
    }


def markdown(result: dict) -> str:
    game_ci = result["paired_gamefile_bootstrap_ci95"]
    task_ci = result["task_cluster_bootstrap_ci95"]
    lines = [
        "# Sealed ALFWorld valid_unseen paired endpoint",
        "",
        "Both arm-completion markers were required before either validation "
        "artifact was opened. All 134 frozen gamefiles are paired exactly.",
        "",
        "## Primary outcome",
        "",
        "| candidate | control | delta | gamefile CI95 | task-cluster CI95 | discordant C/T | McNemar p | NI | superiority |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        f"| {result['candidate_successes']}/134="
        f"{result['candidate_success_rate']:.4f} | "
        f"{result['control_successes']}/134="
        f"{result['control_success_rate']:.4f} | "
        f"{result['candidate_minus_control']:+.4f} | "
        f"[{game_ci[0]:+.4f},{game_ci[1]:+.4f}] | "
        f"[{task_ci[0]:+.4f},{task_ci[1]:+.4f}] | "
        f"{result['candidate_only_successes']}/"
        f"{result['control_only_successes']} | "
        f"{result['mcnemar_exact_two_sided_p']:.4g} | "
        f"{result['noninferiority_passed']} | "
        f"{result['superiority_passed']} |",
        "",
        f"Noninferiority requires point estimate >= 0 and the one-sided 95% "
        f"paired-game lower bound above "
        f"`-{100 * result['noninferiority_margin']:.1f} pp`. "
        "Superiority requires the two-sided paired-game 95% lower bound > 0.",
        "",
        "## Per-task outcome",
        "",
        "| task | n | candidate | control | delta |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, record in result["per_task"].items():
        lines.append(
            f"| {name} | {record['n']} | "
            f"{record['candidate_success_rate']:.4f} | "
            f"{record['control_success_rate']:.4f} | "
            f"{record['difference']:+.4f} |"
        )
    lines.extend(
        [
            "",
            "## Behavior diagnostics",
            "",
            "| arm | length | protocol valid | admissible | repeated action | observation revisit |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for label, record in result["diagnostics"].items():
        lines.append(
            f"| {label} | {record['length']:.2f} | "
            f"{record['protocol_valid_rate']:.4f} | "
            f"{record['admissible_action_rate']:.4f} | "
            f"{record['repeated_action_rate']:.4f} | "
            f"{record['observation_revisit_rate']:.4f} |"
        )
    lines.extend(["", "## Discordant games", ""])
    for record in result["discordant_games"]:
        lines.append(
            f"- `{record['gamefile']}` ({record['task_type']}): "
            f"candidate={int(record['candidate_success'])}, "
            f"control={int(record['control_success'])}"
        )
    lines.extend(["", "## Limitations", ""])
    lines.extend(f"- {value}" for value in result["limitations"])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--control", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    parser.add_argument("--bootstrap", type=int, default=50_000)
    parser.add_argument("--seed", type=int, default=20260728)
    parser.add_argument(
        "--noninferiority-margin", type=float, default=0.025
    )
    args = parser.parse_args()

    # This is the anti-peeking gate.
    for arm in (args.candidate, args.control):
        if not (arm / "SEALED_COMPLETED").is_file():
            raise SystemExit(
                f"REFUSE_TO_OPEN: both SEALED_COMPLETED markers required; "
                f"missing {arm / 'SEALED_COMPLETED'}"
            )

    result = analyze(
        load_arm(args.candidate),
        load_arm(args.control),
        samples=args.bootstrap,
        seed=args.seed,
        noninferiority_margin=args.noninferiority_margin,
    )
    args.output_json.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    args.output_md.write_text(markdown(result), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
