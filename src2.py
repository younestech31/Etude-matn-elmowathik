import asyncio, os, re
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        pg=await (await b.new_context(locale="ar-DZ")).new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle")
        srcs=await pg.evaluate("()=>Array.from(document.querySelectorAll('script[src]')).map(s=>s.src)")
        ctxr=pg.context
        found=[]
        for s in srcs:
            if 'localnotaire' not in s: continue
            r=await ctxr.request.get(s)
            t=(await r.body()).decode("latin-1")
            for m in re.finditer(r"modal_new_depot",t):
                found.append((s.split('/')[-1], re.sub(r"\s+"," ",t[max(0,m.start()-200):m.end()+80])[:300]))
        inline=await pg.evaluate("()=>Array.from(document.scripts).map(s=>s.textContent).join('\\n')")
        for m in re.finditer(r"modal_new_depot|depotacte|nouveau_depot|new_depot",inline):
            found.append(("inline", re.sub(r"\s+"," ",inline[max(0,m.start()-160):m.end()+80])[:240]))
        for f in found[:8]: print(f)
        print("scripts:",len(srcs),"hits:",len(found))
        await b.close()
asyncio.run(main())
