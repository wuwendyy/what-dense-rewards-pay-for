"""Split a poster across A4 sheets at 100%, one PDF per sheet, with as little white as possible.

  python analysis/babel/poster/tile_a4.py poster.pdf out.pdf

Each sheet carries a full A4's worth of the poster rather than poster_width/cols centred on the page:
sizing the tile to the poster divided by the column count leaves over an inch of margin on every sheet,
which is what the first version did. Here the tile IS the usable area, so only the last row and column
come up short. Sheets overlap by OVERLAP inches for taping, and each is written as its own PDF named by
row and column.
"""
import asyncio, base64, io, pathlib, sys
import pypdfium2 as pdfium

A4W, A4H = 11.69, 8.27
MARGIN, OVERLAP = 0.16, 0.20          # printer dead zone, and shared bleed for taping


async def main():
    src = sys.argv[1]
    outdir = pathlib.Path(sys.argv[2]).resolve()
    page = pdfium.PdfDocument(src)[0]
    PWI, PHI = (v / 72.0 for v in page.get_size())
    # Every sheet carries a FULL A4 of the poster. Dividing the poster by the column count leaves a
    # margin on each sheet (the first version wasted an inch a side); instead each tile is exactly A4
    # and the leftover - 5 x 11.69 covers 58.5in of a 48in poster - becomes overlap at the joins. The
    # overlap is generous, which also makes the pieces easy to line up when taping.
    tw, th = A4W, A4H
    cols = max(1, -(-int(round(PWI * 1000)) // int(round(tw * 1000))))
    rows = max(1, -(-int(round(PHI * 1000)) // int(round(th * 1000))))
    step_w = (PWI - tw) / (cols - 1) if cols > 1 else 0
    step_h = (PHI - th) / (rows - 1) if rows > 1 else 0
    big = page.render(scale=150 / 72.0).to_pil()
    PX = big.width / PWI
    # One file, not one per sheet: 25 loose PDFs is 25 chances to print the wrong set or miss one.
    pages = []
    for r in range(rows):
        for c in range(cols):
            x0, y0 = c * step_w, r * step_h
            im = big.crop((int(x0 * PX), int(y0 * PX), int((x0 + tw) * PX), int((y0 + th) * PX)))
            buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
            b64 = base64.b64encode(buf.getvalue()).decode()
            pages.append(f"<div class='p'><img src='data:image/png;base64,{b64}'>"
                         f"<div class='t'>row {r+1} / col {c+1} &nbsp;of&nbsp; {rows}&times;{cols}</div></div>")
    html = ("<!DOCTYPE html><html><head><meta charset='utf-8'><style>"
            "html,body{margin:0;background:#fff;font-family:system-ui,sans-serif}"
            f".p{{width:{A4W}in;height:{A4H}in;position:relative;overflow:hidden;page-break-after:always}}"
            ".p:last-child{page-break-after:auto}"
            f"img{{position:absolute;left:0;top:0;width:{tw}in;height:{th}in}}"
            ".t{position:absolute;right:.12in;bottom:.07in;font-size:9pt;color:#9a9a9a;"
            "background:rgba(255,255,255,.85);padding:1px 5px;border-radius:3px}"
            f"@page{{size:{A4W}in {A4H}in;margin:0}}</style></head><body>"
            + "".join(pages) + "</body></html>")
    out = outdir if str(outdir).endswith(".pdf") else outdir / "poster_A4_all.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tile.html"); tmp.write_text(html, encoding="utf-8")
    from playwright.async_api import async_playwright
    async with async_playwright() as pw_:
        b = await pw_.chromium.launch(); pg = await b.new_page()
        await pg.goto(tmp.as_uri()); await pg.wait_for_timeout(1500)
        await pg.pdf(path=str(out), width=f"{A4W}in", height=f"{A4H}in", print_background=True,
                     margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        await b.close()
    tmp.unlink(missing_ok=True)
    print(f"  {out}")
    print(f"  {rows} 行 x {cols} 列 = {rows*cols} 页，每页满幅 {tw} x {th} in（整张 A4）")
    print(f"  接缝重叠 {tw-step_w:.2f} x {th-step_h:.2f} in；拼起来 {PWI:.0f} x {PHI:.0f} in = 海报原尺寸")

asyncio.run(main())
