import os
import asyncio, json, re
from playwright.async_api import async_playwright

BASE = "https://app.localnotaire.com/"

async def login(pg):
    await pg.goto(BASE + "login?from=%2Findex.php", wait_until="networkidle")
    await pg.fill("#username", os.environ.get("LN_USER","0005"))
    await pg.fill("#login_password", os.environ["LN_PASS"])
    await pg.click("label.fancy-checkbox")
    await pg.click("button.btn-auth")
    await pg.wait_for_load_state("networkidle")

async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, locale="ar-DZ")
        pg = await ctx.new_page()
        await login(pg)

        # 1. Template page: placeholder syntax actually present in the HTML (read-only)
        await pg.goto(BASE + "elkatib?page=templates", wait_until="networkidle")
        html = await pg.content()
        toks = re.findall(r"\$\{[^}]{1,60}\}", html)
        out["template_tokens_in_page"] = sorted(set(toks))[:120]
        out["template_token_count"] = len(toks)
        out["has_double_brace"] = len(re.findall(r"\{\{[^}]{1,60}\}\}", html))
        out["has_bracket_var"] = len(re.findall(r"\[[^\]\n]{2,40}\]", html))
        rows = await pg.evaluate("""() => Array.from(document.querySelectorAll('table tr')).slice(0,40).map(tr =>
            Array.from(tr.querySelectorAll('td,th')).map(c=>(c.innerText||'').replace(/\\s+/g,' ').trim().slice(0,60)).filter(x=>x))""")
        out["template_rows_sample"] = [r for r in rows if r][:12]

        # 2. type_actes: first rows (public legal type names + fee pattern text)
        await pg.goto(BASE + "lafiche?page=type_actes", wait_until="networkidle")
        rows = await pg.evaluate("""() => Array.from(document.querySelectorAll('table tbody tr')).slice(0,300).map(tr =>
            Array.from(tr.querySelectorAll('td')).map(c=>(c.innerText||'').replace(/\\s+/g,' ').trim().slice(0,90)))""")
        out["type_actes_rows_n"] = len(rows)
        out["type_actes_sample"] = rows[:6]
        out["type_actes_pattern_counts"] = {}
        for r in rows:
            s = " | ".join(r)
            for k in ["ثابت", "نسبي", "مُعفى", "معفى", "لا يشهر", "لا تودع", "تودع"]:
                if k in s:
                    out["type_actes_pattern_counts"][k] = out["type_actes_pattern_counts"].get(k, 0) + 1

        # 3. Deposit list: structure only (no personal values)
        await pg.goto(BASE + "lafiche?page=depotacte", wait_until="networkidle")
        info = await pg.evaluate("""() => {
          const t = document.querySelector('table'); if(!t) return null;
          const ths = Array.from(t.querySelectorAll('thead th')).map(c=>(c.innerText||'').trim().slice(0,40));
          const first = t.querySelector('tbody tr');
          const cells = first ? Array.from(first.querySelectorAll('td')).map(c=>(c.innerText||'').replace(/\\s+/g,' ').trim().slice(0,30)) : [];
          const ids = Array.from(document.querySelectorAll('a[href*="detail_depot"]')).map(a=>a.getAttribute('href')).slice(0,3);
          const statuses = Array.from(new Set(Array.from(document.querySelectorAll('.label,.badge,span.label')).map(e=>(e.innerText||'').trim()).filter(x=>x))).slice(0,30);
          return {ths, rows: t.querySelectorAll('tbody tr').length, first_cells_masked: cells.map(x=>/\\d{6,}|@|\\d{9,}/.test(x)?'[masked]':x), detail_hrefs: ids, statuses};
        }""")
        out["depot_list"] = info

        # 4. Detail page of a deposit file (read-only) - structure only
        if info and info.get("detail_hrefs"):
            href = info["detail_hrefs"][0]
            await pg.goto(BASE + href.lstrip("/"), wait_until="networkidle")
            out["detail_url_pattern"] = re.sub(r"id=\d+", "id=<N>", href)
            d = await pg.evaluate("""() => ({
              h: Array.from(document.querySelectorAll('h1,h2,h3,h4,legend,.panel-title')).map(e=>(e.innerText||'').trim().slice(0,50)).filter(x=>x).slice(0,30),
              labels: Array.from(document.querySelectorAll('label')).map(e=>(e.innerText||'').trim().slice(0,40)).filter(x=>x).slice(0,80),
              buttons: Array.from(document.querySelectorAll('button,a.btn')).map(e=>(e.innerText||'').trim().slice(0,40)).filter(x=>x).slice(0,50),
              tabs: Array.from(document.querySelectorAll('.nav-tabs a')).map(e=>(e.innerText||'').trim().slice(0,40)),
              select_count: document.querySelectorAll('select').length
            })""")
            out["detail"] = d
            await pg.screenshot(path="shots/SCR-010-depot-detail.png")

        await pg.goto(BASE + "lafiche?page=depotacte", wait_until="networkidle")
        await pg.screenshot(path="shots/SCR-011-depot-list.png")
        await b.close()
    json.dump(out, open("logs/probe2.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1)[:9000])

asyncio.run(main())
