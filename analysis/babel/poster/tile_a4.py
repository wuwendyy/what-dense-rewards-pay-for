"""Split a 48x36in poster across A4 sheets, to print on an ordinary printer and tape together.

  python analysis/babel/poster/tile_a4.py poster.pdf out.pdf [cols] [rows]

Default 2x3 (six A4 landscape sheets). Each sheet carries a small overlap and a corner label so the
pieces can be matched without guessing. The poster is never stretched: the grid is chosen to the
poster's own aspect and any slack becomes margin.
"""
import asyncio, base64, io, pathlib, sys
import pypdfium2 as pdfium

A4W, A4H = 11.69, 8.27          # inches, landscape
OVERLAP = 0.22                  # inches of bleed shared by neighbours, for taping


async def main():
    src, out = sys.argv[1], sys.argv[2]
    # Full size by default: the taped-up sheets measure the poster's own 48x36in, which is the point of
    # tiling at all. The grid follows from how much of the poster one A4 can hold at 100%.
    MARGIN = 0.30                                   # printer dead zone per edge
    page = pdfium.PdfDocument(src)[0]
    PWI, PHI = (v / 72.0 for v in page.get_size())
    usable_w, usable_h = A4W - 2 * MARGIN - OVERLAP, A4H - 2 * MARGIN - OVERLAP
    cols = int(sys.argv[3]) if len(sys.argv) > 3 else -(-int(PWI * 100) // int(usable_w * 100))
    rows = int(sys.argv[4]) if len(sys.argv) > 4 else -(-int(PHI * 100) // int(usable_h * 100))
    pw, ph = PWI, PHI
    big = page.render(scale=150 / 72.0).to_pil()        # 150 dpi source for the crops
    PX = big.width / pw
    # one tile of the poster, in inches, before overlap
    tw, th = pw / cols, ph / rows
    scale = 1.0 if len(sys.argv) <= 5 else float(sys.argv[5])   # 1.0 = taped sheets are the real poster
    sheets = []
    for r in range(rows):
        for c in range(cols):
            x0 = max(0, (c * tw - OVERLAP)) * PX
            y0 = max(0, (r * th - OVERLAP)) * PX
            x1 = min(pw, (c + 1) * tw + OVERLAP) * PX
            y1 = min(ph, (r + 1) * th + OVERLAP) * PX
            im = big.crop((int(x0), int(y0), int(x1), int(y1)))
            buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
            sheets.append(((im.width / PX) * scale, (im.height / PX) * scale,
                           base64.b64encode(buf.getvalue()).decode(), f"row {r+1} · col {c+1}"))
    body = "".join(
        f"<div class='p'><div class='tag'>{lab} &nbsp;of&nbsp; {rows}&times;{cols}</div>"
        f"<img style='width:{w:.3f}in;height:{h:.3f}in' src='data:image/png;base64,{b}'></div>"
        for w, h, b, lab in sheets)
    html = ("<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
            "html,body{margin:0;background:#fff;font-family:system-ui,sans-serif}"
            f".p{{width:{A4W}in;height:{A4H}in;display:flex;align-items:center;justify-content:center;"
            "position:relative;page-break-after:always;overflow:hidden}"
            ".p:last-child{page-break-after:auto}"
            ".tag{position:absolute;top:.12in;left:.18in;font-size:9pt;color:#888}"
            f"@page{{size:{A4W}in {A4H}in;margin:0}}</style></head><body>{body}</body></html>")
    tmp = pathlib.Path(out).resolve().with_suffix(".tile.html"); tmp.write_text(html, encoding="utf-8")
    from playwright.async_api import async_playwright
    async with async_playwright() as pw_:
        b = await pw_.chromium.launch()
        pg = await b.new_page()
        await pg.goto(tmp.as_uri()); await pg.wait_for_timeout(1500)
        await pg.pdf(path=out, width=f"{A4W}in", height=f"{A4H}in", print_background=True,
                     margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await b.close()
    tmp.unlink(missing_ok=True)
    print(f"  {out}: {rows} 行 x {cols} 列 = {rows*cols} 张 A4，每张覆盖 {tw:.1f}x{th:.1f} in，"
          f"拼起来 {pw*scale:.0f} x {ph*scale:.0f} in（= 海报原尺寸）")

asyncio.run(main())
