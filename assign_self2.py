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
        await inp.fill("0005")
        await inp.press("Enter"); await pg.wait_for_timeout(1500)
        ok=await pg.evaluate("()=>!!document.querySelector('.editable-container')")
        print("popover still open after enter:", ok)
        if ok:
            await pg.locator(".editable-container button:has(i.fa-check), .editable-container button.btn-primary, .editable-container .editable-submit").first.click(timeout=5000)
            await pg.wait_for_timeout(1800)
        await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(700)
        print("assigned text:", repr(await pg.locator("a#assigned_uid").first.inner_text()))
        await pg.screenshot(path="shots/TEST-09-after-assign-0005.png")
        await b.close()
asyncio.run(main())
