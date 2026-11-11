"""Padding/reorder-safe lossless evidence hooks for GraphGPO reproduction.

The shared VERL trainer dumps training text only after the advantage has been
computed, but its dump callback does not receive the training ``DataProto``.
This module bridges that narrow gap with one driver-local pending payload.  It
also dumps validation directly from the multi-turn collector: the shared
validation logger pairs episode-level prompts with turn-level outputs and
therefore truncates/misaligns agent trajectories.

These hooks are observational only.  They neither modify rewards nor tensors
used by the actor update.
"""

from __future__ import annotations

import json
import math
import os
from typing import Any

import numpy as np
import torch


SCHEMA_VERSION = 5
TRANSPORT_ROW_FIELD = "_agentic_evidence_source_row_v1"
_PENDING_TRAINING: dict[str, list[Any]] | None = None
_PENDING_ROW_MAPPING: list[int] | None = None


def _python_scalar(value: Any) -> Any:
    """Convert numpy/torch scalars to strict JSON values."""

    if isinstance(value, torch.Tensor):
        if value.numel() != 1:
            raise ValueError(
                f"expected scalar tensor, got shape={tuple(value.shape)}"
            )
        value = value.detach().cpu().reshape(-1)[0].item()
    elif isinstance(value, np.ndarray):
        if value.size != 1:
            raise ValueError(
                f"expected scalar array, got shape={value.shape}"
            )
        value = value.reshape(-1)[0]
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="replace")
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _python_list(values: Any, rows: int, name: str) -> list[Any]:
    """Flatten a row field and make every element JSON serializable."""

    if isinstance(values, torch.Tensor):
        values = values.detach().cpu().numpy()
    array = np.asarray(values, dtype=object).reshape(-1)
    if len(array) != rows:
        raise ValueError(
            f"evidence field {name!r} has {len(array)} rows, expected {rows}"
        )
    return [_python_scalar(value) for value in array]


def capture_training_evidence(
    fields: dict[str, Any],
    *,
    rows: int,
) -> None:
    """Hold one aligned training payload until the trainer dumps its text."""

    global _PENDING_TRAINING, _PENDING_ROW_MAPPING
    if _PENDING_TRAINING is not None or _PENDING_ROW_MAPPING is not None:
        raise RuntimeError("previous training evidence was not consumed")
    payload = {
        f"audit_{name}": _python_list(values, rows, name)
        for name, values in fields.items()
    }
    payload["audit_schema_version"] = [SCHEMA_VERSION] * rows
    payload["audit_split"] = ["train"] * rows
    _PENDING_TRAINING = payload
    _PENDING_ROW_MAPPING = list(range(rows))


def pop_training_evidence(rows: int) -> dict[str, list[Any]]:
    """Return pending evidence in the trainer's final padded/reordered order."""

    global _PENDING_TRAINING, _PENDING_ROW_MAPPING
    if _PENDING_TRAINING is None:
        raise RuntimeError(
            "rollout_data_dir is enabled but exact-regret evidence was not "
            "captured before the generation dump"
        )
    payload = _PENDING_TRAINING
    mapping = _PENDING_ROW_MAPPING
    _PENDING_TRAINING = None
    _PENDING_ROW_MAPPING = None
    if mapping is None:
        raise RuntimeError("training evidence row mapping is absent")
    if len(mapping) != rows:
        raise RuntimeError(
            "training evidence/text row mapping mismatch: "
            f"text={rows}, mapping={len(mapping)}"
        )
    lengths = {
        key: len(values)
        for key, values in payload.items()
    }
    unique_lengths = set(lengths.values())
    if len(unique_lengths) != 1:
        raise RuntimeError(
            "exact-regret evidence fields are internally misaligned: "
            f"lengths={lengths}"
        )
    base_rows = next(iter(unique_lengths), 0)
    normalized = []
    for position, value in enumerate(mapping):
        if isinstance(value, (bool, np.bool_)):
            raise TypeError(f"evidence row mapping[{position}] is boolean")
        index = int(value)
        if index != value or not 0 <= index < base_rows:
            raise ValueError(
                f"evidence row mapping[{position}]={value!r} outside "
                f"[0,{base_rows})"
            )
        normalized.append(index)
    return {
        key: [values[index] for index in normalized]
        for key, values in payload.items()
    }


