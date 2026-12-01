#!/usr/bin/env bash
# Idempotent fixes to the verl-agent clone (pinned at 20bd331) that the teammate track needs. Never touches FluxPO
# main-line files. Run once after src/env/install_babel.sh:  bash src/prm_track/fix_verl_agent.sh
#
# 1. verl/workers/critic/dp_critic.py:81 at 20bd331 is a broken line wrap:
#        position_ids_rmpad =
#        index_first_axis(rearrange(position_ids, "c b s ... -> (b s) c ..."), indices).transpose(0, 1).unsqueeze(1)
#    which is a SyntaxError, so the critic module cannot be imported and every adv_estimator=gae run dies in
#    critic_init_model (DECISIONS P7). The main line never builds a critic, so it never hit this. The fix joins the
#    two lines: the expression is unchanged, and it lies on the mrope (3-D position_ids) branch a text model never
#    takes anyway.
set -euo pipefail
VA=${VERL_AGENT:-/data/user_data/$USER/fluxpo_work/verl-agent}
F=$VA/verl/workers/critic/dp_critic.py
PY=${PY:-/data/user_data/$USER/miniconda3/envs/fluxpo/bin/python}
if grep -qE '^\s*position_ids_rmpad =\s*$' "$F"; then
  cp -n "$F" "$F.orig"
  "$PY" - "$F" <<'PY'
import re, sys
p = sys.argv[1]
s = open(p).read()
s2, n = re.subn(r"(position_ids_rmpad =)[ \t]*\n[ \t]*(index_first_axis\()", r"\1 \2", s, count=1)
assert n == 1, "pattern not found"
open(p, "w").write(s2)
PY
  echo "fixed: $F"
else
  echo "already fixed: $F"
fi
"$PY" -m py_compile "$F" && echo "compiles: $F"
