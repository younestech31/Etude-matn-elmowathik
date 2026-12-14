import asyncio, os, json
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
TAG="[AUDIT-TEST]"
async def st(pg):
    return await pg.evaluate("""()=>{const t=document.body.innerText.replace(/\\s+/g,' ');
      const m=t.match(/حالة الملف\\s*(\\S+(?:\\s\\S+)?)/); return {incomplete:t.includes('ملف ناقص'), state:m?m[1]:'', assignee_shown: t.includes('[AUDIT-TEST] مكلف')};}""")
async def main():
    log=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        pg=await (await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")).new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(800)
        log.append({"before": await st(pg)})
        await pg.locator("a#assigned_uid").first.click(); await pg.wait_for_timeout(900)
        inp=pg.locator(".editable-container input[type=text], .popover input[type=text]").first
        await inp.fill(f"{TAG} مكلّف تجريبي"); 
        await pg.locator(".editable-container button.btn-primary, .popover button.btn-primary, .editable-buttons button[type=submit]").first.click()
        await pg.wait_for_timeout(1500); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(700)
        log.append({"after_assign": await st(pg)})
        await pg.locator("a#assigned_uid").first.click(); await pg.wait_for_timeout(900)
        inp=pg.locator(".editable-container input[type=text], .popover input[type=text]").first
        await inp.fill("")
        await pg.locator(".editable-container button.btn-primary, .popover button.btn-primary, .editable-buttons button[type=submit]").first.click()
        await pg.wait_for_timeout(1500); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(700)
        log.append({"after_clear": await st(pg)})
        await b.close()
    print(json.dumps(log,ensure_ascii=False,indent=1))
    json.dump(log,open("logs/assign364.json","w"),ensure_ascii=False,indent=1)
asyncio.run(main())
