import asyncio, os, json, collections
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
        res={}
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle"); await pg.wait_for_timeout(800)
        res["depot_rows"]=await pg.evaluate("""()=>{
          const tb=document.querySelector('table'); if(!tb) return null;
          const rows=Array.from(tb.querySelectorAll('tbody tr'));
          const labels=new Map();
          rows.forEach(tr=>tr.querySelectorAll('.label,.badge,span[class*=label],span[class*=badge]').forEach(e=>{const t=(e.innerText||'').trim(); if(t) labels.set(t,(labels.get(t)||0)+1);}));
          const actions=new Map();
          rows.forEach(tr=>tr.querySelectorAll('a,button').forEach(e=>{const t=(e.innerText||e.getAttribute('title')||'').trim().slice(0,25); if(t) actions.set(t,(actions.get(t)||0)+1);}));
          return {rows: rows.length, labels: Array.from(labels.entries()).slice(0,25), actions: Array.from(actions.entries()).sort((a,b)=>b[1]-a[1]).slice(0,25)};
        }""")
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle")
        res["tabs_or_sections"]=await pg.evaluate("""()=>Array.from(document.querySelectorAll('h3,h4,.panel-heading,.panel-title,.nav-tabs a,.tab-pane h4')).map(e=>(e.innerText||'').replace(/\\s+/g,' ').trim().slice(0,70)).filter(x=>x).slice(0,30)""")
        for path in ["lafiche?page=detail_depot2&id=303"]:
            await pg.goto(BASE+path,wait_until="networkidle"); await pg.wait_for_timeout(600)
            res["detail_sections"]=await pg.evaluate("""()=>Array.from(document.querySelectorAll('.panel-heading,.panel-title,h4,h3')).map(e=>(e.innerText||'').replace(/\\s+/g,' ').trim().slice(0,60)).filter(x=>x).slice(0,40)""")
            res["detail_status_words"]=await pg.evaluate("""()=>{const t=document.body.innerText; return ['محجوز','مسودة','موعد','مودع','مفهرس','مُفهرس','مُسجل','مسجل','مشهر','مُعتمد','معتمد','ملغى','ملغي','مفسوخ','جاهز','ناقص','مكتمل','تم التوقيع','تحت التحرير','مُحرر','محرر'].map(w=>[w,(t.split(w).length-1)]).filter(x=>x[1]>0);}""")
        json.dump(res,open("logs/states.json","w"),ensure_ascii=False,indent=1)
        print(json.dumps(res,ensure_ascii=False,indent=1)[:5000])
        await b.close()
asyncio.run(main())
