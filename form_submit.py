import asyncio, os, json, datetime, re
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
TAG="[AUDIT-TEST]"
async def main():
    now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    out={"tag":TAG,"time_local":now}
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        pg=await (await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")).new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle"); await pg.wait_for_timeout(600)
        before=await pg.evaluate("()=>document.querySelector('table tbody').querySelectorAll('tr').length")
        out["rows_before"]=before
        await pg.locator("button.btn-danger:visible").first.click(); await pg.wait_for_timeout(1000)
        await pg.select_option("form#depotacte select[name=depot_type_act_id]", label="شهادة عمل")
        await pg.fill("form#depotacte input[name=depot_c1]", f"{TAG} طرف أول تجريبي")
        await pg.fill("form#depotacte input[name=depot_c1_tel]", "0555000001")
        await pg.fill("form#depotacte input[name=depot_c2]", f"{TAG} طرف ثان تجريبي")
        await pg.fill("form#depotacte input[name=depot_c2_tel]", "0555000002")
        await pg.fill("form#depotacte textarea[name=depot_note]", f"{TAG} سجل اختبار للتحقق من الإنشاء. يحذفه المسؤول يدويًا.")
        await pg.screenshot(path="shots/TEST-03-form-filled.png")
        await pg.locator("form#depotacte button:has-text('تسجيل ملف العقد'):visible").first.click()
        await pg.wait_for_timeout(3000)
        await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle"); await pg.wait_for_timeout(600)
        after=await pg.evaluate("()=>document.querySelector('table tbody').querySelectorAll('tr').length")
        out["rows_after"]=after
        rowinfo=await pg.evaluate("""(tag)=>{ const trs=Array.from(document.querySelectorAll('table tbody tr')).filter(tr=>tr.innerText.includes(tag)); return trs.map(tr=>({href:(tr.querySelector('a[href*=detail_depot]')||{}).getAttribute?.('href')||'', n:trs.length})); }""", TAG)
        out["test_rows"]=rowinfo
        await pg.screenshot(path="shots/TEST-04-after-submit-list.png")
        await b.close()
    json.dump(out,open(f"logs/test_record_{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}.json","w"),ensure_ascii=False,indent=1)
    print(json.dumps(out,ensure_ascii=False,indent=1))
asyncio.run(main())
