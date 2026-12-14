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
        await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(800)
        await pg.locator("a#assigned_uid").first.click(); await pg.wait_for_timeout(1200)
        r=await pg.evaluate("""()=>{
          const pop=document.querySelector('.editable-container, .popover');
          const s=pop? pop.querySelector('select'):null;
          return {popover: !!pop, select: !!s, n: s? s.options.length:0, values: s? Array.from(s.options).map(o=>({v:o.value, sel:o.selected})).slice(0,20):[], btns: pop? Array.from(pop.querySelectorAll('button')).map(b=>b.innerText.trim()):[] };
        }""")
        print(json.dumps(r,ensure_ascii=False,indent=1))
        await pg.screenshot(path="shots/TEST-07-assign-popover.png")
        await b.close()
asyncio.run(main())
