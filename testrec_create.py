import asyncio, os, json, datetime
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
TAG="[AUDIT-TEST]"
async def main():
    stamp=datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    log={"tag":TAG,"time_local":stamp,"steps":[]}
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")
        pg=await ctx.new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle"); await pg.wait_for_timeout(600)
        # open the visible "إيداع ملف" trigger only
        opened=await pg.evaluate("""()=>{const c=Array.from(document.querySelectorAll('a,button')).filter(e=>/إيداع ملف/.test(e.innerText||'') && e.offsetParent!==null);
            if(!c.length) return 'none'; c[0].click(); return c.length;}""")
        log["steps"].append({"open_trigger_visible_count":opened})
        await pg.wait_for_timeout(1500)
        vis=await pg.evaluate("""()=>{const m=document.getElementById('modal_new_depot'); if(!m) return 'no-modal'; const s=getComputedStyle(m); return {display:s.display, shown: m.classList.contains('in')};}""")
        log["steps"].append({"modal_state":vis})
        if not (isinstance(vis,dict) and vis.get("display")!="none"):
            print(json.dumps(log,ensure_ascii=False)); await b.close(); return
        await pg.fill("#modal_new_depot input[name=depot_c1]", f"{TAG} طرف أول تجريبي")
        await pg.fill("#modal_new_depot input[name=depot_c2]", f"{TAG} طرف ثان تجريبي")
        await pg.fill("#modal_new_depot input[name=depot_value]", "1000")
        await pg.fill("#modal_new_depot textarea[name=depot_note]", f"{TAG} سجل اختبار للتحقق من الحالة. احذفه المسؤول يدويًا.")
        await pg.select_option("#modal_new_depot select[name=depot_priority]", label="منخفضة")
        await pg.screenshot(path="shots/TEST-02-deposit-filled.png")
        log["steps"].append({"filled": True})
        await b.close()
    json.dump(log,open(f"logs/test_record_{stamp}.json","w"),ensure_ascii=False,indent=1)
    print(json.dumps(log,ensure_ascii=False,indent=1))
asyncio.run(main())
