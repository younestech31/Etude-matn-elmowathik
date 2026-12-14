import asyncio, os, re, json, sys
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
# READ-ONLY survey of stored model texts: counts and variable NAMES only (no clause text stored).
async def login(pg):
    await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
    await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
    await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
async def main():
    out={"models":[], "types_scanned":0}
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")
        pg=await ctx.new_page(); await login(pg)
        await pg.goto(BASE+"elkatib?page=clause",wait_until="networkidle")
        types=await pg.evaluate("""()=>Array.from(document.querySelectorAll('table tbody tr')).map(tr=>({href:(tr.querySelector('a[href]')||{}).getAttribute?.('href')||'', n:parseInt((tr.querySelectorAll('td')[2]||{}).innerText||'0')})).filter(x=>x.n>0 && x.href)""")
        for t in types:
            await pg.goto(BASE+t["href"].lstrip("/"),wait_until="networkidle")
            out["types_scanned"]+=1
            mods=await pg.evaluate("""()=>Array.from(document.querySelectorAll('a[href*="modele="]')).map(a=>a.getAttribute('href'))""")
            for m in sorted(set(mods)):
                await pg.goto(BASE+m.lstrip("/"),wait_until="networkidle")
                await pg.wait_for_timeout(300)
                r=await pg.evaluate("""()=>{
                  const ta=Array.from(document.querySelectorAll('textarea')).map(t=>t.value||'').sort((a,b)=>b.length-a.length)[0]||'';
                  const br=(ta.match(/\\[[^\\]\\n]{1,40}\\]/g)||[]);
                  const names=Array.from(new Set(br.map(x=>x.slice(1,-1).trim())));
                  return {chars: ta.length, headings: (ta.match(/^#\\s/gm)||[]).length, bracket_total: br.length, var_names: names.slice(0,40),
                    dollar: (ta.match(/\\$\\{[^}\\n]{1,40}\\}/g)||[]).length, mustache: (ta.match(/\\{\\{[^}\\n]{1,40}\\}\\}/g)||[]).length};
                }""")
                r["type_href"]=t["href"]; r["model"]=m
                out["models"].append(r)
            print(t["href"], len(mods), flush=True)
        await b.close()
    json.dump(out,open("logs/survey.json","w"),ensure_ascii=False,indent=1)
    ms=out["models"]
    print("types:",out["types_scanned"],"models:",len(ms))
    print("with brackets:",sum(1 for m in ms if m["bracket_total"]>0),"with headings:",sum(1 for m in ms if m["headings"]>0))
    print("dollar:",sum(m["dollar"] for m in ms),"mustache:",sum(m["mustache"] for m in ms))
asyncio.run(main())
