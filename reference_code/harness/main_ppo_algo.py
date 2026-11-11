"""Entrypoint that registers our custom advantage estimators, then delegates to verl.

verl runs fit() inside a ray actor (TaskRunner), so importing algos.py on the driver is NOT
enough -- the registry lives in the actor's process. verl anticipates this: run_ppo() takes a
`task_runner_class` override (main_ppo.py:46). We subclass TaskRunner, import algos.py inside
run(), and hand it back.

Nothing under yiyang/ is modified.

Usage: identical to verl's main_ppo, e.g.
    python -m main_ppo_algo algorithm.adv_estimator=teacher_shuffle_within ...
"""
import os
import sys

import hydra
import ray

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from verl.trainer.main_ppo import TaskRunner, run_ppo  # noqa: E402

_VERL_CONFIG = os.path.join(
    os.environ.get("VERL_HOME", "/mnt/bn/themis/yiyang/opd_exp/opd/OPD/verl"),
    "verl", "trainer", "config",
)


class _AlgoTaskRunner(TaskRunner):
    def run(self, config):
        # This executes INSIDE the ray actor -- the only place the registration counts.
        if _HERE not in sys.path:
            sys.path.insert(0, _HERE)
        import algos  # noqa: F401  (the @register_adv_est decorators fire on import)
        import widen

        widen.install()          # widen the advantage-kwargs whitelist (SOD needs responses/top-k ids)
        widen.install_metrics()  # actually LOG the extra_metrics -- verl drops them by default

        from verl.trainer.ppo.core_algos import ADV_ESTIMATOR_REGISTRY

        want = config.algorithm.adv_estimator
        assert want in ADV_ESTIMATOR_REGISTRY, (
            f"adv_estimator={want!r} not registered. Available: {sorted(ADV_ESTIMATOR_REGISTRY)}"
        )
        # A small number of long-response verifier-only arms can leave too little headroom for
        # vLLM's sleep/wake allocator at the default 0.8 cache watermark.  Allow a per-run runtime
        # override without changing the shared training command or the algorithmic objective.
        # Existing runs are unchanged unless the environment variable is explicitly set.
        gpu_memory_utilization = os.environ.get("ROLLOUT_GPU_MEMORY_UTILIZATION")
        if gpu_memory_utilization:
            value = float(gpu_memory_utilization)
            assert 0.0 < value < 1.0, value
            config.actor_rollout_ref.rollout.gpu_memory_utilization = value
            print(
                "[main_ppo_algo] rollout.gpu_memory_utilization "
                f"overridden to {value}",
                flush=True,
            )
        print(f"[main_ppo_algo] adv_estimator={want!r} resolved -> {ADV_ESTIMATOR_REGISTRY[want]}", flush=True)
        return super().run(config)


AlgoTaskRunner = ray.remote(num_cpus=1)(_AlgoTaskRunner)


@hydra.main(config_path=_VERL_CONFIG, config_name="ppo_trainer", version_base=None)
def main(config):
    run_ppo(config, task_runner_class=AlgoTaskRunner)


if __name__ == "__main__":
    main()
