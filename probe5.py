import asyncio, json, os, re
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
        await pg.goto(BASE+"elkatib?type_act=239&page=clause",wait_until="networkidle")
        info=await pg.evaluate("""()=>{
          const ta=Array.from(document.querySelectorAll('textarea'));
          const cm=(document.querySelector('.CodeMirror')||{}).CodeMirror;
          const vals=ta.map(t=>({name:t.name||t.id,len:(t.value||'').length}));
          let content=(cm? cm.getValue(): (document.querySelector('#note-content')||{}).value)||'';
          const toks=(content.match(/\\[[^\\]\\n]{1,40}\\]/g)||[]);
          const mustache=(content.match(/\\{\\{[^}]{1,40}\\}\\}/g)||[]);
          const dollar=(content.match(/\\$\\{[^}]{1,40}\\}/g)||[]);
          const cnt={}; toks.forEach(t=>cnt[t]=(cnt[t]||0)+1);
          return {textareas:vals, editor: cm?'codemirror':(document.querySelector('.EasyMDEContainer')?'easymde':'none'),
                  content_len: content.length, bracket_count: toks.length, bracket_unique: Object.keys(cnt).length,
                  bracket_top: Object.entries(cnt).sort((a,b)=>b[1]-a[1]).slice(0,25).map(x=>x[0]),
                  mustache: mustache.length, dollar: dollar.length,
                  scripts_editors: Array.from(document.querySelectorAll('script[src]')).map(s=>s.getAttribute('src')).filter(s=>/mde|easy|tiny|ckeditor|summernote|codemirror/i.test(s))};
        }""")
        print(json.dumps(info,ensure_ascii=False,indent=1))
        await pg.screenshot(path="shots/SCR-031-clause-editor.png")
        await b.close()
asyncio.run(main())
