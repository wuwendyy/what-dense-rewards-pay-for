"""Find colliding or clipped labels in the poster's inline charts.

A 48x36in poster is viewed as a thumbnail while it is being made and at full size only once it is printed,
so a collision is exactly the kind of defect that survives every review. This parses each <svg>, estimates
a text box from x/y/font-size/text-anchor and the string, and reports pairwise overlaps and anything outside
the viewBox. It caught two real ones on the first run: "bounded potential" over "reward shaping" by 116px,
and the placebo label sitting on top of its own interval line and its value.

Estimate, not a renderer: CW is an average advance width, rotated labels are skipped, and a few px of
overlap between a value and a bar end is normal. Treat a hit as "look at this", not as proof.

  python analysis/babel/poster/check_overlap.py [Main.dc.html]
"""
from __future__ import annotations

import os
import re
import sys

CW = 0.545      # mean advance width / font-size, Noto Sans SC + IBM Plex at these sizes
MIN_X, MIN_Y = 6.0, 5.0


def boxes(body):
    out = []
    for m in re.finditer(r"<text ([^>]*)>(.*?)</text>", body, re.S):
        attrs, txt = m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip()
        def g(k, d=None):
            hit = re.search(rf'{k}="([^"]*)"', attrs)
            return hit.group(1) if hit else d
        if g("transform"):
            continue
        try:
            x, y, fs = float(g("x", 0)), float(g("y", 0)), float(g("font-size", 16))
        except (TypeError, ValueError):
            continue
        w = len(txt) * CW * fs
        anchor = g("text-anchor", "start")
        x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
        out.append((x0, y - 0.75 * fs, x0 + w, y + 0.25 * fs, txt[:40]))
    return out


def shapes(body):
    """Bounding boxes of the marks text can collide with.

    The first version of this script compared text against text and against the viewBox only. It therefore
    reported "no overlap" while a grey dot sat on top of a row label and an interval line struck through a
    value - three real collisions in one chart. A checker that cannot see the marks is not checking the
    picture. Stroke width is included because a 7px interval line covers 7px, not a hairline.
    """
    out = []
    for m in re.finditer(r"<line ([^>]*)>", body):
        a = m.group(1)
        g = lambda k, d=0.0: float((re.search(rf'{k}="(-?[\d.]+)"', a) or [None, d])[1]
                                  if re.search(rf'{k}="(-?[\d.]+)"', a) else d)
        w = g("stroke-width", 1.0) / 2 + 1
        x1, y1, x2, y2 = g("x1"), g("y1"), g("x2"), g("y2")
        out.append((min(x1, x2) - w, min(y1, y2) - w, max(x1, x2) + w, max(y1, y2) + w, "line"))
    for m in re.finditer(r"<circle ([^>]*)>", body):
        a = m.group(1)
        g = lambda k, d=0.0: float((re.search(rf'{k}="(-?[\d.]+)"', a) or [None, d])[1]
                                  if re.search(rf'{k}="(-?[\d.]+)"', a) else d)
        cx, cy, r = g("cx"), g("cy"), g("r", 1.0) + g("stroke-width", 0.0) / 2
        out.append((cx - r, cy - r, cx + r, cy + r, "mark"))
    return out


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "Main.dc.html")
    src = open(path, encoding="utf-8").read()
    # Match viewBox ANYWHERE in the opening tag. Requiring it first silently found zero charts the moment a
    # standalone export put xmlns and width before it - and the script then printed "no overlap", which is
    # a check disabled by an attribute order (the D113 pattern again, third time).
    svgs = [(m.group(2), m.group(0)) for m in
            re.finditer(r'(<svg\b[^>]*?viewBox="([^"]+)"[^>]*>)(.*?)</svg>', src, re.S)]
    svgs = [(vb, body) for vb, body in
            ((m.group(2), m.group(3)) for m in
             re.finditer(r'(<svg\b[^>]*?viewBox="([^"]+)"[^>]*>)(.*?)</svg>', src, re.S))]
    problems = 0
    for n, (vb, body) in enumerate(svgs, 1):
        mx, my, vw, vh = (float(v) for v in vb.split())
        bs = boxes(body)
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                a, b = bs[i], bs[j]
                ox = min(a[2], b[2]) - max(a[0], b[0])
                oy = min(a[3], b[3]) - max(a[1], b[1])
                if ox > MIN_X and oy > MIN_Y:
                    problems += 1
                    print(f"  svg{n}: labels overlap {ox:.0f}x{oy:.0f}px — {a[4]!r} / {b[4]!r}")
        for t in bs:
            for sx0, sy0, sx1, sy1, kind in shapes(body):
                ox = min(t[2], sx1) - max(t[0], sx0)
                oy = min(t[3], sy1) - max(t[1], sy0)
                if ox > MIN_X and oy > MIN_Y:
                    problems += 1
                    print(f"  svg{n}: text sits on a {kind} by {ox:.0f}x{oy:.0f}px — {t[4]!r}")
        for b in bs:
            if b[0] < mx - 2 or b[2] > mx + vw + 2 or b[1] < my - 2 or b[3] > my + vh + 2:
                problems += 1
                print(f"  svg{n}: label outside the viewBox — {b[4]!r}")
        for m in re.finditer(r'<rect x="(-?[\d.]+)" y="(-?[\d.]+)" width="([\d.]+)" height="([\d.]+)"', body):
            x, y, w, h = (float(v) for v in m.groups())
            if x < mx - 2 or x + w > mx + vw + 2 or y < my - 2 or y + h > my + vh + 2:
                problems += 1
                print(f"  svg{n}: rect outside the viewBox — ({x:.0f},{y:.0f},{w:.0f},{h:.0f})")
    if not svgs:
        print(f"NO CHARTS FOUND in {path} — either it has none, or this script's svg matching has gone "
              f"stale; do not read the absence of complaints as a pass")
        sys.exit(1)
    print(f"{len(svgs)} chart(s); " + (f"{problems} thing(s) to look at" if problems else "no overlap, nothing clipped"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
