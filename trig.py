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
        for path in ["lafiche?page=depotacte","lafiche"]:
            await pg.goto(BASE+path,wait_until="networkidle"); await pg.wait_for_timeout(500)
            r=await pg.evaluate("""()=>Array.from(document.querySelectorAll('[data-target],[href]')).filter(e=>((e.getAttribute('data-target')||'')+(e.getAttribute('href')||'')).match(/modal_new_depot|new_depot|depot/i)).map(e=>({tag:e.tagName,t:(e.innerText||'').trim().slice(0,40),dt:e.getAttribute('data-target')||'',href:(e.getAttribute('href')||'').slice(0,60),vis:e.offsetParent!==null})).slice(0,15)""")
            print(path, json.dumps(r,ensure_ascii=False))
        await b.close()
asyncio.run(main())
