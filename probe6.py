import asyncio, json, os, re
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
BLOCK=re.compile(r"حفظ|فهرسة|حذف|إرسال|اعتماد|توليد|ذكاء|OCR|تحليل|إضافة|تسجيل",re.I)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")
        pg=await ctx.new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"elkatib?page=clause",wait_until="networkidle")
        # open the clause row for type 239 by its link (GET), not by any save button
        await pg.goto(BASE+"elkatib?type_act=239&page=clause",wait_until="networkidle")
        # list clickable things in the body (text only, no values)
        cands=await pg.evaluate("""()=>Array.from(document.querySelectorAll('a,button,span,div,td')).filter(e=>{const t=(e.innerText||'').trim();return t.length>0&&t.length<40&&/تحرير|تخصيص|قالب|نموذج|صك|عرض|فتح|مخطط|متغير/.test(t)&&e.offsetParent!==null;}).map(e=>({tag:e.tagName,t:(e.innerText||'').trim()}))""")
        print(json.dumps(cands[:40],ensure_ascii=False))
        await pg.screenshot(path="shots/SCR-032-clause-type-239.png")
        await b.close()
asyncio.run(main())
