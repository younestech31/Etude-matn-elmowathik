import os
import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = "https://app.localnotaire.com/"
# READ-ONLY probe: navigates and extracts structure (names, headers, counts).
# Never clicks save/index/delete/AI buttons. Never prints personal values.
JS_STRUCT = """() => {
  const q = s => Array.from(document.querySelectorAll(s));
  const txt = e => (e.innerText||'').replace(/\\s+/g,' ').trim().slice(0,80);
  return {
    inputs: q('input,select,textarea').filter(e=>e.name||e.id).map(e=>({tag:e.tagName, name:e.name, id:e.id, type:e.type||'', opts: e.tagName==='SELECT'? e.options.length:undefined})),
    tables: q('table').map(t=>({headers: q('th',t).map(txt), rows: q('tbody tr',t).length})),
    buttons: q('button,a.btn,input[type=button],input[type=submit]').map(txt).filter(x=>x).slice(0,60),
    links: q('a[href]').map(a=>a.getAttribute('href')).filter(h=>h && h.includes('page=')).slice(0,80),
    tabs: q('.nav-tabs a, .nav-pills a').map(txt),
    h1: q('h1,h2,h3,h4').map(txt).filter(x=>x).slice(0,15)
  };
}"""

async def probe(pg, path):
    await pg.goto(BASE + path, wait_until="networkidle")
    await pg.wait_for_timeout(800)
    return {"url": pg.url.replace(BASE, ""), "title": await pg.title(), **(await pg.evaluate(JS_STRUCT))}

async def main():
    targets = sys.argv[1:]
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, locale="ar-DZ")
        pg = await ctx.new_page()
        await pg.goto("https://app.localnotaire.com/login?from=%2Findex.php", wait_until="networkidle")
        await pg.fill("#username", os.environ.get("LN_USER","0005"))
        await pg.fill("#login_password", os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox")
        await pg.click("button.btn-auth")
        await pg.wait_for_load_state("networkidle")
        for t in targets:
            res[t] = await probe(pg, t)
            print("==", t, res[t]["title"], "| tables:", [(x["headers"][:12], x["rows"]) for x in res[t]["tables"]][:3])
            print("   inputs:", len(res[t]["inputs"]), [i["name"] or i["id"] for i in res[t]["inputs"]][:60])
            print("   buttons:", res[t]["buttons"][:30])
            print("   tabs:", res[t]["tabs"], "h:", res[t]["h1"][:8])
        await b.close()
    json.dump(res, open("logs/probe_" + str(abs(hash(tuple(targets))))[:6] + ".json", "w"), ensure_ascii=False, indent=1)

asyncio.run(main())
