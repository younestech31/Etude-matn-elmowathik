import asyncio, os, json, collections
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def main():
    res={}
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")
        pg=await ctx.new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        for key,path in [("regesdact","regesdact_2"),("chahr","chahr_2"),("archive","archive"),("archive_etat","archive?page=etat"),("archive_quick","archive?page=quick")]:
            await pg.goto(BASE+path,wait_until="networkidle"); await pg.wait_for_timeout(700)
            res[key]=await pg.evaluate("""()=>{
              const tbs=Array.from(document.querySelectorAll('table'));
              const heads=Array.from(document.querySelectorAll('h1,h2,h3,h4,.panel-title')).map(e=>(e.innerText||'').replace(/\\s+/g,' ').trim()).filter(x=>x&&x.length<90);
              const tables=tbs.slice(0,3).map(t=>({headers:Array.from(t.querySelectorAll('thead th')).map(x=>x.innerText.trim()).filter(x=>x).slice(0,10), rows:t.querySelectorAll('tbody tr').length}));
              const labels=new Map();
              tbs.forEach(t=>t.querySelectorAll('.label,.badge').forEach(e=>{const s=(e.innerText||'').trim(); if(s&&s.length<40) labels.set(s,(labels.get(s)||0)+1);}));
              const tabs=Array.from(document.querySelectorAll('.nav-tabs a,.nav-pills a')).map(a=>(a.innerText||'').trim()).filter(x=>x);
              return {heads: Array.from(new Set(heads)).slice(0,20), tables, status_labels: Array.from(labels.entries()).slice(0,25), tabs};
            }""")
            print(key, json.dumps(res[key],ensure_ascii=False)[:900], flush=True)
        json.dump(res,open("logs/cycle.json","w"),ensure_ascii=False,indent=1)
        await b.close()
asyncio.run(main())
