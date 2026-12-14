import asyncio, os, json, datetime
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def state(pg):
    return await pg.evaluate("""()=>{const t=document.body.innerText.replace(/\\s+/g,' ');
      return {incomplete: t.includes('ملف ناقص'), no_date: t.includes('لم تتم برمجة تاريخ التوقيع'), has_date_text: (t.match(/موعد التوقيع[^.]{0,60}/)||[''])[0].slice(0,80)};}""")
async def main():
    log={"record":"364","tag":"[AUDIT-TEST]","steps":[]}
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        pg=await (await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")).new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(800)
        log["steps"].append({"before": await state(pg)})
        # locate the signing-date field on the record page
        fld=pg.locator("input[name=depot_date_signateur]").first
        log["steps"].append({"field_count": await pg.locator("input[name=depot_date_signateur]").count(), "visible": await fld.is_visible()})
        if await fld.is_visible():
            await fld.fill("2027-01-15 10:00")
            await pg.locator("button:has-text('حفظ الموعد'):visible").first.click()
            await pg.wait_for_timeout(2500); await pg.wait_for_load_state("networkidle")
            await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(600)
            log["steps"].append({"after_set": await state(pg)})
            fld=pg.locator("input[name=depot_date_signateur]").first
            await fld.fill("")
            await pg.locator("button:has-text('حفظ الموعد'):visible").first.click()
            await pg.wait_for_timeout(2500); await pg.wait_for_load_state("networkidle")
            await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(600)
            log["steps"].append({"after_clear": await state(pg)})
        await pg.screenshot(path="shots/TEST-06-record-364-after-appt.png")
        await b.close()
    print(json.dumps(log,ensure_ascii=False,indent=1))
    json.dump(log,open("logs/appt364.json","w"),ensure_ascii=False,indent=1)
asyncio.run(main())
