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


FLOOR = 36.0    # px rendered, about 27pt. Raised from 29 on 2026-12-03 when the poster's own
                # floor moved: a checker left at the old number quietly certifies the old standard.
MIN_CLEAR = 8.0 # viewBox units; a fix that lands at 1 unit of clearance must not pass as "no overlap"

# Every spelling the scans below must match. Asserted on every run, because the font-size scan that
# reported a false zero (D125) did so by requiring the space after the colon, and the check that was
# meant to catch it used the same pattern. A pattern narrowing is now a startup failure, not a silent
# zero. This file mixes both spellings of five of six properties, so this is not hypothetical.
FONT_SPELLINGS = ['font-size: 24px', 'font-size:24px', 'font-size="24"', "font-size='24'",
                  'font-size : 24px', 'font-size:24.5px']
FONT_RE = re.compile(r"""font-size\s*[:=]\s*["']?\s*([\d.]+)\s*(?:px)?""")


def selftest():
    """Fail loudly if a pattern has narrowed past the spellings it is supposed to cover."""
    bad = [t for t in FONT_SPELLINGS if not FONT_RE.search(t)]
    if bad:
        sys.exit(f"SELFTEST FAILED: FONT_RE no longer matches {bad} — fix the pattern, "
                 f"do not trust any count it produces")


def scale_of(open_tag, vh):
    """Derive the rendered scale from the markup. Never accept it as an argument: the 28px-label-rendering-
    at-28.7px miss happened because the assumed factor and the applied factor were the same wrong number.
    width is 100% here, so with preserveAspectRatio=meet the fixed height binds whenever the panel is
    wider than vh*aspect, which is the case for every panel on this poster."""
    h = (re.search(r"height:\s*(\d+(?:\.\d+)?)px", open_tag)
         or re.search(r'\bheight="(\d+(?:\.\d+)?)(?:px)?"', open_tag))
    return (float(h.group(1)) / vh, float(h.group(1))) if h else (None, None)


def ink_bounds(body):
    xs = [float(v) for v in re.findall(r'(?:\bx|x1|x2|cx)="(-?[\d.]+)"', body)]
    ws = [(float(m.group(1)), float(m.group(2)))
          for m in re.finditer(r'x="(-?[\d.]+)"[^>]*?width="([\d.]+)"', body)]
    xs += [x + w for x, w in ws]
    return (min(xs), max(xs)) if xs else (None, None)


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



def frame_x(body, vw=None):
    """The widest horizontal rule or track in a chart: its drawn frame.

    Inside the viewBox and inside the axis are different things, and this script only understood the
    first. On 2026-12-02 the control interval in the endpoint chart reached +12.13 while the x axis was
    drawn to +11.82, so the line ran 22 units past the end of its own scale - nothing clipped, nothing
    overlapping, and a reader sees a mark continuing past where the scale stops. It only became visible
    when that line was darkened from a 2.38:1 gray into a dash (D132). Marks are checked against this
    frame; labels are not, because a value label sitting just past a bar end is the normal thing.
    """
    best = None
    for m in re.finditer(r'<line x1="(-?[\d.]+)" y1="(-?[\d.]+)" x2="(-?[\d.]+)" y2="(-?[\d.]+)"', body):
        x1, y1, x2, y2 = (float(v) for v in m.groups())
        if abs(y1 - y2) < 1.5 and (best is None or abs(x2 - x1) > best[1] - best[0]):
            best = (min(x1, x2), max(x1, x2))
    for m in re.finditer(r'<rect x="(-?[\d.]+)"[^>]*?width="([\d.]+)"[^>]*>', body):
        x, w = float(m.group(1)), float(m.group(2))
        # A backdrop spanning the whole viewBox is not a frame. The standalone exports add exactly that,
        # and it silently made this check unable to fire on them - the sixth time on this poster that a
        # check reported clean because it could not run (D89, D125, D129, D130, D131).
        if vw is not None and w >= vw - 2:
            continue
        if re.search(r'fill="#(?:fff|ffffff|FFF|FFFFFF)"', m.group(0)):
            continue
        if best is None or w > best[1] - best[0]:
            best = (x, x + w)
    return best


