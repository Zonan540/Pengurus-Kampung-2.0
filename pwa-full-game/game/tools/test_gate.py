"""Ujian pintu kunci (API ditiru dengan route). Jalankan: python3 tools/test_gate.py"""
import asyncio, http.server, json, socketserver, threading, time
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18766; URL = f"http://127.0.0.1:{PORT}/"
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(R / "public"), **k)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
GOOD = "htYoAChPEDTdOutxZZFYuWLW4ydKCysqaEwB83KU"
state = {"act": [], "chk": [], "check_mode": "ok", "act_mode": "ok"}
async def api(route):
    req = route.request; body = json.loads(req.post_data or "{}")
    if req.url.endswith("/api/activate"):
        state["act"].append(body)
        m = state["act_mode"]
        if m == "down": return await route.abort()
        if m == "ok" and body["key"] == GOOD: return await route.fulfill(status=200, content_type="application/json", body='{"ok":true,"token":"tok123"}')
        err = {"ok": "invalid"}.get(m, m)
        return await route.fulfill(status=403, content_type="application/json", body=json.dumps({"error": err}))
    state["chk"].append(body); m = state["check_mode"]
    if m == "down": return await route.abort()
    if m == "500": return await route.fulfill(status=500, content_type="text/plain", body="oops")
    await route.fulfill(status=200, content_type="application/json", body=json.dumps({"status": m}))
