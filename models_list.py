import asyncio, os, json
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
        await pg.goto(BASE+"elkatib?type_act=18&page=clause",wait_until="networkidle")
        await pg.wait_for_timeout(1000)
        r=await pg.evaluate("""()=>{
          const tb=Array.from(document.querySelectorAll('table')).find(t=>/عدد البنود/.test(t.innerText||''));
          const rows=Array.from(tb.querySelectorAll('tbody tr')).map(tr=>(tr.querySelector('a[href]')||{}).getAttribute?.('href')||'');
          const info=Array.from(document.querySelectorAll('.dataTables_info,.dataTables_paginate,.pagination,.paginate_button,[class*=paginat]')).map(e=>(e.innerText||'').trim().slice(0,80)).filter(x=>x);
          const wrap=tb.closest('.dataTables_wrapper,.table-responsive,div');
          const hidden=Array.from(tb.querySelectorAll('tr')).filter(tr=>getComputedStyle(tr).display==='none').length;
          const ths=Array.from(tb.querySelectorAll('thead th')).map(t=>t.innerText.trim());
          const tbodies=tb.querySelectorAll('tbody').length;
          return {rows_n: rows.length, hrefs: rows.filter(x=>x).length, hidden_rows: hidden, info, tbodies, ths, sample: rows.slice(0,12).map(x=>x.replace(/.*modele=/,'')), total_trs: tb.querySelectorAll('tr').length};
        }""")
        print(json.dumps(r,ensure_ascii=False,indent=1))
        await b.close()
asyncio.run(main())
