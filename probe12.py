import asyncio, json, os, re, collections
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
        await pg.wait_for_timeout(1500)
        d=await pg.evaluate("""()=>{
          const all=[];
          document.querySelectorAll('.CodeMirror').forEach(c=>{ if(c.CodeMirror) all.push(c.CodeMirror.getValue()); });
          document.querySelectorAll('textarea').forEach(t=>{ if(t.value) all.push(t.value); });
          const s=all.join('\\n');
          const br=s.match(/\\[[^\\]\\n]{1,40}\\]/g)||[];
          const cnt={}; br.forEach(t=>cnt[t]=(cnt[t]||0)+1);
          const sh=(s.match(/\\[[^\\]\\n]{0,40}\\]/g)||[]).length;
          const dl=s.match(/\\$\\{[^}\\n]{1,40}\\}/g)||[];
          const mu=s.match(/\\{\\{[^}\\n]{1,40}\\}\\}/g)||[];
          const blk=s.match(/\\$\\{block\\}|\\$\\{titre\\}|\\$\\{clause\\}/g)||[];
          const gender=(s.match(/\\(ة\\)|\\(ه\\)|\\(ين\\)|المؤنث|المذكر|\\/ـة|ـة\\b/g)||[]).length;
          return {sources: all.length, chars: s.length, brackets: br.length, unique: Object.keys(cnt).length,
             top: Object.entries(cnt).sort((a,b)=>b[1]-a[1]).slice(0,40).map(x=>x[0]+' x'+x[1]),
             dollar: dl.length, dollar_sample: Array.from(new Set(dl)).slice(0,10), mustache: mu.length, block_tokens: blk.length, gender_markers: gender};
        }""")
        print(json.dumps(d,ensure_ascii=False,indent=1)[:4500])
        await b.close()
asyncio.run(main())
