import asyncio, os
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        pg=await (await b.new_context(locale="ar-DZ")).new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle"); await pg.wait_for_timeout(500)
        h=await pg.evaluate("""()=>{const out=[]; document.querySelectorAll('*').forEach(e=>{ if(e.children.length===0 && /إيداع ملف|تحرير عقد جديد|إيداع جديد/.test(e.textContent||'')){ const a=e.closest('a,button,[onclick],[data-toggle]')||e; out.push(a.outerHTML.slice(0,260)); }}); return out.slice(0,6);}""")
        for x in h: print(x); print('--')
        await b.close()
asyncio.run(main())
