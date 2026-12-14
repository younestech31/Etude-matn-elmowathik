import asyncio, json, os
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")
        pg=await ctx.new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"elkatib?type_act=18&page=clause",wait_until="networkidle")
        info=await pg.evaluate("""()=>{
          const tb=Array.from(document.querySelectorAll('table')).find(t=>/عدد البنود/.test(t.innerText||''));
          if(!tb) return {err:'no table'};
          const headers=Array.from(tb.querySelectorAll('th')).map(t=>t.innerText.trim());
          const rows=Array.from(tb.querySelectorAll('tbody tr')).slice(0,9).map(tr=>({
             cells: Array.from(tr.querySelectorAll('td')).map(td=>({txt:(td.innerText||'').trim().slice(0,30), btns: Array.from(td.querySelectorAll('a,button,i,span')).map(e=>({tag:e.tagName, cls:(e.className||'').toString().slice(0,60), title:(e.getAttribute('title')||'').slice(0,30), oc:(e.getAttribute('onclick')||'').slice(0,80), href:(e.getAttribute('href')||'').slice(0,80)})).slice(0,4)}))
          }));
          return {headers, nrows: tb.querySelectorAll('tbody tr').length, rows};
        }""")
        print(json.dumps(info,ensure_ascii=False,indent=1)[:5000])
        await b.close()
asyncio.run(main())
