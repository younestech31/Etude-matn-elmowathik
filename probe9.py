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
          const out=[];
          document.querySelectorAll('a,button,[onclick]').forEach(e=>{
            const oc=(e.getAttribute('onclick')||'');
            const h=(e.getAttribute('href')||'');
            const t=(e.innerText||'').trim().slice(0,30);
            const near=(e.closest('tr,.row,li,.list-group-item,.panel')||{}).innerText||'';
            if(/تحرير|تعديل|نص أصلي|فتح|عرض/.test(t+oc+h) && !/تعديل الصنف/.test(near.slice(0,60))) out.push({t, oc:oc.slice(0,100), h:h.slice(0,100), near:near.replace(/\\s+/g,' ').slice(0,80)});
          });
          return out.slice(0,25);
        }""")
        for i in info: print(i)
        await b.close()
asyncio.run(main())
