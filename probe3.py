import asyncio, json, os, re, sys
from playwright.async_api import async_playwright

BASE = "https://app.localnotaire.com/"
# READ-ONLY. Navigates GET pages and extracts structure. Never clicks save/index/delete/AI.
FORBIDDEN = re.compile(r"حفظ|فهرسة|حذف|إرسال|اعتماد|توليد|ذكاء|تسجيل الصك|إيداع|OCR|تحليل", re.I)

async def login(pg):
    await pg.goto(BASE + "login?from=%2Findex.php", wait_until="networkidle")
    await pg.fill("#username", os.environ.get("LN_USER", "0005"))
    await pg.fill("#login_password", os.environ["LN_PASS"])
    await pg.click("label.fancy-checkbox")
    await pg.click("button.btn-auth")
    await pg.wait_for_load_state("networkidle")

STRUCT = """() => {
  const q = s => Array.from(document.querySelectorAll(s));
  const t = e => (e.innerText||'').replace(/\\s+/g,' ').trim().slice(0,60);
  const tables = q('table').map(tb => ({
     headers: q('thead th', tb).map(t).filter(x=>x),
     rows: q('tbody tr', tb).length }));
  const actions = q('button,a.btn,input[type=button],input[type=submit]').map(e => ({
     t: t(e), oc: (e.getAttribute('onclick')||'').slice(0,80), href:(e.getAttribute('href')||'').slice(0,80) })).filter(x=>x.t);
  const tabs = q('.nav-tabs a,.nav-pills a').map(t).filter(x=>x);
  const heads = q('h1,h2,h3,h4,.panel-title,legend').map(t).filter(x=>x).slice(0,25);
  const selects = q('select').map(s => ({name:s.name||s.id, n:s.options.length}));
  const hid = q('input[type=hidden]').length;
  return {tables, actions, tabs, heads, selects, hidden_inputs: hid};
}"""

async def main():
    targets = sys.argv[1:]
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, locale="ar-DZ")
        pg = await ctx.new_page()
        await login(pg)
        for i, t in enumerate(targets):
            await pg.goto(BASE + t, wait_until="networkidle")
            await pg.wait_for_timeout(500)
            d = await pg.evaluate(STRUCT)
            d["actions_filtered"] = [a for a in d["actions"] if not FORBIDDEN.search(a["t"])]
            d["actions_blocked"] = [a["t"] for a in d["actions"] if FORBIDDEN.search(a["t"])]
            del d["actions"]
            out[t] = d
            print("==", t, "| tables:", [(x["headers"][:8], x["rows"]) for x in d["tables"]][:2])
            print("   tabs:", d["tabs"], "| heads:", d["heads"][:10])
            print("   actions:", [a["t"] for a in d["actions_filtered"]][:25])
            print("   blocked(not clicked):", d["actions_blocked"][:10])
            await pg.screenshot(path=f"shots/P3-{i:02d}.png")
        await b.close()
    json.dump(out, open("logs/probe3.json", "w"), ensure_ascii=False, indent=1)

asyncio.run(main())
