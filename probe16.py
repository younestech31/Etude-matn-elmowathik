import asyncio, os, re, json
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
        await pg.goto(BASE+"elkatib?type_act=18&page=clause&modele=738",wait_until="networkidle")
        g=await pg.evaluate("""()=>{const m=document.getElementById('modal-guide-markdown'); return m? m.innerText.replace(/\\n\\s*\\n+/g,'\\n'):''}""")
        open("logs/guide_markdown_modal.txt","w").write(g)
        print("guide chars:", len(g))
        print(g[:3500])
        await b.close()
asyncio.run(main())
