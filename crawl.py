import os
import asyncio, json, re
from urllib.parse import urlparse
from playwright.async_api import async_playwright

BASE = "https://app.localnotaire.com/"
# Read-only pages only. No save/submit/index/delete actions are triggered.
PAGES = [
    "index.php",
    "lafiche?page=depotacte",
    "lafiche?page=type_actes",
    "elkatib?page=templates",
    "elkatib?page=clause",
]
requests_log = []
out = {"menu": [], "pages": {}}

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, locale="ar-DZ",
                                  storage_state="session.json")
        pg = await ctx.new_page()

        def on_req(r):
            u = urlparse(r.url)
            if u.netloc.endswith("localnotaire.com") and r.resource_type in ("document", "xhr", "fetch"):
                # log path + field NAMES only, never values
                requests_log.append({"method": r.method, "path": u.path + ("?" + u.query if u.query else ""),
                                     "type": r.resource_type})
        pg.on("request", on_req)

        ids = 1
        for path in PAGES:
            await pg.goto(BASE + path, wait_until="networkidle")
            title = await pg.title()
            links = await pg.evaluate("""() => Array.from(document.querySelectorAll('#sidebar a, .sidebar a, nav a, aside a'))
                .map(a => ({t:(a.innerText||'').trim().slice(0,60), h:a.getAttribute('href')})).filter(x=>x.h)""")
            out["pages"][path] = {"title": title, "url": pg.url, "sidebar_links": len(links)}
            if path == "index.php":
                out["menu"] = links
            fn = f"shots/page-{len(out['pages']):02d}.png"
            await pg.screenshot(path=fn, full_page=False)
            out["pages"][path]["shot"] = fn
        await ctx.storage_state(path="session.json")
        await b.close()

asyncio.run(main())
json.dump({"out": out, "requests": requests_log}, open("logs/crawl.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out["pages"], ensure_ascii=False, indent=1))
print("menu items:", len(out["menu"]))
for m in out["menu"]: print(m)
