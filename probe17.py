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
        await pg.wait_for_timeout(1000)
        r=await pg.evaluate("""()=>{
          const ta=Array.from(document.querySelectorAll('textarea')).map(t=>t.value||'');
          const big=ta.find(x=>x.length>1000)||'';
          const all=document.body.innerText;
          const names=['اسم المتغير','مبلغ البيع','رقم القطعة'];
          const cnt=(s,k)=>s.split(k).length-1;
          const htmlAll=document.documentElement.innerHTML;
          return {textarea_big: big.length, hash_in_big: cnt(big,'#'), names_in_big: names.map(n=>cnt(big,n)), names_in_body: names.map(n=>cnt(all,n)), names_in_html: names.map(n=>cnt(htmlAll,n)), html_has_entity_bracket: cnt(htmlAll,'&#91;')+cnt(htmlAll,'&#x5B;')+cnt(htmlAll,'&lsqb;'), body_has_bracket_word: cnt(all,'[')};
        }""")
        print(json.dumps(r,ensure_ascii=False,indent=1))
        await b.close()
asyncio.run(main())
