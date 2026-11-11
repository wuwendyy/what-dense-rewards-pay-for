"""sdar/verl entrypoint for the local exact-regret advantage overlay."""

from __future__ import annotations

import os
import sys
import importlib

import hydra
import ray
from omegaconf import OmegaConf


HERE = os.path.dirname(os.path.abspath(__file__))
SDAR = os.environ.get(
    "SDAR_HOME", "/mnt/bn/themis/yiyang/opd_exp/sdar"
)
SHADOW = os.environ.get(
    "REGRET_SHADOW",
    os.path.join(HERE, "verl_shadow"),
)


def _prepend_local_paths():
    """Keep the opt-in agent-system overlay ahead of the shared checkout."""
    # Insert in reverse desired order because every insert targets index zero.
    for path in (SDAR, HERE, SHADOW):
        while path in sys.path:
            sys.path.remove(path)
        sys.path.insert(0, path)


def _clear_deferred_training_imports():
    """Make the Ray actor resolve agent modules only after the overlay is set.

    Ray cloudpickles actor base classes.  In a prestarted worker that can import
    ``verl.trainer.main_ppo`` (and therefore ``agent_system``) before ``run`` is
    entered, defeating a later ``sys.path`` change.  This entrypoint deliberately
    uses a plain actor and reloads only the small set of training modules whose
    top-level imports bind agent-system objects.
    """
    prefixes = (
        "agent_system",
        "verl.trainer.main_ppo",
        "verl.trainer.ppo.ray_trainer",
    )
    for name in list(sys.modules):
        if any(name == prefix or name.startswith(prefix + ".")
               for prefix in prefixes):
            del sys.modules[name]

    # ``from package import child`` may reuse a stale child attribute even
    # after its sys.modules entry is gone.
    for parent_name, child in (
        ("verl.trainer", "main_ppo"),
        ("verl.trainer.ppo", "ray_trainer"),
    ):
        parent = sys.modules.get(parent_name)
        if parent is not None and hasattr(parent, child):
            delattr(parent, child)
    importlib.invalidate_caches()


def _apply_runtime_compat(config):
    """Opt in to kernels that are portable across worker CUDA runtimes.

    Some newly provisioned H100 workers cannot load the shared checkout's
    precompiled flash-attn CUDA extension (``device kernel image is invalid``).
    Keep rollout/vLLM and every learning setting unchanged, but make the
    actor/ref Hugging Face model use PyTorch SDPA and its padded forward path.
    Padded attention materializes larger logits during the PPO update, so use
    a smaller actor-only micro-batch.  PPO mini-batch size and gradient
    accumulation are unchanged; this is a memory partition, not a learning
    protocol change.
    """
    if os.environ.get("REGRET_SDPA_COMPAT", "0") != "1":
        return
    OmegaConf.update(
        config,
        "actor_rollout_ref.model.use_remove_padding",
        False,
        merge=False,
    )
    OmegaConf.update(
        config,
        "actor_rollout_ref.model.override_config._attn_implementation",
        "sdpa",
        merge=False,
        force_add=True,
    )
    actor_micro_text = os.environ.get(
        "REGRET_SDPA_ACTOR_MICRO_BATCH", "8"
    )
    try:
        actor_micro = int(actor_micro_text)
    except ValueError as exc:
        raise ValueError(
            "REGRET_SDPA_ACTOR_MICRO_BATCH must be an integer"
        ) from exc
    if not 1 <= actor_micro <= 32:
        raise ValueError(
            "REGRET_SDPA_ACTOR_MICRO_BATCH must be between 1 and 32"
        )
    OmegaConf.update(
        config,
        "actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu",
        actor_micro,
        merge=False,
    )
    print(
        "[runtime_compat] actor_ref_attention=sdpa "
        "use_remove_padding=false rollout_backend=unchanged "
        f"actor_micro_batch_per_gpu={actor_micro}",
        flush=True,
    )


_prepend_local_paths()

from verl.trainer.constants_ppo import get_ppo_ray_runtime_env  # noqa: E402


class _RegretTaskRunner:
    def run(self, config):
        _prepend_local_paths()
        _clear_deferred_training_imports()
        _prepend_local_paths()
        _apply_runtime_compat(config)

        # Import the shared runner only now, inside the Ray actor, so its
        # top-level imports bind to our opt-in agent_system overlay.
        from verl.trainer.main_ppo import TaskRunner as remote_task_runner
        base_task_runner = (
            remote_task_runner.__ray_metadata__.modified_class.__mro__[1]
        )
        from agent_system.environments.env_package.alfworld import (
            envs as alfworld_envs,
        )
        from agent_system.multi_turn_rollout import rollout_loop
        algorithm_module_name = os.environ.get(
            "REGRET_ALGO_MODULE", "agentic_regret_algo"
        )
        algorithm_module = importlib.import_module(algorithm_module_name)

        loaded = {
            "alfworld_envs": os.path.realpath(alfworld_envs.__file__),
            "rollout_loop": os.path.realpath(rollout_loop.__file__),
        }
        shadow_root = os.path.realpath(SHADOW) + os.sep
        print(f"[exact_regret_overlay] loaded={loaded}", flush=True)
        wrong = {
            name: path
            for name, path in loaded.items()
            if not path.startswith(shadow_root)
        }
        if wrong:
            raise RuntimeError(
                "exact-regret shadow import lost precedence: "
                f"expected_root={shadow_root!r} loaded={wrong}"
            )
        algorithm_module.install(config)
        if os.environ.get("REGRET_EVIDENCE_ENABLED", "0") == "1":
            from verl.trainer.ppo import ray_trainer
            import agentic_evidence

            agentic_evidence.install(ray_trainer, rollout_loop)
        return base_task_runner.run(self, config)


RegretTaskRunner = ray.remote(num_cpus=1)(_RegretTaskRunner)
CONFIG_DIR = os.path.join(SDAR, "verl", "trainer", "config")


def run_ppo(config):
    if not ray.is_initialized():
        default_runtime_env = get_ppo_ray_runtime_env()
        ray_init_kwargs = config.get("ray_init", {})
        runtime_env_kwargs = ray_init_kwargs.get("runtime_env", {})
        runtime_env = OmegaConf.merge(
            default_runtime_env, runtime_env_kwargs
        )
        ray_init_kwargs = OmegaConf.create(
            {**ray_init_kwargs, "runtime_env": runtime_env}
        )
        print(f"ray init kwargs: {ray_init_kwargs}", flush=True)
        ray.init(**OmegaConf.to_container(ray_init_kwargs))
    runner = RegretTaskRunner.remote()
    ray.get(runner.run.remote(config))


@hydra.main(
    config_path=CONFIG_DIR,
    config_name="ppo_trainer",
    version_base=None,
)
def main(config):
    run_ppo(config)


if __name__ == "__main__":
    main()
