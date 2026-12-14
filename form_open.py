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
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle"); await pg.wait_for_timeout(600)
        await pg.locator("button.btn-danger:visible").first.click()
        await pg.wait_for_timeout(1200)
        r=await pg.evaluate("""()=>{
          const vis=Array.from(document.querySelectorAll('form#depotacte input,form#depotacte select,form#depotacte textarea')).filter(e=>e.offsetParent!==null).map(e=>({n:e.name||e.id,t:e.type||e.tagName, opts:e.tagName==='SELECT'?Array.from(e.options).slice(0,8).map(o=>o.text.trim()):undefined}));
          const btns=Array.from(document.querySelectorAll('form#depotacte button,form#depotacte input[type=submit]')).filter(e=>e.offsetParent!==null).map(e=>(e.innerText||e.value||'').trim());
          return {vis, btns};
        }""")
        print(json.dumps(r,ensure_ascii=False,indent=1))
        await b.close()
asyncio.run(main())
