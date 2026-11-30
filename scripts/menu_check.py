"""Menu check (30 Nov 2026, after Nightbar's report repeated Raja's 20 Nov one): the top menus must stay open
while the mouse moves from a menu name down into its panel, and only 1 panel may show when switching menus.
Free, rules only. Serves this folder locally and drives Chrome with Playwright. Exit 1 on a failure."""
import asyncio, functools, http.server, socketserver, sys, threading
from playwright.async_api import async_playwright

def serve(root):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=root)
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]

async def run(base, pages):
    bad = []
    async with async_playwright() as p:
        import os; b = await p.chromium.launch(executable_path=os.environ.get("CHROME") or None)
        for path in pages:
            pg = await b.new_page(viewport={"width": 1356, "height": 700})
            await pg.goto(base + path, wait_until="domcontentloaded"); await pg.wait_for_timeout(1200)
            tbs = pg.locator(".tmn-tb")
            if await tbs.count() < 2: continue
            r = await tbs.nth(0).bounding_box(); x = r["x"] + r["width"] / 2
            await pg.mouse.move(x, r["y"] + r["height"] / 2); await pg.wait_for_timeout(400)
            for dy in range(0, 64, 4):
                await pg.mouse.move(x, r["y"] + r["height"] + dy); await pg.wait_for_timeout(25)
            await pg.wait_for_timeout(300)
            if await pg.evaluate("document.querySelectorAll('.tmn-panel.on').length") != 1:
                bad.append(f"{path}: menu closed while moving from its name into the panel")
            f = await tbs.nth(1).bounding_box()
            await pg.mouse.move(x, r["y"] + r["height"] / 2); await pg.wait_for_timeout(200)
            await pg.mouse.move(f["x"] + f["width"] / 2, f["y"] + f["height"] / 2, steps=6); await pg.wait_for_timeout(60)
            n = await pg.evaluate("[...document.querySelectorAll('.tmn-panel')].filter(p=>+getComputedStyle(p).opacity>0.05).length")
            if n > 1: bad.append(f"{path}: {n} menu panels visible at once while switching")
            await pg.close()
        await b.close()
    return bad

if __name__ == "__main__":
    port = serve(sys.argv[1] if len(sys.argv) > 1 else ".")
    bad = asyncio.run(run(f"http://127.0.0.1:{port}", ["/", "/tech/", "/work-with-me/"]))
    print("menu check:", "0 problems" if not bad else "\n".join(bad))
    sys.exit(1 if bad else 0)
