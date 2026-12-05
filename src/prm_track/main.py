"""Entry point for the teammate track: the main line's fluxpo_verl.main plus the track's own hook.

Identical to `python -m fluxpo_verl.main` (same patches, same diagnostics, same resume logic), except that after
`fluxpo_verl.patches.install` it also runs `prm_track.turn_gae.install`, which only acts when `+fx.prm=turn_gae`,
and `prm_track.inv_penalty.install`, which only acts when `+fx.inv_kappa` > 0. It also registers the track's
mechanism couplings (prm_track/mech_couplings.py: C1Lself, C1Lshuf), which only matter when named as +fx.coupling.
No main-line file is modified.

Usage (via src/prm_track/run_arm_prm.sbatch): python -m prm_track.main <hydra overrides> +fx.prm=turn_gae ...
"""
import os
import sys

import hydra
import ray

import verl.trainer.main_ppo as M


@ray.remote(num_cpus=1)
class PrmTaskRunner:
    def run(self, config):
        sys.path.insert(0, config.fx.src_path)
        import prm_track.mech_couplings  # noqa: F401  registers C1Lself / C1Lshuf before install() builds the coupling
        from fluxpo_verl.patches import install
        from prm_track.turn_gae import install as install_prm
        from prm_track.inv_penalty import install as install_inv
        install(config)
        install_prm(config)
        install_inv(config)       # acts only when +fx.inv_kappa > 0 (REVIEW_2026-12-03 controls)
        orig_cls = M.TaskRunner.__ray_metadata__.modified_class
        return orig_cls.run(self, config)


def run_ppo(config):
    from omegaconf import OmegaConf
    from verl.trainer.constants_ppo import get_ppo_ray_runtime_env
    if not ray.is_initialized():
        rt = get_ppo_ray_runtime_env()
        rt = OmegaConf.to_container(rt) if not isinstance(rt, dict) else {k: (dict(v) if isinstance(v, dict) else v) for k, v in rt.items()}
        rt.setdefault("env_vars", {})["PYTHONPATH"] = config.fx.src_path + ":" + os.environ.get("PYTHONPATH", "")
        store_gb = float(os.environ.get("FX_RAY_STORE_GB", 32))      # same cap as the main line (D12)
        ray.init(runtime_env=rt, num_cpus=config.ray_init.get("num_cpus", None),
                 object_store_memory=int(store_gb * 1024 ** 3))
    ray.get(PrmTaskRunner.remote().run.remote(config))


@hydra.main(config_path=os.path.join(os.path.dirname(M.__file__), "config"), config_name="ppo_trainer", version_base=None)
def main(config):
    run_ppo(config)


if __name__ == "__main__":
    main()