def _transport_row_mapping(data: Any, *, stage: str) -> list[int]:
    """Read the private source-row field from a DataProto-like batch."""

    values = data.non_tensor_batch.get(TRANSPORT_ROW_FIELD)
    if values is None:
        raise RuntimeError(
            f"training evidence transport field is absent after {stage}"
        )
    array = np.asarray(values)
    if array.ndim != 1:
        raise RuntimeError(
            "training evidence transport field must be one-dimensional: "
            f"stage={stage} shape={array.shape}"
        )
    rows = len(data)
    if len(array) != rows:
        raise RuntimeError(
            "training evidence transport/DataProto row mismatch: "
            f"stage={stage} transport={len(array)} data={rows}"
        )
    mapping: list[int] = []
    for position, value in enumerate(array.tolist()):
        if isinstance(value, (bool, np.bool_)) or not isinstance(
            value, (int, np.integer)
        ):
            raise TypeError(
                "training evidence transport row ids must be integers: "
                f"stage={stage} position={position} value={value!r}"
            )
        mapping.append(int(value))
    return mapping


def _record_transport_order(data: Any, *, stage: str) -> None:
    """Persist the current padded/reordered order for the later dump hook."""

    global _PENDING_ROW_MAPPING
    if _PENDING_TRAINING is None:
        raise RuntimeError(
            f"training evidence payload is absent while recording {stage}"
        )
    mapping = _transport_row_mapping(data, stage=stage)
    lengths = {len(values) for values in _PENDING_TRAINING.values()}
    if len(lengths) != 1:
        raise RuntimeError(
            "training evidence fields became internally misaligned before "
            f"{stage}: lengths={sorted(lengths)}"
        )
    base_rows = next(iter(lengths), 0)
    for position, source_row in enumerate(mapping):
        if not 0 <= source_row < base_rows:
            raise ValueError(
                "training evidence transport row id is out of range: "
                f"stage={stage} position={position} value={source_row} "
                f"base_rows={base_rows}"
            )
    _PENDING_ROW_MAPPING = mapping


def _field_or_none(data, name: str, rows: int) -> list[Any]:
    values = data.non_tensor_batch.get(name)
    if values is None:
        return [None] * rows
    return _python_list(values, rows, name)


def _decode_rows(tokenizer, tensor: torch.Tensor) -> list[str]:
    return tokenizer.batch_decode(
        tensor,
        skip_special_tokens=True,
    )


def _dump_validation_dataproto(
    collector,
    data,
    *,
    global_step: int,
    batch_index: int,
) -> str | None:
    """Write every validation turn with aligned trajectory metadata."""

    validation_dir = collector.config.trainer.get(
        "validation_data_dir",
        None,
    )
    if not validation_dir:
        return None

    rows = int(data.batch["responses"].shape[0])
    inputs = _decode_rows(collector.tokenizer, data.batch["prompts"])
    outputs = _decode_rows(collector.tokenizer, data.batch["responses"])
    if len(inputs) != rows or len(outputs) != rows:
        raise RuntimeError(
            "validation text/DataProto row mismatch: "
            f"rows={rows}, inputs={len(inputs)}, outputs={len(outputs)}"
        )

    response_mask = data.batch.get("response_mask")
    if response_mask is None:
        response_tokens = [None] * rows
    else:
        response_tokens = _python_list(
            response_mask.detach().sum(dim=-1),
            rows,
            "response_tokens",
        )

    metadata_sources = {
        "prompt_uid": "uid",
        "trajectory_uid": "traj_uid",
        "turn": "turn_step",
        "episode_reward": "episode_rewards",
        "episode_length": "episode_lengths",
        "action_valid": "is_action_valid",
        "gamefile": "gamefile",
        "tool_callings": "tool_callings",
        "data_source": "data_source",
    }
    metadata_sources.update(
        {
            name: name
            for name in sorted(data.non_tensor_batch)
            if "success_rate" in name and name not in metadata_sources
        }
    )
    metadata = {
        f"audit_{output_name}": _field_or_none(
            data,
            source_name,
            rows,
        )
        for output_name, source_name in metadata_sources.items()
    }

    os.makedirs(validation_dir, exist_ok=True)
    filename = os.path.join(
        validation_dir,
        f"{global_step}_{batch_index:04d}.jsonl",
    )
    with open(filename, "w", encoding="utf-8") as output:
        for row in range(rows):
            record = {
                "input": inputs[row],
                "output": outputs[row],
                "step": int(global_step),
                "audit_schema_version": SCHEMA_VERSION,
                "audit_split": "validation",
                "audit_validation_batch": int(batch_index),
                "audit_response_tokens": response_tokens[row],
            }
            record.update(
                {
                    name: values[row]
                    for name, values in metadata.items()
                }
            )
            output.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                    allow_nan=False,
                )
                + "\n"
            )
    print(
        "[exact_regret_evidence] dumped validation turns "
        f"rows={rows} path={filename}",
        flush=True,
    )
    return filename


