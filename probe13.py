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
        h=await pg.content()
        br=re.findall(r"\[[^\]\n<>]{1,40}\]",h)
        dl=re.findall(r"\$\{[^}\n<>]{1,40}\}",h)
        mu=re.findall(r"\{\{[^}\n<>]{1,40}\}\}",h)
        vals=await pg.evaluate("()=>Array.from(document.querySelectorAll('textarea')).map(t=>(t.value||'').length)")
        print(json.dumps({"raw_html_len":len(h),"bracket_raw":len(br),"bracket_raw_unique":sorted(set(br))[:20],"dollar_raw":len(dl),"dollar_unique":sorted(set(dl))[:20],"mustache_raw":len(mu),"textarea_value_lengths":vals[:20]},ensure_ascii=False,indent=1))
        await b.close()
asyncio.run(main())
