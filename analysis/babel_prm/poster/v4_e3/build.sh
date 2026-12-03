#!/usr/bin/env bash
# Rebuild poster v4_e3:  PPTXGENJS_NODE_PATH=... PPTX_SKILL=... bash analysis/babel_prm/poster/v4_e3/build.sh
# Needs Open Sans installed (OpenSans-*.ttf in ~/Library/Fonts) for the chart images and for PowerPoint's PDF export.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../../.." && pwd)
: "${PPTXGENJS_NODE_PATH:?}"; : "${PPTX_SKILL:?}"
cd "$ROOT"
python3 "$HERE/extract_data.py" >/dev/null
python3 "$HERE/make_figure_pngs.py" >/dev/null 2>&1
NODE_PATH="$PPTXGENJS_NODE_PATH" node "$HERE/build_poster.js" "$HERE/FluxPO_poster_v4_e3_raw.pptx" "$PPTX_SKILL/scripts/apply_theme.js"
python3 "$HERE/postprocess.py" "$HERE/FluxPO_poster_v4_e3_raw.pptx" "$HERE/errbars_v4.json" "$HERE/FluxPO_poster_v4_e3.pptx"
rm -f "$HERE/FluxPO_poster_v4_e3_raw.pptx" "$HERE/errbars_v4.json"
python3 "$PPTX_SKILL/scripts/office/validate.py" "$HERE/FluxPO_poster_v4_e3.pptx" | tail -1
