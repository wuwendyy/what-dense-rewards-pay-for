"""Render the poster's three charts to PNG at print resolution, for the .pptx build.

The pptx route exists because Wendy asked whether this could be done in Google Slides: a .pptx
imports there and she can edit the text herself, which the .dc.html artifact does not allow.
"""
import asyncio, pathlib, re
from playwright.async_api import async_playwright

HERE = pathlib.Path(__file__).parent
WANT = [("chart1_experiment.png", '2 \u00b7 Approach \u00b7 the test'),
        ("chart2_gate.png",       '3 \u00b7 Result \u00b7 a measurement'),
        ("chart3_endpoint.png",   '3 \u00b7 Result \u00b7 confirmation'),
        ("chart4_beta.png",       '3 \u00b7 Result \u00b7 how much')]

async def main():
    src = (HERE / "Main.dc.html").read_text(encoding="utf-8")
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for name, belongs in WANT:
            h = src.find(belongs)
            if h < 0:
                raise SystemExit(f"{name}: no panel headed {belongs!r} — heading reworded?")
            m = re.search(r'<svg\b.*?</svg>', src[h:], re.S)
            if not m:
                raise SystemExit(f"{name}: the panel headed {belongs!r} holds no <svg>")
            svg = m.group(0)
            vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
            w, hh = float(vb.group(1)), float(vb.group(2))
            svg = re.sub(r'style="[^"]*"', f'style="width:{w}px;height:{hh}px"', svg, count=1)
            pg = await b.new_page(viewport={"width": int(w), "height": int(hh)}, device_scale_factor=2)
            await pg.set_content(f"<body style='margin:0;background:#fff'>{svg}</body>")
            await pg.wait_for_timeout(600)
            await pg.screenshot(path=str(HERE / name))
            await pg.close()
            print(f"  wrote {name}  ({w:.0f}x{hh:.0f} at 2x)")
        await b.close()

asyncio.run(main())
