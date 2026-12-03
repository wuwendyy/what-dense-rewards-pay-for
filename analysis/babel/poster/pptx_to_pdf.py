"""Render a one-slide poster .pptx to PDF by drawing its shapes as HTML, then printing with chromium.

Why this exists: this machine has no LibreOffice or any other pptx renderer (conda-forge carries none for
this platform, D129), so a deck built here could not be turned into a PDF or even looked at. That left the
teammate's v4 layout - which is better than mine - unusable from this side. python-pptx gives every shape's
position, size, text runs, fill and picture bytes, which is enough to lay the slide out in absolute-
positioned HTML at 96 px/in and print it at the real 48x36in.

  python analysis/babel/poster/pptx_to_pdf.py in.pptx out.pdf
"""
import asyncio, base64, html, pathlib, sys
from pptx import Presentation
from pptx.util import Emu

PX = 914400 / 96.0          # EMU per CSS px


def hexof(c, default=None):
    try:
        if c and c.type is not None and c.rgb is not None:
            return "#%02X%02X%02X" % (c.rgb[0], c.rgb[1], c.rgb[2])
    except Exception:
        pass
    return default


def runs_html(tf):
    out = []
    for para in tf.paragraphs:
        al = {1: "center", 2: "right"}.get(para.alignment and para.alignment.value, "left")
        bits = []
        for r in para.runs:
            f = r.font
            st = [f"font-size:{f.size.pt if f.size else 18:.1f}pt"]
            if f.bold: st.append("font-weight:700")
            if f.italic: st.append("font-style:italic")
            col = hexof(f.color)
            if col: st.append(f"color:{col}")
            if f.name: st.append(f"font-family:'{f.name}',sans-serif")
            bits.append(f"<span style=\"{';'.join(st)}\">{html.escape(r.text)}</span>")
        out.append(f"<div style=\"text-align:{al}\">{''.join(bits) or '&nbsp;'}</div>")
    return "".join(out)


def build(pptx_path):
    pres = Presentation(pptx_path)
    W, H = pres.slide_width / PX, pres.slide_height / PX
    parts = []
    for sh in pres.slides[0].shapes:
        try:
            x, y, w, h = sh.left / PX, sh.top / PX, sh.width / PX, sh.height / PX
        except Exception:
            continue
        base = f"position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px"
        if sh.shape_type == 13:                                     # picture
            b = base64.b64encode(sh.image.blob).decode()
            parts.append(f'<img style="{base};object-fit:fill" src="data:{sh.image.content_type};base64,{b}">')
            continue
        st = [base]
        try:
            if sh.fill.type is not None and sh.fill.type == 1:
                f = hexof(sh.fill.fore_color)
                if f: st.append(f"background:{f}")
        except Exception:
            pass
        try:
            lc = hexof(sh.line.color)
            lw = sh.line.width.pt if sh.line.width else None
            if lc and lw: st.append(f"border:{lw:.1f}pt solid {lc}")
        except Exception:
            pass
        name = (sh.name or "").lower()
        if "round" in name or "rounded" in str(getattr(sh, "shape_type", "")).lower():
            st.append("border-radius:10px")
        inner = ""
        if sh.has_text_frame and sh.text_frame.text.strip():
            va = {0: "flex-start", 1: "center", 2: "flex-end"}.get(
                sh.text_frame.vertical_anchor and sh.text_frame.vertical_anchor.value, "flex-start")
            st.append(f"display:flex;flex-direction:column;justify-content:{va};overflow:hidden")
            inner = runs_html(sh.text_frame)
        parts.append(f'<div style="{";".join(st)}">{inner}</div>')
    return W, H, ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
                  "<style>html,body{margin:0;background:#fff}"
                  "*{box-sizing:border-box;font-family:'Open Sans','Noto Sans',system-ui,sans-serif;line-height:1.15}"
                  f"#s{{position:relative;width:{W:.0f}px;height:{H:.0f}px;overflow:hidden;background:#fff}}"
                  f"@page{{size:{W/96:.2f}in {H/96:.2f}in;margin:0}}</style></head>"
                  f"<body><div id='s'>{''.join(parts)}</div></body></html>")


async def main():
    src, out = sys.argv[1], sys.argv[2]
    W, H, page = build(src)
    tmp = pathlib.Path(out).with_suffix(".render.html")
    tmp.write_text(page, encoding="utf-8")
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": int(W), "height": int(H)})
        await pg.goto(tmp.as_uri()); await pg.wait_for_timeout(1500)
        await pg.pdf(path=out, width=f"{W/96:.2f}in", height=f"{H/96:.2f}in", print_background=True,
                     margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await b.close()
    print(f"  {out}  ({W/96:.0f}x{H/96:.0f} in)")

asyncio.run(main())
