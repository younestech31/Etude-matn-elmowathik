import asyncio, os, json
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def snap(pg):
    await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(600)
    return await pg.evaluate("""()=>{const t=document.body.innerText.replace(/\\s+/g,' '); return {incomplete:t.includes('ملف ناقص'), no_doc: t.includes('لم يتم رفع أي ملف'), doc_hint: t.includes('لم يتم تحديد أي وثيقة')};}""")
async def main():
    out={}
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        pg=await (await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")).new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        out["before"]=await snap(pg)
        await pg.set_input_files("input[type=file]:not([disabled])", "test_doc.pdf")
        await pg.wait_for_timeout(1500)
        out["file_selected"]=await pg.evaluate("()=>Array.from(document.querySelectorAll('input[type=file]')).map(i=>i.files.length)")
        btn=pg.locator("button:has-text('حفظ الملفات'):visible").first
        out["save_btn_visible"]=await btn.count()>0
        if out["save_btn_visible"]:
            await btn.click(timeout=5000); await pg.wait_for_timeout(3000); await pg.wait_for_load_state("networkidle")
        out["after"]=await snap(pg)
        await pg.screenshot(path="shots/TEST-10-after-upload.png")
        await b.close()
    print(json.dumps(out,ensure_ascii=False,indent=1))
asyncio.run(main())
