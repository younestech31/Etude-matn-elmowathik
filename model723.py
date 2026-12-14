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
        await pg.goto(BASE+"elkatib?type_act=18&page=clause&modele=723",wait_until="networkidle")
        await pg.wait_for_timeout(800)
        s=await pg.evaluate("()=>Array.from(document.querySelectorAll('textarea')).map(t=>t.value||'').sort((a,b)=>b.length-a.length)[0]||''")
        br=re.findall(r"\[([^\]\n]{1,40})\]",s)
        c=collections.Counter(x.strip() for x in br)
        ident=[k for k in c if re.fullmatch(r"[\w\u0600-\u06FF]+",k)]
        print("total:",len(br),"unique:",len(c),"identifier-like:",len(ident))
        print("repeated(>=2):", sum(1 for k,v in c.items() if v>=2), "max repeat:", c.most_common(1))
        print("names:", sorted(c.keys()))
        # structure: headings text (clause titles) only
        heads=re.findall(r"^#\s*(.{0,60})$",s,re.M)
        print("headings:", heads)
        # look at surrounding punctuation of first 3 occurrences (shape only)
        shapes=[s[max(0,m.start()-3):m.start()] for m in re.finditer(r"\[",s)][:5]
        print("prefix chars before [:", shapes)
        json.dump({"total":len(br),"unique":len(c),"counts":c.most_common(), "headings":heads},open("logs/model723.json","w"),ensure_ascii=False,indent=1)
        await b.close()
asyncio.run(main())
