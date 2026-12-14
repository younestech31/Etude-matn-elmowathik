import asyncio, os, re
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
        for path in ["lafiche?page=detail_depot2&id=303","lafiche?page=depotacte"]:
            await pg.goto(BASE+path,wait_until="networkidle"); await pg.wait_for_timeout(500)
            t=await pg.evaluate("()=>document.body.innerText.replace(/\\s+/g,' ')")
            for w in ["ناقص","مسجل","موعد","مسودات","في انتظار","الحالة"]:
                for m in list(re.finditer(w,t))[:2]:
                    print(path[:25],"|",w,"|",t[max(0,m.start()-70):m.end()+50])
        # the 'الملفات الناقصة' sidebar tab (incomplete files) - open route name only
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle")
        hrefs=await pg.evaluate("()=>Array.from(document.querySelectorAll('a[href]')).map(a=>[(a.innerText||'').trim().slice(0,30),a.getAttribute('href')]).filter(x=>/ناقص|مواعيد|مسودات|تنتظر/.test(x[0]))")
        print("routes:",hrefs[:8])
        await b.close()
asyncio.run(main())
