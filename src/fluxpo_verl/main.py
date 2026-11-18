"""Entry point: verl-agent's main_ppo with FluxPO patches installed inside the TaskRunner.

Usage: python -m fluxpo_verl.main <verl-agent hydra overrides> +fx.estimator=E1 +fx.coupling=C1 \
         +fx.coupling_kwargs.beta=0.25 +fx.src_path=$SRC +fx.log_dir=$RUN/fx
"""
import os
import sys

import hydra
import ray

import verl.trainer.main_ppo as M


@ray.remote(num_cpus=1)
class FxTaskRunner:
    def run(self, config):
        sys.path.insert(0, config.fx.src_path)
        from fluxpo_verl.patches import install
        install(config)
        orig_cls = M.TaskRunner.__ray_metadata__.modified_class
        return orig_cls.run(self, config)


def run_ppo(config):
    from omegaconf import OmegaConf
    from verl.trainer.constants_ppo import get_ppo_ray_runtime_env
    if not ray.is_initialized():
        rt = get_ppo_ray_runtime_env()
        rt = OmegaConf.to_container(rt) if not isinstance(rt, dict) else {k: (dict(v) if isinstance(v, dict) else v) for k, v in rt.items()}
        rt.setdefault("env_vars", {})["PYTHONPATH"] = config.fx.src_path + ":" + os.environ.get("PYTHONPATH", "")
        # Ray sizes its store from the *node's* RAM (30%), but /dev/shm counts against the Slurm cgroup: cap it.
        store_gb = float(os.environ.get("FX_RAY_STORE_GB", 32))
        ray.init(runtime_env=rt, num_cpus=config.ray_init.get("num_cpus", None),
                 object_store_memory=int(store_gb * 1024 ** 3))
    ray.get(FxTaskRunner.remote().run.remote(config))


@hydra.main(config_path=os.path.join(os.path.dirname(M.__file__), "config"), config_name="ppo_trainer", version_base=None)
def main(config):
    run_ppo(config)


if __name__ == "__main__":
    main()
