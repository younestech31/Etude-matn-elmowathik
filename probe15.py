import asyncio, os, re, json
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def login(pg):
    await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
    await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
    await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")
        pg=await ctx.new_page(); await login(pg)
        await pg.goto(BASE+"elkatib?type_act=18&page=clause&modele=738",wait_until="networkidle")
        r=await pg.evaluate("""()=>{
          const mods=Array.from(document.querySelectorAll('.modal')).map(m=>({id:m.id, title:(m.querySelector('.modal-title')||{}).innerText||'', inputs:m.querySelectorAll('input,select,textarea').length}));
          const hits=Array.from(document.querySelectorAll('a,button,label,span,th,td,h3,h4,.panel-title,legend')).map(e=>(e.innerText||'').trim()).filter(t=>/متغير|استمارة|حاضن|حقل|ربط/.test(t) && t.length<60);
          const sel=Array.from(new Set(hits));
          const vf=Array.from(document.querySelectorAll('select,input')).filter(e=>/var|mot|field/i.test(e.name||e.id||'')).map(e=>e.name||e.id);
          return {modals: mods.filter(m=>m.id).slice(0,60), hits: sel.slice(0,40), var_fields: vf.slice(0,40)};
        }""")
        print(json.dumps(r,ensure_ascii=False,indent=1)[:5000])
        await b.close()
asyncio.run(main())
