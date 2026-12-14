import asyncio, os, re
from playwright.async_api import async_playwright
BASE="https://app.localnotaire.com/"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        pg=await (await b.new_context(locale="ar-DZ")).new_page()
        await pg.goto(BASE+"login?from=%2Findex.php",wait_until="networkidle")
        await pg.fill("#username",os.environ.get("LN_USER","0005")); await pg.fill("#login_password",os.environ["LN_PASS"])
        await pg.click("label.fancy-checkbox"); await pg.click("button.btn-auth"); await pg.wait_for_load_state("networkidle")
        await pg.goto(BASE+"lafiche?page=depotacte",wait_until="networkidle")
        h=await pg.content()
        for m in re.finditer(r"modal_new_depot|new_depot|depot_new|nouveau",h):
            s=h[max(0,m.start()-160):m.end()+60].replace("\n"," ")
            print("..",re.sub(r"\s+"," ",s)[:240]); 
        print("count", len(re.findall("modal_new_depot",h)))
        await b.close()
asyncio.run(main())
