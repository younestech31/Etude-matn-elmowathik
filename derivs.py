import asyncio, os, json
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
JS="""(id)=>{const m=document.getElementById(id); if(!m) return null;
 return Array.from(m.querySelectorAll('input,select,textarea')).filter(e=>e.name||e.id).map(e=>{
   let lab=''; if(e.id){const l=document.querySelector('label[for="'+e.id+'"]'); if(l) lab=l.innerText;}
   if(!lab){const g=e.closest('.form-group,.row,td'); if(g){const l=g.querySelector('label,th,.control-label'); if(l) lab=l.innerText;}}
   return {n:e.name||e.id, t:e.type||e.tagName.toLowerCase(), l:(lab||'').replace(/\\s+/g,' ').trim().slice(0,50), opts: e.tagName==='SELECT'? Array.from(e.options).map(o=>o.text.trim()).slice(0,8):undefined};
 }).filter(x=>x.t!=='hidden');}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(viewport={"width":1440,"height":900},locale="ar-DZ")
        pg=await ctx.new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=detail_depot2&id=303",wait_until="networkidle"); await pg.wait_for_timeout(600)
        res={}
        for mid in ["modal_situation_fiscale","print_information","print_ficheversment","wasl_information","new_wasl","ModalWasaya","new_act_modele","modal_new_depot","mergeReceptionModal","gen_files_archive","modal_situation_fisc","ChahrAddCheque"]:
            res[mid]=await pg.evaluate(JS,mid)
        json.dump(res,open("logs/derivative_forms.json","w"),ensure_ascii=False,indent=1)
        for k,v in res.items(): print(k, None if v is None else [x['n']+('|'+x['l'] if x['l'] else '') for x in v][:30])
        await b.close()
asyncio.run(main())
