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
# Anchored on the panel heading, not on viewBox dimensions: the geometry is a moving
# target (it changed three times on 2026-12-02 alone) and a stale dimension here made
# the script fail closed every time a chart was resized. Same lesson as the audit's
# label anchoring (D96): anchor to the name, read the value.
# Anchored on the SECTION NUMBER ALONE. '3 · Trap 1' was renamed twice in one evening; '3 · ' never
# moved. Anchor on the part that is an identifier, not on the part that is prose: headings get rewritten (2026-12-03, the whole
# poster was reworded away from an AI-sounding register) and every rewrite broke this lookup. The
# numbered kicker is the stable name of a panel.
WANT = [("fig_gate_scatter.svg", '3 \u00b7 Result \u00b7 a measurement'),
        ("fig_endpoint_forest.svg", '3 \u00b7 Result \u00b7 confirmation')]


def main():
    src = open(SRC, encoding="utf-8").read()
    wrote = 0
    for name, belongs in WANT:
        h = src.find(belongs)
        if h < 0:
            print(f"  {name}: no panel headed {belongs!r} in the poster — heading reworded?")
            continue
        m = re.search(r'<svg viewBox="0 0 \d+ \d+".*?</svg>', src[h:], re.S)
        if not m:
            print(f"  {name}: the panel headed {belongs!r} holds no <svg>")
            continue
        vb = re.search(r'viewBox="([^"]+)"', m.group(0)).group(1)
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
