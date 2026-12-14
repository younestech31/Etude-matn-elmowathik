import asyncio, os, json
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def snap(pg):
    await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(600)
    return await pg.evaluate("""()=>{const t=document.body.innerText.replace(/\\s+/g,' '); return {incomplete:t.includes('ملف ناقص'), assignee: (document.querySelector('a#assigned_uid')||{}).innerText||''};}""")
async def main():
    out={}
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        pg=await (await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")).new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        out["assigned_0005"]=await snap(pg)
        await pg.locator("a#assigned_uid").first.click(); await pg.wait_for_timeout(900)
        inp=pg.locator(".editable-container input, .popover input").first
        await inp.fill(""); await inp.press("Enter"); await pg.wait_for_timeout(1500)
        if await pg.evaluate("()=>!!document.querySelector('.editable-container')"):
            await pg.locator(".editable-container button:has(i.fa-check), .editable-container button.btn-primary").first.click(timeout=5000); await pg.wait_for_timeout(1800)
        out["cleared"]=await snap(pg)
        await b.close()
    print(json.dumps(out,ensure_ascii=False,indent=1))
asyncio.run(main())
