#!/usr/bin/env bash
# Stage 2 per PREREG_v1 §3: 1.5B, 50 steps, seeds 1-3. Fixed arms + Stage 1 selection
# (read from results/babel/stage1/summary.json; run `python -m analysis.stage1` first).
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 VAL_BEFORE=False TIME=3-00:00:00
SEEDS=${SEEDS:-"1 2 3"}
declare -A SPEC=(  # key -> "EST COUPLING CKW ADV GIGPO_W"
  [01_C0]="E1 C0 - grpo 1" [02_E1C1]="E1 C1 beta=0.25 grpo 1" [03_E1shufC1]="E1~shuffle C1 beta=0.25 grpo 1"
  [04_E3C1]="E3 C1 beta=0.25 grpo 1" [05_E3shufC1]="E3~shuffle C1 beta=0.25 grpo 1"
  [06_E3C2]="E3 C2 eta=0.25 grpo 1" [07_E3C8]="E3 C8 eta=0.25,beta_mixed=0.1 grpo 1" [08_E2C1]="E2 C1 beta=0.25 grpo 1"
  [09_E3C5c05]="E3 C5 c=0.5 grpo 1" [10_E3C5c025]="E3 C5 c=0.25 grpo 1"
  [11_E3C6l025]="E3 C6 lam=0.25 grpo 1" [12_E3C6l01]="E3 C6 lam=0.1 grpo 1"
  [13_GiGPOw1]="E1 native - gigpo 1.0" [14_GiGPOw05]="E1 native - gigpo 0.5" )
KEYS=$(python3 -c "
import json; s=json.load(open('../../results/babel/stage1/summary.json'))['selection']
ks=['01_C0','02_E1C1','04_E3C1','05_E3shufC1']+[v for v in s['baselines'].values()]
pf=[k for k,_ in s['pf_ranked'] if k!='04_E3C1']
ks+=pf[:2] if s['tie_rule_three_pf'] else pf[:1]
print(' '.join(dict.fromkeys(ks)))")
# Secondary arms (D13): Stage-1-killed arms kept as labelled non-primary comparators; not in the Holm family.
KEYS="$KEYS ${SECONDARY-02_E1C1 13_GiGPOw1}"; KEYS=$(echo $KEYS | tr ' ' '\n' | awk '!s[$0]++' | tr '\n' ' ')
echo "Stage 2 arms: $KEYS"
for seed in $SEEDS; do for k in $KEYS; do
  [ -n "${ONLY:-}" ] && ! [[ " $ONLY " == *" $k "* ]] && continue
  read -r EST COUP CKW ADV GW <<< "${SPEC[$k]}"; [ "$CKW" = "-" ] && CKW=""
  CKW="$CKW" ADV=$ADV GIGPO_W=$GW ./submit_arm.sh "s2_${k}_s$seed" $M "$EST" "$COUP" $seed 50 2 ${S2_SBATCH:-}
done; done