def marks_x(body):
    for m in re.finditer(r'<line x1="(-?[\d.]+)" y1="(-?[\d.]+)" x2="(-?[\d.]+)" y2="(-?[\d.]+)"', body):
        x1, y1, x2, y2 = (float(v) for v in m.groups())
        if abs(y1 - y2) < 1.5:
            yield min(x1, x2), max(x1, x2), "interval"
    for m in re.finditer(r'<circle cx="(-?[\d.]+)"[^>]*?r="([\d.]+)"', body):
        # Centre, not centre +- r: the end points of a scatter legitimately straddle the axis end,
        # and flagging those buries the real case - a mark whose VALUE is off the scale.
        c = float(m.group(1))
        yield c, c, "point"


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "Main.dc.html")
    selftest()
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
    poster_ctx = not path.lower().endswith(".svg")
    opens = re.findall(r'<svg\b[^>]*?viewBox="[^"]+"[^>]*>', src, re.S)
    for n, (vb, body) in enumerate(svgs, 1):
        mx, my, vw, vh = (float(v) for v in vb.split())
        # Viewport facts, derived here rather than assumed. The three worst defects this poster had -
        # a 1.81x page overflow, charts filling 31% of their panel, and 28px labels rendering at 28.7px -
        # were all invisible to a checker that worked only in viewBox units, and all three were
        # derivable from this markup (D122, D124, D125).
        sc, hpx = scale_of(opens[n - 1] if n <= len(opens) else "", vh)
        if not sc and poster_ctx:
            problems += 1
            print(f"  svg{n}: no rendered height in the <svg> tag, so the type-size and ink checks "
                  f"COULD NOT RUN — do not read the summary below as covering them")
        if sc:
            sizes = sorted({round(float(v) * sc, 1) for v in FONT_RE.findall(body)})
            i0, i1 = ink_bounds(body)
            print(f"  svg{n}: viewBox {vw:.0f}x{vh:.0f} at height {hpx}px -> scale {sc:.3f}, "
                  f"renders {vw * sc:.0f}px wide, type {sizes}, "
                  f"ink {i1 / vw:.0%} of the width" if i1 else "")
            # The floor is a 48x36in-poster-at-two-metres rule. A standalone .svg is a reusable figure
            # placed at whatever size its document chooses, so applying it there would cry wolf on every
            # run - and a check that always fails is as useless as one that never can.
            under = [z for z in sizes if z < FLOOR] if poster_ctx else []
            if under:
                problems += 1
                print(f"  svg{n}: type renders below the {FLOOR:.0f}px floor: {under}")
            elif not poster_ctx:
                print(f"  svg{n}: standalone figure — the {FLOOR:.0f}px floor is not applied; "
                      f"its type is {sizes} at 1:1, scaled by whatever places it")
        bs = boxes(body)
        tightest = (1e9, "", "")
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                a, b = bs[i], bs[j]
                ox = min(a[2], b[2]) - max(a[0], b[0])
                oy = min(a[3], b[3]) - max(a[1], b[1])
                if ox > MIN_X and oy > MIN_Y:
                    problems += 1
                    print(f"  svg{n}: labels overlap {ox:.0f}x{oy:.0f}px — {a[4]!r} / {b[4]!r}")
                clear = max(-ox, -oy)          # positive when they do not touch
                if 0 <= clear < tightest[0]:
                    tightest = (clear, a[4], b[4])
        for t in bs:
            for sx0, sy0, sx1, sy1, kind in shapes(body):
                ox = min(t[2], sx1) - max(t[0], sx0)
                oy = min(t[3], sy1) - max(t[1], sy0)
                # A vertical rule is only stroke-width wide, so a label lying across it overlaps by 2-3px
                # and slipped under MIN_X. On 2026-12-03 an axis ran straight through a row label and the
                # checker stayed quiet; the PDF showed it at once. A thin mark is crossed, not overlapped.
                thin = (sx1 - sx0) < 12 or (sy1 - sy0) < 12
                hit = (ox > 1 and oy > 1) if thin else (ox > MIN_X and oy > MIN_Y)
                if hit:
                    problems += 1
                    print(f"  svg{n}: text crosses a {kind} by {ox:.0f}x{oy:.0f}px — {t[4]!r}")
        for b in bs:
            if b[0] < mx - 2 or b[2] > mx + vw + 2 or b[1] < my - 2 or b[3] > my + vh + 2:
                problems += 1
                print(f"  svg{n}: label outside the viewBox — {b[4]!r}")
        fr = frame_x(body, vw)
        if fr:
            out = [(a, b, k) for a, b, k in marks_x(body)
                   if a < fr[0] - 2 or b > fr[1] + 2]
            for a, b, k in out:
                problems += 1
                print(f"  svg{n}: a {k} runs from {a:.0f} to {b:.0f}, past the drawn frame "
                      f"{fr[0]:.0f}..{fr[1]:.0f} — inside the viewBox but outside its own scale")
        if tightest[1]:
            # Printed on every run, pass or fail: "no overlap" told us nothing about whether a fix landed
            # at 1 unit of clearance or 40, so a measurement replaces the boolean.
            print(f"  svg{n}: tightest pair clears by {tightest[0]:.1f} units — "
                  f"{tightest[1]!r} / {tightest[2]!r}")
            if tightest[0] < MIN_CLEAR:
                problems += 1
                print(f"  svg{n}: that is under the {MIN_CLEAR:.0f}-unit clearance floor")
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
