#!/usr/bin/env bash
# Regenerate the track's job scripts from the main line's, so main-line fixes (node excludes, TMPDIR, CKW guard...)
# are picked up without hand-editing. Only two differences are introduced; `diff` the results to see them.
set -euo pipefail
cd "$(dirname "$0")/.."            # src/
H=$(git rev-parse --short HEAD)
{ echo '#!/usr/bin/env bash'
  echo "# GENERATED for the teammate track from src/train/run_arm.sbatch at commit $H. Three changes only:"
  echo "#   1. entry module fluxpo_verl.main -> prm_track.main (main-line patches + the track's hooks),"
  echo "#   2. default WandB project fluxpo-babel -> fluxpo-prm-track,"
  echo "#   3. verl-agent's invalid-action penalty is settable (IAP=True IAP_COEF=0.1); off by default, as on the main"
  echo "#      line. It only acts for coupling=native: fx couplings never read token_level_scores (prm_track/inv_penalty.py)."
  echo "# Regenerate after main-line fixes to run_arm.sbatch:  bash src/prm_track/regen_scripts.sh"
  tail -n +2 train/run_arm.sbatch | sed -e 's/python3 -m fluxpo_verl\.main/python3 -m prm_track.main/' \
                                        -e 's/WANDB_PROJECT:-fluxpo-babel/WANDB_PROJECT:-fluxpo-prm-track/' \
        -e 's/actor_rollout_ref\.actor\.use_invalid_action_penalty=False/actor_rollout_ref.actor.use_invalid_action_penalty=${IAP:-False} actor_rollout_ref.actor.invalid_action_penalty_coef=${IAP_COEF:-0.1}/' \
        -e "s/CLIP_LOW CLIP_HIGH'\.split()/CLIP_LOW CLIP_HIGH IAP IAP_COEF'.split()/"
} > prm_track/run_arm_prm.sbatch
{ echo '#!/usr/bin/env bash'
  echo "# GENERATED for the teammate track from src/train/submit_arm.sh at commit $H: identical except that it submits"
  echo "# src/prm_track/run_arm_prm.sbatch. Same node excludes and the same CKW guard (D42)."
  tail -n +2 train/submit_arm.sh | sed -e 's#"\$(dirname "\$0")/run_arm.sbatch"#"$(dirname "$0")/run_arm_prm.sbatch"#'
} > prm_track/submit_prm.sh
chmod +x prm_track/run_arm_prm.sbatch prm_track/submit_prm.sh
grep -q 'python3 -m prm_track.main' prm_track/run_arm_prm.sbatch && grep -q 'run_arm_prm.sbatch"' prm_track/submit_prm.sh \
  && grep -q 'use_invalid_action_penalty=${IAP:-False}' prm_track/run_arm_prm.sbatch \
  && grep -q "CLIP_HIGH IAP IAP_COEF'.split()" prm_track/run_arm_prm.sbatch \
  && echo "regenerated from $H"