GATE = "()=>!!document.getElementById('pkgate')"
STARTED = "()=>typeof S!=='undefined'&&S!==null&&typeof UI!=='undefined'&&document.getElementById('app').innerText.length>20"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def fresh():
            ctx = await b.new_context(viewport={"width": 420, "height": 900}); await ctx.route("**/api/**", api)
            pg = await ctx.new_page(); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e))); return ctx, pg
        # 1. tiada lesen: pintu muncul, game belum bermula
        ctx, pg = await fresh(); await pg.goto(URL); await pg.wait_for_timeout(1500)
        ok(await pg.evaluate(GATE), "tiada lesen: pintu muncul")
        ok(not await pg.evaluate("document.getElementById('app').innerText.length>20"), "game belum dimulakan di belakang pintu")
        # 2. kunci salah, format salah, server tumbang, had peranti, revoked
        for mode, want in [("ok", "tak dikenali"), ("device_limit", "3 peranti"), ("revoked", "dimatikan"), ("down", "Tak dapat hubungi")]:
            state["act_mode"] = mode; await pg.fill("#pkgk", "SALAHSALAHSALAHSALAHSALAH"); await pg.click("#pkgb"); await pg.wait_for_timeout(600)
            t = await pg.inner_text("#pkge"); ok(want in t, f"mesej ralat {mode}: {t[:50]}")
        await pg.fill("#pkgk", "abc"); await pg.click("#pkgb"); await pg.wait_for_timeout(500)
        ok(await pg.evaluate(GATE), "kunci salah tak buka pintu")
        # 3. kunci betul (dalam bentuk pautan penuh)
        state["act_mode"] = "ok"; await pg.fill("#pkgk", f"https://zonan540.itch.io/pengurus-kampung/download/{GOOD}"); await pg.click("#pkgb"); await pg.wait_for_timeout(1500)
        ok(not await pg.evaluate(GATE), "kunci betul: pintu hilang")
        ok(state["act"][-1]["key"] == GOOD, "pautan penuh dipotong kepada kunci sahaja")
        ok(await pg.evaluate("document.getElementById('app').innerText.length>20"), "game bermula selepas aktivasi")
        L = json.loads(await pg.evaluate("localStorage.getItem('pk-lic')")); ok(L["key"] == GOOD and L["token"] == "tok123", "lesen disimpan")
        did = await pg.evaluate("localStorage.getItem('pk-did')"); ok(did and state["act"][-1]["deviceId"] == did, "deviceId dihantar dan disimpan")
        # 4. muat semula: tiada pintu, tiada panggilan semak (baru <24j)
        n = len(state["chk"]); await pg.reload(); await pg.wait_for_timeout(1500)
        ok(not await pg.evaluate(GATE) and len(state["chk"]) == n, "muat semula: terus main, tak semak server")
        # 5. save sedia ada kekal bila lesen revoked
        await pg.evaluate("()=>{newWorld();S.manager='Z';const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);S.user=id;S.clubs[id].mgr='Z';ensureState&&ensureState();saveSlot('auto')}")
        raw = await pg.evaluate("localStorage.getItem('pk3-slot-auto')")
        old = json.dumps({**L, "ok": int(time.time() * 1000) - 2 * 864e5 // 1})
        # 6. lebih 24j + server kata ok: ok dikemas kini
        await pg.evaluate("t=>{const l=JSON.parse(localStorage.getItem('pk-lic'));l.ok=Date.now()-2*864e5;localStorage.setItem('pk-lic',JSON.stringify(l))}", 0)
        state["check_mode"] = "ok"; await pg.reload(); await pg.wait_for_timeout(1500)
        ok(len(state["chk"]) == n + 1, "lebih 24j: satu semakan dihantar")
        ok(not await pg.evaluate(GATE) and (json.loads(await pg.evaluate("localStorage.getItem('pk-lic')"))["ok"] > time.time() * 1000 - 60000), "semakan ok: cap masa dikemas kini")
        # 7. server tumbang / 500: fail-open
        for mode in ("down", "500"):
            state["check_mode"] = mode; await pg.evaluate("()=>{const l=JSON.parse(localStorage.getItem('pk-lic'));l.ok=Date.now()-3*864e5;localStorage.setItem('pk-lic',JSON.stringify(l))}")
            await pg.reload(); await pg.wait_for_timeout(1500)
            ok(not await pg.evaluate(GATE), f"server {mode}: game tetap boleh dimain")
        # 8. lebih 14 hari + server tumbang: nota sahaja, bukan sekatan
        await pg.evaluate("()=>{const l=JSON.parse(localStorage.getItem('pk-lic'));l.ok=Date.now()-20*864e5;localStorage.setItem('pk-lic',JSON.stringify(l))}")
        state["check_mode"] = "down"; await pg.reload(); await pg.wait_for_timeout(1500)
        ok(not await pg.evaluate(GATE) and await pg.evaluate("!!document.getElementById('pknote')"), "20 hari tanpa semakan: nota, tiada sekatan")
        # 9. revoked: kunci skrin, save tak disentuh
        await pg.evaluate("()=>{const l=JSON.parse(localStorage.getItem('pk-lic'));l.ok=Date.now()-3*864e5;localStorage.setItem('pk-lic',JSON.stringify(l))}")
        state["check_mode"] = "revoked"; await pg.reload(); await pg.wait_for_timeout(1500)
        ok(await pg.evaluate(GATE) and "dimatikan" in await pg.inner_text("#pkgate"), "revoked: skrin kunci dimatikan")
        ok(await pg.evaluate("localStorage.getItem('pk3-slot-auto')") == raw, "revoked: save TIDAK dipadam atau diubah")
        # 10. unknown (peranti direset): minta kunci semula, save kekal
        await pg.evaluate("()=>{const l=JSON.parse(localStorage.getItem('pk-lic'));if(l){l.ok=Date.now()-3*864e5;localStorage.setItem('pk-lic',JSON.stringify(l))}}")
        state["check_mode"] = "unknown"; await pg.reload(); await pg.wait_for_timeout(1500)
        ok(await pg.evaluate(GATE) and await pg.evaluate("!!document.getElementById('pkgk')"), "unknown: diminta kunci semula")
        ok(await pg.evaluate("localStorage.getItem('pk3-slot-auto')") == raw, "unknown: save kekal")
        state["act_mode"] = "ok"; await pg.fill("#pkgk", GOOD); await pg.click("#pkgb"); await pg.wait_for_timeout(1200)
        ok(not await pg.evaluate(GATE), "sahkan semula berjaya")
        ok(not pg.errs, f"tiada ralat halaman {pg.errs[:2]}")
        await b.close()
    srv.shutdown(); print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
asyncio.run(main())
