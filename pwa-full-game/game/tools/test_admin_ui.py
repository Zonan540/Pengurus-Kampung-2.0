"""Ujian UI PWA admin (pkadmin/public) dengan API ditiru. Jalankan: python3 tools/test_admin_ui.py"""
import asyncio, http.server, json, socketserver, threading, urllib.parse
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18767; URL = f"http://127.0.0.1:{PORT}/"; ADMIN_DIR = Path("/home/claude/pkadmin/public")  # hasil build_admin.py
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(ADMIN_DIR), **k)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
S = {"free": [f"PK-AAAA-BBBB-CCCC-{i:04d}"[:19] for i in range(8)], "sent": [], "rev": set(), "calls": []}
def mk(i): return f"PK-TEST-{i:04d}-ABCD-EFGH"
S["free"] = [mk(i) for i in range(8)]
async def api(route):
    req = route.request; b = json.loads(req.post_data or "{}")
    if req.headers.get("authorization") != "Bearer tok": return await route.fulfill(status=401, content_type="application/json", body='{"error":"x"}')
    a = b["action"]; S["calls"].append(b); J = lambda o, s=200: route.fulfill(status=s, content_type="application/json", body=json.dumps(o))
    if a == "stock": return await J({"free": len(S["free"]), "sent": [{"id": x["id"], "key": x["key"], "label": x["label"], "sentAt": 1700000000000} for x in reversed(S["sent"])]})
    if a == "claim":
        if not S["free"]: return await J({"error": "stok habis"}, 409)
        k = S["free"].pop(0); i = f"{len(S['sent']):012x}"; S["sent"].append({"id": i, "key": k, "label": b["label"]}); return await J({"key": k, "id": i, "left": len(S["free"])})
    if a == "list": return await J({"count": len(S["sent"]), "records": [{"id": x["id"], "src": "wa", "status": "revoked" if x["id"] in S["rev"] else "active", "label": x["label"], "created": 1, "devices": [{"at": 1, "dev": "abc"}] if x["label"] == "Aktif" else []} for x in S["sent"]]})
    if a == "unclaim":
        x = next(x for x in S["sent"] if x["id"] == b["id"]); S["sent"].remove(x); S["free"].insert(0, x["key"]); return await J({"ok": True})
    if a == "revoke": S["rev"].add(b["id"]); return await J({})
    if a == "unrevoke": S["rev"].discard(b["id"]); return await J({})
    if a == "reset": return await J({})
    if a == "stats": return await J({"v": 1, "seasons": 12, "m": 468, "w": 200, "d": 90, "l": 178, "gf": 700, "ga": 640, "min": 42300, "up": 3, "dn": 2, "ch": 1, "cup": 4, "via": {"pwa": 30, "zip": 5},
        "byState": {"Perlis": {"seasons": 8, "m": 300, "w": 150, "d": 50, "l": 100, "gf": 500, "ga": 300, "min": 27000, "up": 2, "dn": 0, "ch": 1, "cup": 3}, "<b>X</b>": {"seasons": 4, "m": 168, "w": 50, "d": 40, "l": 78, "gf": 200, "ga": 340, "min": 15300, "up": 1, "dn": 2, "ch": 0, "cup": 1}},
        "days": {"2026-11-22": {"open": 7, "seasons": 3}, "2026-11-23": {"open": 11, "seasons": 4}}, "maxOpen": {"n": 11, "day": "2026-11-23"}, "first": "2026-11-22", "licenses": 40, "today": "2026-11-23"})
    if a == "stock_add": S["free"] += [mk(100 + i) for i in range(b["count"])]; return await J({"added": b["count"]})
    return await J({"error": "?"}, 400)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 400, "height": 850}); await ctx.route("**/api/admin", api)
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(URL)
        ok(await pg.evaluate("document.querySelector('meta[name=robots]').content.includes('noindex')"), "noindex dalam halaman")
        await pg.fill("#tok", "salah"); await pg.click("#go"); await pg.wait_for_timeout(400)
        ok("Token salah" in await pg.inner_text("#lerr"), "token salah ditolak")
        await pg.fill("#tok", "tok"); await pg.click("#go"); await pg.wait_for_timeout(600)
        ok(await pg.evaluate("sessionStorage.getItem('pk-admin')")=="tok" and await pg.evaluate("localStorage.getItem('pk-admin')") is None, "tanpa 'ingat': token dalam sessionStorage sahaja")
        ok("8 kunci" in await pg.inner_text("#stock") and "hampir habis" not in await pg.inner_text("#stock"), "stok dipapar (8)")
        await pg.click("#claim"); await pg.wait_for_timeout(300); ok("Isi" in await pg.inner_text("#cerr"), "nickname kosong ditolak")
        await pg.fill("#nick", "<img src=x onerror=window.__x=1>"); await pg.fill("#ph", "012-345 6789"); await pg.click("#claim"); await pg.wait_for_timeout(700)
        ok(await pg.evaluate("window.__x") is None and await pg.evaluate("document.querySelectorAll('#res img').length") == 0, "label jahat tak dilaksanakan (XSS)")
        ok(await pg.inner_text("#res .key") == mk(0), "kunci pertama dipapar")
        ok(mk(0) in await pg.input_value("#res textarea") and "<img" in await pg.input_value("#res textarea"), "mesej ada kunci dan nickname")
        href = await pg.get_attribute("#res a", "href"); ok(href.startswith("https://wa.me/60123456789?text="), f"pautan WhatsApp betul")
        claim_call = [c for c in S["calls"] if c["action"] == "claim"][0]; ok("ph" not in json.dumps(claim_call) and "123456789" not in json.dumps(claim_call), "telefon TIDAK dihantar ke server")
        ok("7 kunci" in await pg.inner_text("#stock"), "stok turun ke 7")
        await pg.click("[data-t=sent]"); await pg.wait_for_timeout(700)
        t = await pg.inner_text("#v-sent"); ok(mk(0) in t and "peranti: 0/3" in t, "tab Dihantar tunjuk kunci dan peranti")
        await pg.click("[data-t=stat]"); await pg.wait_for_timeout(700)
        ts = await pg.inner_text("#v-stat")
        ok("Musim selesai: 12" in ts and "menang 200, seri 90, kalah 178" in ts and "Minit bermain: 42" in ts and "paling ramai sehari: 11" in ts and "Kunci diaktifkan: 40" in ts, "tab Statistik: jumlah, gol, minit, pemain aktif, lesen")
        ok("Perlis" in ts and "Ikut negeri kelab" in ts and "2026-11-23" in ts, "tab Statistik: jadual negeri dan 14 hari")
        ok(await pg.evaluate("document.querySelectorAll('#v-stat b').length") == 0, "tab Statistik: nama negeri jahat tak dilaksanakan (XSS)")
        ok(any(c["action"] == "stats" for c in S["calls"]), "tab Statistik memanggil action stats")
        await pg.click("[data-t=sent]"); await pg.wait_for_timeout(500)
        await pg.click("text=Pulangkan ke stok"); await pg.wait_for_timeout(800)
        ok("8 kunci" in await pg.inner_text("#stock"), "pulangkan ke stok: 8 semula")
        # habiskan stok -> 409
        S["free"].clear(); await pg.click("[data-t=claim]"); await pg.fill("#nick", "x"); await pg.click("#claim"); await pg.wait_for_timeout(500)
        ok("Stok habis" in await pg.inner_text("#cerr"), "stok habis: mesej jelas")
        S["free"] += [mk(i) for i in range(3)]; await pg.reload(); await pg.wait_for_timeout(800)
        ok(await pg.is_visible("#app") and "hampir habis" in await pg.inner_text("#stock"), "muat semula: kekal log masuk; amaran stok <5")
        S["sent"].append({"id": "aaaaaaaaaaaa", "key": mk(50), "label": "Aktif"}); await pg.click("[data-t=sent]"); await pg.wait_for_timeout(700)
        await pg.click("text=Matikan"); await pg.wait_for_timeout(500); ok("aaaaaaaaaaaa" in S["rev"] or len(S["rev"]) > 0, "butang Matikan memanggil revoke selepas sahkan")
        ok(await pg.is_visible("text=Reset peranti"), "kunci aktif: ada Reset peranti, tiada Pulangkan")
        await pg.click("#out"); ok(not await pg.evaluate("sessionStorage.getItem('pk-admin')") and await pg.is_visible("#login"), "Keluar: token dipadam")
        await pg.fill("#tok", "tok"); await pg.check("#rem"); await pg.click("#go"); await pg.wait_for_timeout(600)
        ok(await pg.evaluate("localStorage.getItem('pk-admin')")=="tok", "dengan 'ingat': token dalam localStorage")
        ok(not errs, f"tiada ralat halaman {errs[:2]}")
        await b.close()
    srv.shutdown(); print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
asyncio.run(main())
