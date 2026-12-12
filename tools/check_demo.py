import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w in (1280, 400):
            pg = await b.new_page(viewport={"width": w, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto("file://" + __import__("os").path.abspath("web/index.html") + "")
            await pg.wait_for_timeout(800)
            over = await pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            note = await pg.evaluate("document.getElementById('note').textContent")
            # pick a late appeal example and a late suit
            opts = await pg.evaluate("[...document.getElementById('preset').options].map(o => o.textContent)")
            res = {}
            for i, o in enumerate(opts):
                await pg.select_option("#preset", str(i)); await pg.wait_for_timeout(60)
                t = await pg.evaluate("document.getElementById('note').textContent")
                res[o[:45]] = ("Section 5 condonation" in t and "application under Section 5" in t, "does not apply to suits" in t, t.split("\n")[4] if len(t.split("\n")) > 4 else "")
            print(w, "px | js errors:", errs, "| horizontal overflow:", over, "| note chars:", len(note))
            if w == 1280:
                for k, v in res.items(): print("   ", k, "| s.5 offered:", v[0], "| suit-no-s.5:", v[1], "|", v[2][:60])
                await pg.click("#noteBox summary"); await pg.wait_for_timeout(200)
                await pg.screenshot(path="docs/screenshots/demo_note.png", full_page=False)
                el = await pg.query_selector("#noteBox"); await el.scroll_into_view_if_needed(); await pg.screenshot(path="docs/screenshots/demo_note.png")
        await b.close()
asyncio.run(main())
