import asyncio, os, json
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")
        pg=await ctx.new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle"); await pg.wait_for_timeout(600)
        before=await pg.evaluate("()=>document.querySelector('table tbody')?document.querySelector('table tbody').querySelectorAll('tr').length:0")
        print("rows before:", before)
        btn=pg.locator("button:has-text('إيداع ملف'), a:has-text('إيداع ملف')").first
        await btn.click(timeout=8000)
        await pg.wait_for_timeout(1200)
        mb=await pg.evaluate("""()=>{const m=document.getElementById('modal_new_depot'); if(!m) return null;
          return {visible: m.offsetParent!==null || getComputedStyle(m).display!=='none',
           buttons: Array.from(m.querySelectorAll('button,input[type=submit],a.btn')).map(e=>(e.innerText||e.value||'').trim()).filter(x=>x),
           selects: Array.from(m.querySelectorAll('select')).map(s=>({n:s.name, opts:Array.from(s.options).map(o=>o.text.trim()).slice(0,6), count:s.options.length}))};}""")
        print(json.dumps(mb,ensure_ascii=False,indent=1))
        await pg.screenshot(path="shots/TEST-01-deposit-form-empty.png")
        await b.close()
asyncio.run(main())
