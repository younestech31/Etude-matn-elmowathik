import os
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, locale="ar-DZ")
        pg = await ctx.new_page()
        await pg.goto("https://app.localnotaire.com/login?from=%2Findex.php", wait_until="networkidle")
        await pg.fill("#username", os.environ.get("LN_USER","0005"))
        await pg.fill("#login_password", os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox")
        await pg.click("button.btn-auth")
        await pg.wait_for_load_state("networkidle")
        print("URL:", pg.url, "TITLE:", await pg.title())
        await pg.screenshot(path="shots/SCR-000-after-login.png")
        await ctx.storage_state(path="session.json")
        await b.close()

asyncio.run(main())