def install(ray_trainer, rollout_loop) -> None:
    """Install driver-local training and validation dump hooks."""

    trainer_cls = ray_trainer.RayPPOTrainer
    collector_cls = rollout_loop.TrajectoryCollector
    patch_targets = (
        trainer_cls._dump_generations,
        trainer_cls._balance_batch,
        ray_trainer.adjust_batch,
    )
    patch_state = [
        bool(getattr(target, "_exact_evidence_padding_v1_patched", False))
        for target in patch_targets
    ]
    if all(patch_state):
        return
    if any(patch_state):
        raise RuntimeError(
            "partial padding-safe evidence installation detected: "
            f"state={patch_state}"
        )

    original_dump = trainer_cls._dump_generations
    original_validate = trainer_cls._validate
    original_multi_turn = collector_cls.multi_turn_loop
    original_adjust = ray_trainer.adjust_batch
    original_balance = trainer_cls._balance_batch

    def adjust_with_evidence(config, data, mode="copy"):
        adjusted = original_adjust(config, data, mode=mode)
        if _PENDING_TRAINING is not None:
            _record_transport_order(adjusted, stage="adjust_batch")
            balance_batch = config.trainer.get("balance_batch", False)
            if not bool(balance_batch):
                adjusted.non_tensor_batch.pop(TRANSPORT_ROW_FIELD, None)
        return adjusted

    def balance_with_evidence(
        self,
        batch,
        metrics,
        logging_prefix="global_seqlen",
    ):
        result = original_balance(
            self,
            batch,
            metrics,
            logging_prefix=logging_prefix,
        )
        if _PENDING_TRAINING is not None:
            _record_transport_order(batch, stage="_balance_batch")
            removed = batch.non_tensor_batch.pop(
                TRANSPORT_ROW_FIELD,
                None,
            )
            if removed is None:
                raise RuntimeError(
                    "training evidence transport field vanished before actor"
                )
        return result

    def dump_with_evidence(
        self,
        inputs,
        outputs,
        scores,
        reward_extra_infos_dict,
        dump_path,
    ):
        rows = len(inputs)
        if len(outputs) != rows or len(scores) != rows:
            raise RuntimeError(
                "training generation fields are not row-aligned: "
                f"inputs={rows}, outputs={len(outputs)}, scores={len(scores)}"
            )
        extra = dict(reward_extra_infos_dict or {})
        evidence = pop_training_evidence(rows)
        collisions = sorted(set(extra).intersection(evidence))
        if collisions:
            raise RuntimeError(
                f"exact evidence key collision: {collisions}"
            )
        extra.update(evidence)
        return original_dump(
            self,
            inputs=inputs,
            outputs=outputs,
            scores=scores,
            reward_extra_infos_dict=extra,
            dump_path=dump_path,
        )

    def validate_with_context(self):
        self.traj_collector._exact_evidence_validation_step = int(
            self.global_steps
        )
        self.traj_collector._exact_evidence_validation_batch = 0
        return original_validate(self)

    def multi_turn_with_validation_dump(self, *args, **kwargs):
        data = original_multi_turn(self, *args, **kwargs)
        is_train = kwargs.get("is_train")
        if is_train is None and len(args) >= 4:
            is_train = args[3]
        if is_train is False:
            step = int(
                getattr(self, "_exact_evidence_validation_step", -1)
            )
            batch_index = int(
                getattr(self, "_exact_evidence_validation_batch", 0)
            )
            _dump_validation_dataproto(
                self,
                data,
                global_step=step,
                batch_index=batch_index,
            )
            self._exact_evidence_validation_batch = batch_index + 1
        return data

    adjust_with_evidence._exact_evidence_padding_v1_patched = True
    balance_with_evidence._exact_evidence_padding_v1_patched = True
    dump_with_evidence._exact_evidence_padding_v1_patched = True
    dump_with_evidence._exact_evidence_patched = True
    ray_trainer.adjust_batch = adjust_with_evidence
    trainer_cls._balance_batch = balance_with_evidence
    trainer_cls._dump_generations = dump_with_evidence
    trainer_cls._validate = validate_with_context
    collector_cls.multi_turn_loop = multi_turn_with_validation_dump
    print(
        "[exact_regret_evidence_padding_v1] installed padding/reorder-safe "
        "lossless train/validation hooks",
        flush=True,
    )
