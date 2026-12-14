import asyncio, os, json, re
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
          const t=document.body.innerText.replace(/\\s+/g,' ');
          const i=t.indexOf('AUDIT-TEST');
          const words=['ملف ناقص','مسجل','موعد','لم تتم برمجة','لم يتم استلام','الحالة','تحرير العقد','فهرسة العقد','حفظ الموعد'].map(w=>[w,t.split(w).length-1]);
          const btns=Array.from(document.querySelectorAll('a,button')).filter(e=>e.offsetParent!==null).map(e=>(e.innerText||'').trim()).filter(x=>x&&x.length<35);
          const uniq=[...new Set(btns)].slice(0,50);
          return {tag_count:t.split('AUDIT-TEST').length-1, words, buttons: uniq, sample_state: i>=0? t.slice(Math.max(0,i-60),i+120):''};
        }""")
        print(json.dumps(r,ensure_ascii=False,indent=1)[:3500])
        await pg.screenshot(path="shots/TEST-05-record-364.png")
        await b.close()
asyncio.run(main())
