import asyncio, os, json
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        pg=await (await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")).new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle"); await pg.wait_for_timeout(500)
        r=await pg.evaluate("""()=>{
          const q=s=>Array.from(document.querySelectorAll(s));
          const btn=q('button,a').filter(e=>/تسجيل الملف/.test(e.innerText||'')).map(e=>({vis:e.offsetParent!==null, inModal:!!e.closest('.modal'), modal:(e.closest('.modal')||{}).id}));
          const coll=q('[data-toggle=collapse],[data-toggle=modal],[aria-controls]').map(e=>({t:(e.innerText||'').trim().slice(0,30),dt:e.getAttribute('data-target')||e.getAttribute('href')||'',vis:e.offsetParent!==null})).filter(x=>x.vis).slice(0,20);
          const inp=q('input[name=depot_c1]').map(e=>({vis:e.offsetParent!==null, modal:(e.closest('.modal')||{}).id||''}));
          return {btn, coll, inp};
        }""")
        print(json.dumps(r,ensure_ascii=False,indent=1))
        await b.close()
asyncio.run(main())
