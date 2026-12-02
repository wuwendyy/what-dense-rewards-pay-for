"""Re-export the two standalone charts from the poster, so they cannot drift from it.

The README described the recipe in prose and the files were produced by hand; the audit then caught them
sitting an hour behind Main.dc.html with a miscalibrated axis still in them. A figure made by hand is a
figure nobody can regenerate (D121), so this does it: extract the panel's <svg>, add xmlns, an explicit
width/height, a white backdrop sized to the viewBox and the poster's font stack.

  python analysis/babel/poster/figures/export.py          # writes both, then check them
  python analysis/babel/poster/check_overlap.py analysis/babel/poster/figures/fig_gate_scatter.svg
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "Main.dc.html")
FONTS = "'Source Sans 3','Noto Sans SC',system-ui,sans-serif"
WANT = [("fig_gate_scatter.svg", "0 0 980 560", 'Agreement is a gate, not a dial'),
        ("fig_endpoint_forest.svg", "0 0 950 390", 'Our own coupling does not beat the best baseline')]


def main():
    src = open(SRC, encoding="utf-8").read()
    wrote = 0
    for name, vb, belongs in WANT:
        m = re.search(rf'<svg viewBox="{re.escape(vb)}".*?</svg>', src, re.S)
        if not m:
            print(f"  {name}: no <svg> with viewBox {vb!r} in the poster — panel renamed or re-cut?")
            continue
        body = m.group(0)
        w, h = vb.split()[2:]
        body = re.sub(r'^<svg [^>]*>', "", body)
        body = re.sub(r'</svg>$', "", body)
        out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}" '
               f'font-family="{FONTS}" role="img">\n'
               f'  <title>{belongs}</title>\n'
               f'  <rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>\n'
               f'{body}\n</svg>\n')
        open(os.path.join(HERE, name), "w", encoding="utf-8").write(out)
        print(f"  wrote {name}  ({vb}, {len(out)} chars)")
        wrote += 1
    if wrote != len(WANT):
        sys.exit("not every figure was exported; fix the lookup rather than shipping a stale file")


if __name__ == "__main__":
    main()
