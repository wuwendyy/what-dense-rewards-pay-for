#!/usr/bin/env bash
# Export an HTML figure in this folder to a vector PDF (for the paper) and a PNG preview, sizing the page to the
# content: export_html.sh <name>   (reads <name>.html, writes <name>.pdf and <name>.png). Width is fixed at 910 px.
set -euo pipefail
cd "$(dirname "$0")"
N=$1; CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TMP=$(mktemp -d)
# measure the content height with an unconstrained page
sed -E 's/height: [0-9]+px; background/height: auto; background/; s/size: 910px [0-9]+px/size: 910px 2000px/' "$N.html" > "$TMP/m.html"
echo '<script>window.addEventListener("load",()=>{let b=0;for(const e of document.body.querySelectorAll("*")){const r=e.getBoundingClientRect();if(r.height>0)b=Math.max(b,r.bottom)}document.title="H="+Math.ceil(b+6)})</script>' >> "$TMP/m.html"
H=$("$CHROME" --headless=new --disable-gpu --dump-dom "file://$TMP/m.html" 2>/dev/null | grep -o "<title>H=[0-9]*" | grep -o "[0-9]*$")
sed -E -i '' "s/size: 910px [0-9]+px/size: 910px ${H}px/; s/(html, body \{ width: 910px; height: )[0-9]+px/\1${H}px/" "$N.html"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="$PWD/$N.pdf" "file://$PWD/$N.html" 2>/dev/null
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=3 --window-size=910,$H \
  --screenshot="$PWD/$N.png" "file://$PWD/$N.html" 2>/dev/null
rm -rf "$TMP"; echo "wrote $N.pdf and $N.png (height $H px)"
