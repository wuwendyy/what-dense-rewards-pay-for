"""Render the poster at its real 4608x3456 and screenshot it.

Written after four rounds of fixing this poster entirely from estimates - my own arithmetic and a
subagent's measurements - without ever once looking at it. Wendy: "你得自己截图检查". Every defect
those rounds chased (the 55% crop, the two-scale axis, the under-filled charts) is visible in one
image, and three of them I reported as fixed while they were not.
"""
import asyncio, pathlib, re, sys
from playwright.async_api import async_playwright

HERE = pathlib.Path(__file__).parent
W, H = 4608, 3456

async def main():
    body = (HERE / "Main.dc.html").read_text(encoding="utf-8")
    # The .dc.html carries <helmet> (fonts) and the artboard body; wrap it in the same box the
    # canvas gives it so what we shoot is what prints.
    helmet = "".join(re.findall(r"<helmet>(.*?)</helmet>", body, re.S))
    inner = re.sub(r"<helmet>.*?</helmet>", "", body, flags=re.S)
    inner = re.sub(r"<x-dc[^>]*>|</x-dc>", "", inner)
    page_html = (f"<!DOCTYPE html><html><head><meta charset='utf-8'>{helmet}"
                 f"<style>html,body{{margin:0}}#art{{width:{W}px;height:{H}px;overflow:hidden;"
                 f"position:relative;background:#fff}}</style></head>"
                 f"<body><div id='art'>{inner}</div></body></html>")
    out = HERE / "_shot.html"; out.write_text(page_html, encoding="utf-8")
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=0.42)
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto(out.as_uri()); await pg.wait_for_timeout(2500)
        # How tall is the content really, and does anything stick out of the artboard?
        got = await pg.evaluate("""() => {
          const a = document.getElementById('art');
          const kids = [...a.children].map(c => ({t: c.tagName, h: Math.round(c.getBoundingClientRect().height)}));
          let max = 0, over = [];
          a.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect();
            if (r.bottom > max) max = r.bottom;
            if (r.bottom > 3456 + 1 || r.right > 4608 + 1) over.push(e.tagName + ' ' + (e.className||'') + ' b=' + Math.round(r.bottom) + ' r=' + Math.round(r.right));
          });
          return {bottom: Math.round(max), kids, over: over.slice(0, 8), n: a.querySelectorAll('*').length};
        }""")
        await pg.screenshot(path=str(HERE / "_poster.png"), full_page=False)
        await b.close()
    print(f"content bottom y={got['bottom']} of {H}  ({H-got['bottom']} px slack)" if got['bottom'] <= H
          else f"OVERFLOW: content reaches y={got['bottom']}, {got['bottom']-H}px past the {H}px edge")
    for k in got["kids"]: print(f"   {k['t']:5} {k['h']:5}px")
    for o in got["over"]: print(f"   sticks out: {o}")
    if errs: print("  console:", errs[:4])
    print(f"  wrote {HERE/'_poster.png'}")

asyncio.run(main())
