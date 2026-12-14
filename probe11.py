import asyncio, json, os, re, collections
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
        await pg.goto(BASE+"elkatib?type_act=18&page=clause&modele=738",wait_until="networkidle")
        await pg.wait_for_timeout(1500)
        d=await pg.evaluate("""()=>{
          const txt=document.body.innerText||'';
          const br=txt.match(/\\[[^\\]\\n]{1,40}\\]/g)||[];
          const dl=txt.match(/\\$\\{[^}\\n]{1,40}\\}/g)||[];
          const mu=txt.match(/\\{\\{[^}\\n]{1,40}\\}\\}/g)||[];
          const cnt={}; br.forEach(t=>cnt[t]=(cnt[t]||0)+1);
          const titles=Array.from(document.querySelectorAll('h3,h4,h5,.clause-title,.panel-title,strong')).map(e=>(e.innerText||'').trim()).filter(x=>x&&x.length<60);
          const edit=Array.from(document.querySelectorAll('textarea,[contenteditable]')).length;
          const cm=!!document.querySelector('.CodeMirror');
          const cmv=(document.querySelector('.CodeMirror')||{}).CodeMirror;
          let cmBr=0; if(cmv){ const s=cmv.getValue(); cmBr=(s.match(/\\[[^\\]\\n]{1,40}\\]/g)||[]).length; }
          return {bracket_total: br.length, bracket_unique_n: Object.keys(cnt).length,
            bracket_top: Object.entries(cnt).sort((a,b)=>b[1]-a[1]).slice(0,30).map(x=>[x[0],x[1]]),
            dollar: dl.length, mustache: mu.length, editors: edit, codemirror: cm, cm_brackets: cmBr,
            titles_n: titles.length, title_samples_len: titles.slice(0,12).map(t=>t.length),
            body_len: txt.length};
        }""")
        res["model_738"]=d
        await pg.screenshot(path="shots/SCR-043-model-738.png")
        await b.close()
    json.dump(res,open("logs/probe11.json","w"),ensure_ascii=False,indent=1)
    print(json.dumps(res,ensure_ascii=False,indent=1)[:4000])
asyncio.run(main())
