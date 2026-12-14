import asyncio, os, json
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        pg=await (await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")).new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=detail_depot2&id=364",wait_until="networkidle"); await pg.wait_for_timeout(800)
        r=await pg.evaluate("""()=>{
          const els=Array.from(document.querySelectorAll('*')).filter(e=>e.children.length===0 && /لم يكلف أي شخص/.test(e.textContent||''));
          const out=els.slice(0,3).map(e=>{const a=e.closest('a,button,[data-toggle],[onclick],select,div.btn,span') ; let p=e; let chain=[]; for(let i=0;i<4&&p;i++){chain.push(p.tagName+'.'+(p.className||'').toString().slice(0,40)+'#'+(p.id||'')+' ' +((p.getAttribute('onclick')||p.getAttribute('data-toggle')||'')).slice(0,60)); p=p.parentElement;} return {chain};});
          const sel=Array.from(document.querySelectorAll('select')).filter(s=>s.offsetParent!==null).map(s=>({n:s.name||s.id, opts:Array.from(s.options).map(o=>o.text.trim()).slice(0,8)}));
          const all=Array.from(document.querySelectorAll('a,button')).filter(e=>e.offsetParent!==null && /تكليف|موظف|مكلف/.test(e.innerText||'')).map(e=>(e.innerText||'').trim().slice(0,40));
          return {out, sel, all};
        }""")
        print(json.dumps(r,ensure_ascii=False,indent=1)[:3000])
        await b.close()
asyncio.run(main())
