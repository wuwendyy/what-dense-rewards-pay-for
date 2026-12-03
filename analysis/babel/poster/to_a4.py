"""Put the 48x36in poster on a single A4 sheet, for a handout or a desk check.

Renders the poster page at print resolution and places it, scaled to fit, on A4 landscape. The sheet is
1.41:1 against the poster's 4:3, so height binds and there is a margin left and right; the content is
centred rather than stretched, because stretching a chart changes what it says.

  python analysis/babel/poster/to_a4.py poster.pdf out_a4.pdf [--portrait]
"""
import asyncio, base64, io, pathlib, sys
import pypdfium2 as pdfium

A4 = (11.69, 8.27)          # inches, landscape


async def main():
    src, out = sys.argv[1], sys.argv[2]
    W, H = (A4[1], A4[0]) if "--portrait" in sys.argv else A4
    page = pdfium.PdfDocument(src)[0]
    pw, ph = page.get_size()                       # points
    dpi = 200                                      # enough for A4 at arm's length
    img = page.render(scale=dpi / 72.0).to_pil()
    buf = io.BytesIO(); img.save(buf, "PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    scale = min(W / (pw / 72.0), H / (ph / 72.0))
    iw, ih = (pw / 72.0) * scale, (ph / 72.0) * scale
    html = (f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
            f"html,body{{margin:0;width:{W}in;height:{H}in;display:flex;align-items:center;"
            f"justify-content:center;background:#fff}}"
            f"img{{width:{iw:.3f}in;height:{ih:.3f}in}}"
            f"@page{{size:{W}in {H}in;margin:0}}</style></head>"
            f"<body><img src='data:image/png;base64,{b64}'></body></html>")
    tmp = pathlib.Path(out).resolve().with_suffix(".a4.html"); tmp.write_text(html, encoding="utf-8")
    from playwright.async_api import async_playwright
    async with async_playwright() as pw_:
        b = await pw_.chromium.launch()
        pg = await b.new_page()
        await pg.goto(tmp.as_uri()); await pg.wait_for_timeout(1200)
        await pg.pdf(path=out, width=f"{W}in", height=f"{H}in", print_background=True,
                     margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await b.close()
    tmp.unlink(missing_ok=True)
    print(f"  {out}  A4 {'portrait' if '--portrait' in sys.argv else 'landscape'} "
          f"({W}x{H} in), poster placed at {iw:.2f}x{ih:.2f} in")

asyncio.run(main())
