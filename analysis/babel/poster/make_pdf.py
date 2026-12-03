"""Print the poster to a 48x36in PDF, ready for the printer. No export step in a UI."""
import asyncio, pathlib, subprocess, sys
from playwright.async_api import async_playwright
HERE = pathlib.Path(__file__).parent
OUT = HERE / "FluxPO_poster_48x36.pdf"

async def main():
    if not (HERE / "_shot.html").exists():
        subprocess.run([sys.executable, str(HERE / "shoot.py")], check=True, capture_output=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 4608, "height": 3456})
        await pg.goto((HERE / "_shot.html").as_uri())
        await pg.wait_for_timeout(2500)
        await pg.pdf(path=str(OUT), width="48in", height="36in",
                     print_background=True, margin={"top":"0","right":"0","bottom":"0","left":"0"},
                     prefer_css_page_size=False)
        await b.close()
    print(f"  {OUT}")

asyncio.run(main())
