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
        await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(700)
        await pg.locator("a#assigned_uid").first.click(); await pg.wait_for_timeout(900)
        inp=pg.locator(".editable-container input, .popover input").first
        print("input type:", await inp.get_attribute("type"), "| name:", await inp.get_attribute("name"), "| ac:", await inp.get_attribute("autocomplete"))
        await inp.click(); await inp.type("0005", delay=80); await pg.wait_for_timeout(1200)
        sugg=await pg.evaluate("""()=>Array.from(document.querySelectorAll('.tt-menu .tt-suggestion, .ui-autocomplete li, .typeahead li, .dropdown-menu li, .select2-results__option')).filter(e=>e.offsetParent!==null).map(e=>(e.innerText||'').trim().slice(0,40))""")
        print("suggestions count:", len(sugg), "first:", sugg[:3])
        await pg.screenshot(path="shots/TEST-08-assign-typed.png")
        await b.close()
asyncio.run(main())
