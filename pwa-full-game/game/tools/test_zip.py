"""Ujian zip itch 2.11.2: dibuka dari file://, CORS sebenar ke pelayan ujian (kod lic.mts dan cors.mts sebenar).
Jalankan: python3 tools/test_zip.py  (perlu `python3 tools/build.py` dahulu)"""
import asyncio, json, subprocess, sys, time, urllib.request, zipfile
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent
GOOD = "htYoAChPEDTdOutxZZFYuWLW4ydKCysqaEwB83KU"; PORT = 18771
GAME_URL = "https://pengurus-kampung-full-game.netlify.app"
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
ZIP = next((R / "dist").glob("pengurus-kampung-*-itch.zip"))
with zipfile.ZipFile(ZIP) as z:
    names = sorted(z.namelist()); html = z.read("index.html").decode(); baca = z.read("BACA-DULU.txt").decode()
ok(names == ["BACA-DULU.txt", "index.html"], f"zip hanya ada index.html dan BACA-DULU.txt: {names}")
ok("Versi 2.13.1" in html and "b2B05" in html, "versi 2.13.1 dalam zip")
ok(html.count(f",API='{GAME_URL}'") == 1 and "MODE='zip'" in html, "zip: API alamat penuh dan MODE zip")
ok("googletagmanager" not in html and "serviceWorker.register" not in html and "manifest.webmanifest" not in html, "zip: tiada GA, service worker atau manifest")
ok("JANGAN BUKA GAME TERUS DARI APP RAR" in baca and "3 peranti" in baca and "2 peranti" not in baca, "BACA-DULU: amaran RAR dan 3 peranti")
ok("—" not in baca, "BACA-DULU tiada em dash")
D = R / "dist/test"; D.mkdir(parents=True, exist_ok=True)
(D / "index.html").write_text(html.replace(f"API='{GAME_URL}'", f"API='http://127.0.0.1:{PORT}'").replace(f"SAPI='{GAME_URL}'", f"SAPI='http://127.0.0.1:{PORT}'"), encoding="utf-8")
FILE = (D / "index.html").as_uri()
def serve(extra=None):
    p = subprocess.Popen(["node", "--experimental-strip-types", "--no-warnings", str(R / "tools/zip_api_server.mts"), str(PORT)] + (extra or []), cwd=R, stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == "siap"; return p
def state(): return json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/_state").read())
GATE = "()=>!!document.getElementById('pkgate')"
STARTED = "()=>typeof S!=='undefined'&&S!==null&&typeof UI!=='undefined'&&document.getElementById('app').innerText.length>20"
async def main():
    srv = serve()
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            async def fresh(init=None):
                ctx = await b.new_context(viewport={"width": 420, "height": 900}); pg = await ctx.new_page(); pg.errs = []; pg.reqs = []
                pg.on("pageerror", lambda e: pg.errs.append(str(e))); pg.on("request", lambda r: pg.reqs.append((r.method, r.url)))
                if init: await pg.add_init_script(init)
                return ctx, pg
            # 1. buka dari file://: pintu kunci muncul, game belum mula
            ctx, pg = await fresh(); await pg.goto(FILE); await pg.wait_for_timeout(1800)
            ok(await pg.evaluate(GATE), "file://: pintu kunci muncul")
            ok("Perlu internet sekali" in await pg.inner_text("#pkgate"), "pintu zip beritahu perlu internet sekali")
            ok(not await pg.evaluate("document.getElementById('app').innerText.length>20"), "game belum bermula di belakang pintu")
            # 2. kunci salah, kemudian betul (CORS sebenar file:// -> http)
            await pg.fill("#pkgk", "SALAHSALAHSALAHSALAHSALAH"); await pg.click("#pkgb"); await pg.wait_for_timeout(900)
            t = await pg.inner_text("#pkge"); ok("tak dikenali" in t, f"kunci salah ditolak melalui CORS: {t[:40]}")
            await pg.fill("#pkgk", f"https://zonan540.itch.io/pengurus-kampung/download/{GOOD}"); await pg.click("#pkgb"); await pg.wait_for_timeout(1800)
            ok(not await pg.evaluate(GATE) and await pg.evaluate(STARTED), "kunci betul: pintu hilang dan game bermula")
            ok(json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/_opts").read())["opts"] >= 1, "pelayar hantar preflight OPTIONS dan server jawab dengan CORS")
            await pg.wait_for_timeout(3200)
            sj = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/_stats").read()); sl = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/_statlog").read())
            ok(sj and sj["via"]["zip"] == 1 and sum(d["open"] for d in sj["days"].values()) == 1, f"zip: penanda aktif sampai ke server melalui CORS sebenar: {sj and sj['via']}")
            ok(sl and sl[0]["ct"].startswith("text/plain") and sl[0]["ok"], f"zip: stat guna text/plain (tiada preflight tambahan): {sl[:1]}")
            ok(await pg.evaluate("!!document.getElementById('pkstatn')"), "zip: notis privasi muncul")
            st = [x for x in state() if x.get("devices") is not None]; ok(len(st) == 1 and st[0]["devices"][0].get("via") == "zip", f"server catat aktivasi zip: {st[0]['devices'][0].get('via')}")
            ok(not any("googletagmanager" in u for _, u in pg.reqs), "tiada permintaan GA4 dari zip")
            ok(await pg.evaluate("!(navigator.serviceWorker&&navigator.serviceWorker.controller)"), "tiada service worker mengawal zip")
            ok(not pg.errs, f"tiada ralat JS: {pg.errs[:2]}")
            # 3. muat semula (offline): terus main tanpa pintu
            await ctx.set_offline(True); await pg.reload(); await pg.wait_for_timeout(1800)
            ok(not await pg.evaluate(GATE) and await pg.evaluate(STARTED), "muat semula tanpa internet: terus main")
            await ctx.set_offline(False)
            # 4. kunci dimatikan di server: semakan harian menutup game tapi save tak dipadam
            await pg.evaluate("()=>{const l=JSON.parse(localStorage.getItem('pk-lic'));l.ok=Date.now()-3*864e5;localStorage.setItem('pk-lic',JSON.stringify(l))}")
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/_revoke"); await pg.reload(); await pg.wait_for_timeout(2200)
            ok(await pg.evaluate(GATE) and "dimatikan" in await pg.inner_text("#pkgate"), "kunci dimatikan: skrin dimatikan muncul")
            await ctx.close()
            # 5. content:// (app RAR): disekat dengan arahan jelas, tiada skrin 'tak dapat dimuat' menutupnya selepas 16 saat
            ctx, pg = await fresh("window.__pkProtoTest='content:'"); await pg.goto(FILE); await pg.wait_for_timeout(1500)
            tx = await pg.inner_text("#pkgate") if await pg.evaluate(GATE) else ""
            ok("Extract zip dulu" in tx and "index.html" in tx and "app RAR" in tx, "content://: arahan ekstrak zip yang jelas")
            ok("pengurus-kampung-full-game.netlify.app" in tx, "content://: tawar pautan PWA sebagai alternatif")
            ok("pkgk" not in await pg.evaluate("document.getElementById('pkgate').innerHTML"), "content://: tiada ruang masuk kunci (disekat sepenuhnya)")
            await pg.wait_for_timeout(16500)
            ok(await pg.evaluate("!document.getElementById('pkfail')") and await pg.evaluate(GATE), "content://: selepas 16 saat skrin ekstrak masih di atas, tiada 'tak dapat dimuat'")
            ok(not await pg.evaluate("document.getElementById('app').innerText.length>20"), "content://: game tak dimulakan")
            await ctx.close()
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/_reset")
            # 6. pintu kunci biasa pun tak ditutup skrin 'tak dapat dimuat' selepas 16 saat
            ctx, pg = await fresh(); await pg.goto(FILE); await pg.wait_for_timeout(16500)
            ok(await pg.evaluate("!document.getElementById('pkfail')") and await pg.evaluate(GATE), "pintu kunci: selepas 16 saat masih terpapar, tiada 'tak dapat dimuat'")
            await pg.fill("#pkgk", GOOD); await pg.click("#pkgb"); await pg.wait_for_timeout(1800)
            ok(await pg.evaluate(STARTED), "masukkan kunci lambat (lebih 16 saat): game tetap bermula")
            await ctx.close()
            # 6b. ringkasan musim sebenar dari zip lulus pengesahan server sebenar (parseStat/recordStat)
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/_reset")
            ctx, pg = await fresh("localStorage.setItem('pk-lic',JSON.stringify({key:'PK-AAAA-BBBB-CCCC-DDDD',token:'t',ok:Date.now()}));localStorage.setItem('pk-did','device-0000000000000009');"); await pg.goto(FILE); await pg.wait_for_timeout(2000)
            await pg.evaluate("""()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame();window.sackUser=function(){}}""")
            rr = await pg.evaluate("""()=>{let n=0;while(!S.over&&n<700){closeModal();closeSummary();if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}return{over:S.over,err:ERRLOG.length?String(ERRLOG[0]):null}}""")
            await pg.wait_for_timeout(1200)
            sl = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/_statlog").read()); sj = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/_stats").read())
            ok(rr["over"] and any(x["t"] == "season" and x["ok"] for x in sl), f"zip: ringkasan musim sebenar lulus pengesahan server: {sl}")
            ok(sj["seasons"] == 1 and sj["m"] >= 20 and sum(v["seasons"] for v in sj["byState"].values()) == 1, f"zip: server agregat musim: seasons={sj['seasons']} m={sj['m']}")
            await ctx.close()
            # 7. pelayan tanpa CORS: zip tak boleh aktif, mesej rangkaian (bukti ujian CORS ini bermakna)
            srv.terminate(); srv.wait(); await asyncio.sleep(0.3)
            srv2 = serve(["nocors"])
            try:
                ctx, pg = await fresh(); await pg.goto(FILE); await pg.wait_for_timeout(1500)
                await pg.fill("#pkgk", GOOD); await pg.click("#pkgb"); await pg.wait_for_timeout(1500)
                ok(await pg.evaluate(GATE) and "Tak dapat hubungi" in await pg.inner_text("#pkge"), "tanpa CORS di server: zip gagal aktif (kawalan negatif)")
                await ctx.close()
            finally:
                srv2.terminate()
            await b.close()
    finally:
        try: srv.terminate()
        except Exception: pass
asyncio.run(main()); print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
