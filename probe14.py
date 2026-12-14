import asyncio, os, re, json, collections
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
        s=await pg.evaluate("()=>{const t=Array.from(document.querySelectorAll('textarea')).find(x=>(x.value||'').length>1000); return t? t.value : ''}")
        chars=collections.Counter(c for c in s if not c.isalnum() and not c.isspace() and not ('\u0600'<=c<='\u06FF'))
        print("len", len(s), "non-arabic-symbol counts:", dict(chars.most_common(25)))
        print("lines:", s.count("\n"), "| words:", len(s.split()))
        # structure only: line-length profile & markers that look like placeholders (symbol-wrapped tokens of <=3 words)
        toks=re.findall(r"([^\w\s\u0600-\u06FF]{1,3})([\u0600-\u06FF A-Za-z_0-9]{2,30})([^\w\s\u0600-\u06FF]{1,3})", s)
        c=collections.Counter((a,c2) for a,_,c2 in toks)
        print("wrapper pairs (top):", c.most_common(8))
        await b.close()
asyncio.run(main())
