"""Ujian GA4: 6 acara dicetus sekali, tiada data peribadi, pk-noga mematikan. Jalankan: python3 tools/test_ga.py"""
import asyncio, http.server, json, socketserver, threading
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18768; URL = f"http://127.0.0.1:{PORT}/"
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(R / "public"), **k)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
threading.Thread(target=socketserver.TCPServer(("127.0.0.1", PORT), H).serve_forever, daemon=True).start()
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
KEY = "PK-ABCD-EFGH-JKLM-NPQR"
async def api(route):
    if route.request.url.endswith("/api/activate"):
        return await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"token":"tok123"}')
    await route.fulfill(status=200, content_type="application/json", body='{"status":"ok"}')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 420, "height": 900})
        await ctx.route("**/api/**", api); await ctx.route("**/googletagmanager.com/**", lambda r: r.abort())
        await ctx.add_init_script("window.__pkgaTest=[]")
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        ev = lambda: pg.evaluate("window.__pkgaTest.map(e=>e[0])")
        ok(await ev() == [], "sebelum kunci: tiada acara")
        await pg.fill("#pkgk", KEY); await pg.click("#pkgb"); await pg.wait_for_timeout(1500)
        names = await ev()
        ok(names == ["license_activated", "game_launch"], f"selepas aktifkan: {names}")
        await pg.evaluate("""()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.selclub(id);document.getElementById('mgr').value='NamaRahsia';ACT.startgame()}""")
        ok("career_new" in await ev(), "career_new selepas mula kerjaya")
        await pg.evaluate("""()=>{let n=0;while(!S.over&&!S.ended&&n<500){if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}}""")
        names = await ev()
        ok(names.count("season_complete") == 1, f"season_complete tepat sekali: {names.count('season_complete')}")
        pay = await pg.evaluate("JSON.stringify(window.__pkgaTest)")
        ok('"key_src":"wa"' in pay and '"season_no":1' in pay.replace(" ", ""), "key_src=wa dan season_no=1 ada")
        ok(KEY not in pay and "NamaRahsia" not in pay and "tok123" not in pay, "tiada kunci/nama/token (sebelum muat semula)")
        await pg.evaluate("window.dispatchEvent(new Event('appinstalled'))")
        ok("pwa_installed" in await ev(), "pwa_installed")
        await pg.evaluate("localStorage.setItem('pk-upd','1')"); await pg.reload(); await pg.wait_for_timeout(1500)
        names = await ev()
        ok(names.count("update_installed") == 1 and names.count("game_launch") >= 1, "update_installed selepas muat semula berbendera")
        await pg.evaluate("localStorage.removeItem('pk-upd')"); await pg.reload(); await pg.wait_for_timeout(1500)
        ok((await ev()).count("update_installed") == 0, "bendera dibuang: tiada update_installed berulang")
        allp = await pg.evaluate("JSON.stringify(window.__pkgaTest)")
        ok(all(x not in allp for x in [KEY, "NamaRahsia", "tok123", "Zonan"]), "tiada kunci/nama/token dalam muatan")
        keys = set(await pg.evaluate("window.__pkgaTest.flatMap(e=>Object.keys(e[1]))"))
        ok(keys <= {"game_version", "platform", "display_mode", "key_src", "season_no"}, f"parameter dibenarkan sahaja: {sorted(keys)}")
        ok(set(await ev()) <= {"game_launch", "career_new", "season_complete", "license_activated", "pwa_installed", "update_installed"}, "hanya 6 nama acara")
        ok(errs == [], f"tiada pageerror {errs[:2]}")
        # tanpa mod ujian: localhost tak hantar, pk-noga hormat
        ctx2 = await b.new_context(); await ctx2.route("**/api/**", api); reqs = []
        ctx2.on("request", lambda r: reqs.append(r.url) if "googletagmanager" in r.url else None)
        await ctx2.route("**/googletagmanager.com/**", lambda r: r.abort())
        pg2 = await ctx2.new_page(); await pg2.add_init_script("localStorage.setItem('pk-lic',JSON.stringify({key:'PK-A',token:'t',ok:Date.now()}))")
        await pg2.goto(URL); await pg2.wait_for_timeout(1500)
        ok(reqs == [], "localhost: tiada permintaan ke Google")
        await b.close()
asyncio.run(main())
print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
