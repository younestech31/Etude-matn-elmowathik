import asyncio, json, os
from playwright.async_api import async_playwright

BASE = "https://app.localnotaire.com/"
# READ-ONLY: reads DOM field names + labels (never values, never submits).
FIELDS_JS = """() => {
  const out = [];
  document.querySelectorAll('input,select,textarea').forEach(e => {
    if (!e.name && !e.id) return;
    if (e.type === 'hidden' && !e.name) return;
    let lab = '';
    if (e.id) { const l = document.querySelector('label[for="'+e.id+'"]'); if (l) lab = l.innerText; }
    if (!lab) { const g = e.closest('.form-group,.row,td,.input-group'); if (g) { const l = g.querySelector('label,th,.control-label'); if (l) lab = l.innerText; } }
    const modal = e.closest('.modal'); 
    out.push({name: e.name, id: e.id, type: e.type || e.tagName.toLowerCase(),
      label: (lab||'').replace(/\\s+/g,' ').trim().slice(0,60),
      in_modal: modal ? (modal.id || 'modal') : '',
      options: e.tagName === 'SELECT' ? Array.from(e.options).slice(0,12).map(o=>o.text.trim().slice(0,40)) : undefined});
  });
  return out;
}"""

async def login(pg):
    await pg.goto(BASE + "login?from=%2Findex.php", wait_until="networkidle")
    await pg.fill("#username", os.environ.get("LN_USER", "0005"))
    await pg.fill("#login_password", os.environ["LN_PASS"])
    await pg.click("label.fancy-checkbox")
    await pg.click("button.btn-auth")
    await pg.wait_for_load_state("networkidle")

async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, locale="ar-DZ")
        pg = await ctx.new_page()
        await login(pg)

        # A. clause table: row link targets (structure only)
        await pg.goto(BASE + "elkatib?page=clause", wait_until="networkidle")
        rows = await pg.evaluate("""() => Array.from(document.querySelectorAll('table tbody tr')).slice(0,400).map(tr=>{
            const a = tr.querySelector('a[href]'); const oc = tr.getAttribute('onclick') || (tr.querySelector('[onclick]')||{}).getAttribute?.('onclick') || '';
            return {href: a ? a.getAttribute('href') : '', onclick: (oc||'').slice(0,120), cells: Array.from(tr.querySelectorAll('td')).map(c=>(c.innerText||'').trim().slice(0,40)).slice(0,3)};
        })""")
        res["clause_rows_sample"] = rows[:4]
        res["clause_rows_with_href"] = sum(1 for r in rows if r["href"])
        res["clause_rows_with_onclick"] = sum(1 for r in rows if r["onclick"])

        # B. lafiche (daily index page): field inventory of hidden forms (names+labels)
        await pg.goto(BASE + "lafiche", wait_until="networkidle")
        res["lafiche_fields"] = await pg.evaluate(FIELDS_JS)
        await pg.screenshot(path="shots/SCR-020-lafiche-index.png")

        # C. clause types: fetch the first clause-type link if present (read-only GET)
        href = next((r["href"] for r in rows if r["href"]), "")
        if href:
            await pg.goto(BASE + href.lstrip("/"), wait_until="networkidle")
            res["clause_detail_url"] = href
            res["clause_detail_fields"] = await pg.evaluate(FIELDS_JS)
            res["clause_detail_brackets_sample"] = await pg.evaluate(
                "() => (document.body.innerText.match(/\\[[^\\]\\n]{2,40}\\]/g)||[]).slice(0,15)")
            await pg.screenshot(path="shots/SCR-030-clause-detail.png")
        await b.close()
    json.dump(res, open("logs/probe4.json", "w"), ensure_ascii=False, indent=1)
    print("clause rows:", len(rows), "href:", res["clause_rows_with_href"], "onclick:", res["clause_rows_with_onclick"])
    print("clause sample:", res["clause_rows_sample"][:2])
    print("lafiche fields:", len(res["lafiche_fields"]))
    print("detail url:", res.get("clause_detail_url"), "fields:", len(res.get("clause_detail_fields", [])))
    print("brackets:", res.get("clause_detail_brackets_sample"))

asyncio.run(main())
