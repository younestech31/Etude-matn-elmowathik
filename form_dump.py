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
        r=await pg.evaluate("""()=>{
          const btns=Array.from(document.querySelectorAll('a,button')).filter(e=>/إيداع ملف/.test(e.innerText||'')).map(e=>({tag:e.tagName, vis:e.offsetParent!==null, href:e.getAttribute('href')||'', cls:e.className.toString().slice(0,60)}));
          const form=Array.from(document.querySelectorAll('form')).filter(f=>f.querySelector('[name=depot_c1]')).map(f=>f.id||f.className.slice(0,40));
          const vis=Array.from(document.querySelectorAll('input,select,textarea')).filter(e=>e.offsetParent!==null && (e.name||e.id)).map(e=>({n:e.name||e.id,t:e.type||e.tagName,opts:e.tagName==='SELECT'?Array.from(e.options).slice(0,4).map(o=>o.text.trim()):undefined})).slice(0,30);
          return {btns, form, vis};
        }""")
        print(json.dumps(r,ensure_ascii=False,indent=1))
        await b.close()
asyncio.run(main())
