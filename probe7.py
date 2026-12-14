import asyncio, json, os, re
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def login(pg):
    await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
    await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
    await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")
        pg=await ctx.new_page(); await login(pg)
        await pg.goto(BASE+"elkatib?page=clause",wait_until="networkidle")
        rows=await pg.evaluate("""()=>Array.from(document.querySelectorAll('table tbody tr')).map(tr=>({href:(tr.querySelector('a[href]')||{}).getAttribute?.('href')||'', cells:Array.from(tr.querySelectorAll('td')).map(c=>(c.innerText||'').trim())}))""")
        sale=[r for r in rows if any('البيع' in c for c in r['cells'])]
        print("sale rows:", [(r['cells'][:2], r['cells'][2:3], r['href']) for r in sale][:10])
        cnt=[(r['cells'][2] if len(r['cells'])>2 else '') for r in rows]
        print("models count distribution (top):", sorted(set(c for c in cnt))[:10], "rows with >0 models:", sum(1 for c in cnt if c.isdigit() and int(c)>0))
        if sale:
            await pg.goto(BASE+sale[0]['href'].lstrip('/'),wait_until="networkidle")
            info=await pg.evaluate("""()=>{
              const rows=Array.from(document.querySelectorAll('table tbody tr,.list-group-item,.model-item,.panel-body li')).slice(0,60).map(e=>(e.innerText||'').replace(/\\s+/g,' ').trim().slice(0,90)).filter(x=>x);
              const btns=Array.from(document.querySelectorAll('button,a.btn')).map(e=>(e.innerText||'').trim()).filter(x=>x && x.length<30);
              return {rows, btns: btns.slice(0,60), body_brackets: (document.body.innerText.match(/\\[[^\\]\\n]{1,40}\\]/g)||[]).length, heads: Array.from(document.querySelectorAll('h3,h4,.panel-title')).map(e=>(e.innerText||'').trim()).slice(0,12)};
            }""")
            print(json.dumps(info,ensure_ascii=False,indent=1)[:4000])
            await pg.screenshot(path="shots/SCR-040-sale-clause.png")
        await b.close()
asyncio.run(main())
