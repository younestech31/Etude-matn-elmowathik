import asyncio, json, os, re, collections
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def login(pg):
    await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
    await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
    await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
async def main():
    res={}
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")
        pg=await ctx.new_page(); await login(pg)
        await pg.goto(BASE+"elkatib?page=clause",wait_until="networkidle")
        rows=await pg.evaluate("""()=>Array.from(document.querySelectorAll('table tbody tr')).map(tr=>Array.from(tr.querySelectorAll('td')).map(c=>(c.innerText||'').trim()))""")
        counts=[int(r[2]) for r in rows if len(r)>2 and r[2].isdigit()]
        res["types_total"]=len(counts); res["types_with_models"]=sum(1 for c in counts if c>0)
        res["models_total"]=sum(counts); res["max_models_one_type"]=max(counts)
        res["hist"]=dict(collections.Counter(min(c,5) for c in counts))
        # model rows for type 18 (بيع عقار) - read-only list
        await pg.goto(BASE+"elkatib?type_act=18&page=clause",wait_until="networkidle")
        mrows=await pg.evaluate("""()=>Array.from(document.querySelectorAll('.panel,.well,div')).filter(d=>/نص أصلي|قالب|نموذج/.test(d.innerText||'') && (d.innerText||'').length<200 && d.children.length<8 && d.querySelector('button,a')).slice(0,30).map(d=>(d.innerText||'').replace(/\\s+/g,' ').trim())""")
        res["type18_model_rows"]=list(dict.fromkeys(mrows))[:15]
        await pg.screenshot(path="shots/SCR-041-sale-models.png")
        # open first model editor (تعديل) to count placeholder shapes only; NO save
        edit=pg.locator("button:has-text('تعديل'), a:has-text('تعديل')").first
        try:
            await edit.click(timeout=5000)
            await pg.wait_for_timeout(2500)
            shapes=await pg.evaluate("""()=>{
              const ta=document.querySelector('#note-content') || document.querySelector('textarea[name=\"note-content\"]');
              const cm=(document.querySelector('.CodeMirror')||{}).CodeMirror;
              const c = cm? cm.getValue() : (ta? ta.value : '');
              const br=(c.match(/\\[[^\\]\\n]{1,40}\\]/g)||[]);
              const mu=(c.match(/\\{\\{[^}\\n]{1,40}\\}\\}/g)||[]);
              const dl=(c.match(/\\$\\{[^}\\n]{1,40}\\}/g)||[]);
              const uniq=a=>Array.from(new Set(a)).slice(0,60);
              return {len:c.length, brackets:br.length, brackets_unique: uniq(br), mustache: mu.length, dollar: dl.length, dollar_unique: uniq(dl).slice(0,30), has_editor: !!cm, has_ta: !!ta};
            }""")
            res["editor_shape"]=shapes
            await pg.screenshot(path="shots/SCR-042-sale-model-editor.png")
        except Exception as e:
            res["editor_error"]=str(e)[:200]
        await b.close()
    json.dump(res,open("logs/probe8.json","w"),ensure_ascii=False,indent=1)
    print(json.dumps(res,ensure_ascii=False,indent=1)[:5000])
asyncio.run(main())
