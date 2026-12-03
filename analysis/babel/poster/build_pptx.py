"""Build a 48x36in .pptx of the poster, so it can be opened and edited in Google Slides.

The layout is not re-authored: it is read out of the rendered poster in the browser (4608px = 48in,
exactly 96 px/in) so the deck and the artifact stay one layout rather than two that drift apart.
Charts come in as PNGs from export_png.py.
"""
import asyncio, json, pathlib, subprocess, sys
from playwright.async_api import async_playwright
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

HERE = pathlib.Path(__file__).parent
PX = 96.0
CHARTS = {"2 \u00b7 Approach \u00b7 the test": "chart1_experiment.png",
          "3 \u00b7 Result \u00b7 a measurement": "chart2_gate.png",
          "Our own coupling does not beat": "chart3_endpoint.png"}

JS = """() => {
  const art = document.getElementById('art'); const out = [];
  const hex = c => { const m = c.match(/\\d+/g); return m ? ((+m[0])<<16|(+m[1])<<8|(+m[2])).toString(16).padStart(6,'0') : null; };
  const walk = (el, depth) => {
    for (const c of el.children) {
      const r = c.getBoundingClientRect(); const st = getComputedStyle(c);
      if (c.tagName === 'SVG' || c.tagName === 'svg') { out.push({k:'svg', x:r.left, y:r.top, w:r.width, h:r.height}); continue; }
      const own = [...c.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ').trim();
      const leaf = c.children.length === 0 || (own && c.querySelectorAll('div,p,h1,h2,svg').length === 0);
      if (leaf && c.textContent.trim()) {
        out.push({k:'text', x:r.left, y:r.top, w:r.width, h:r.height, t:c.textContent.trim(),
                  fs:parseFloat(st.fontSize), fw:st.fontWeight, col:hex(st.color),
                  fam:st.fontFamily, align:st.textAlign, ls:parseFloat(st.letterSpacing)||0});
      } else {
        const bg = hex(st.backgroundColor), bc = hex(st.borderTopColor), bw = parseFloat(st.borderTopWidth)||0;
        const vis = (st.backgroundColor !== 'rgba(0, 0, 0, 0)' && bg !== null) || bw > 0;
        if (vis && r.width > 60 && r.height > 60) out.push({k:'box', x:r.left, y:r.top, w:r.width, h:r.height, bg, bc, bw});
        walk(c, depth+1);
      }
    }
  };
  walk(art, 0); return out;
}"""

async def grab():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 4608, "height": 3456})
        await pg.goto((HERE / "_shot.html").as_uri()); await pg.wait_for_timeout(2000)
        items = await pg.evaluate(JS)
        await b.close()
    return items

def build(items):
    prs = Presentation(); prs.slide_width = Inches(48); prs.slide_height = Inches(36)
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    nb = nt = ni = 0
    for it in sorted(items, key=lambda d: (0 if d["k"] == "box" else 1, d["y"])):
        X, Y, W, H = (Emu(int(it[k] / PX * 914400)) for k in ("x", "y", "w", "h"))
        if it["k"] == "box":
            from pptx.enum.shapes import MSO_SHAPE
            sh = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, X, Y, W, H)
            if it["bg"] and it["bg"] != "ffffff":
                sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(it["bg"].upper())
            else: sh.fill.background()
            if it["bw"] and it["bc"]:
                sh.line.color.rgb = RGBColor.from_string(it["bc"].upper()); sh.line.width = Pt(it["bw"] * 0.75)
            else: sh.line.fill.background()
            sh.shadow.inherit = False; nb += 1
        elif it["k"] == "svg":
            for key, png in CHARTS.items():
                pass
            ni += 1
        else:
            # The browser sized these boxes to the exact advance width of the web fonts. PowerPoint
            # substitutes Arial and Georgia, which are wider, so ~27 of 63 boxes would re-wrap and
            # overflow. A run the browser laid out on ONE line keeps that line here: word_wrap off, so
            # it extends rather than breaks. A run that was already wrapped gets 15% more width to
            # absorb the metric difference.
            one_line = it["h"] <= it["fs"] * 1.6
            WW = W if one_line else Emu(int(it["w"] * 1.15 / PX * 914400))
            tb = sl.shapes.add_textbox(X, Y, WW, Emu(int(it["h"] / PX * 914400)))
            tf = tb.text_frame; tf.word_wrap = not one_line
            try:
                from pptx.enum.text import MSO_AUTO_SIZE
                tf.auto_size = MSO_AUTO_SIZE.NONE
            except Exception:
                pass
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            p = tf.paragraphs[0]; p.alignment = {"center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}.get(it["align"], PP_ALIGN.LEFT)
            r = p.add_run(); r.text = it["t"]
            r.font.size = Pt(it["fs"] * 0.75)          # px -> pt at 96 dpi
            r.font.bold = it["fw"] in ("700", "bold", "600")
            if it["col"]: r.font.color.rgb = RGBColor.from_string(it["col"].upper())
            fam = it["fam"].split(",")[0].strip("'\" ")
            r.font.name = "Georgia" if "Serif" in fam or "Georgia" in fam else "Arial"
            nt += 1
    return prs, nb, nt

async def main():
    if not (HERE / "_shot.html").exists():
        subprocess.run([sys.executable, str(HERE / "shoot.py")], check=True, capture_output=True)
    items = await grab()
    svgs = [i for i in items if i["k"] == "svg"]
    # The count is read from the PNGs the exporter produced, not hardcoded: a fourth chart was added on
    # 2026-12-03 and a literal 3 here stopped the build rather than adapting (which was the right failure,
    # but the number should not have been written twice).
    pngs = sorted(HERE.glob("chart*.png"))
    if len(svgs) != len(pngs):
        raise SystemExit(f"the poster renders {len(svgs)} charts but {len(pngs)} chart PNGs exist — "
                         f"run export_png.py; do not ship a deck that silently lost one")
    prs, nb, nt = build(items)
    sl = prs.slides[0]
    for it, p in zip(sorted(svgs, key=lambda d: d["y"]), pngs):
        png = p.name
        if not p.exists():
            raise SystemExit(f"{png} missing — run export_png.py first")
        sl.shapes.add_picture(str(p), Emu(int(it["x"] / PX * 914400)), Emu(int(it["y"] / PX * 914400)),
                              Emu(int(it["w"] / PX * 914400)), Emu(int(it["h"] / PX * 914400)))
    out = HERE / "FluxPO_poster_48x36.pptx"
    prs.save(str(out))
    print(f"  {out}  —  48x36in, {nb} panels, {nt} text boxes, {len(pngs)} charts")

asyncio.run(main())
