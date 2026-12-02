"""README: tersedia, tak dirampas service worker, pautan dalam mesej admin. Jalankan: python3 tools/test_readme.py"""
import asyncio, http.server, socketserver, threading
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18769; URL = f"http://127.0.0.1:{PORT}/"
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(R / "public"), **k)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
threading.Thread(target=socketserver.TCPServer(("127.0.0.1", PORT), H).serve_forever, daemon=True).start()
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context()
        await ctx.route("**/api/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"status":"ok"}'))
        await ctx.route("**/googletagmanager.com/**", lambda r: r.abort())
        pg = await ctx.new_page(); await pg.add_init_script("localStorage.setItem('pk-lic',JSON.stringify({key:'PK-A',token:'t',ok:Date.now()}))")
        await pg.goto(URL); await pg.wait_for_timeout(2500)
        ok(await pg.evaluate("!!navigator.serviceWorker.controller") or await pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>!!r)"), "SW berdaftar")
        await pg.reload(); await pg.wait_for_timeout(1000)
        await pg.goto(URL + "readme/"); await pg.wait_for_timeout(800)
        ok("Baca Dulu" in await pg.title() and await pg.evaluate("!document.getElementById('app')"), "SW aktif tapi /readme/ tetap README, bukan game")
        t = await pg.inner_text("main")
        for w in ["3 peranti", "Bantuan & tetapan", "Muat turun fail .pksave", "14 hari", "Google Analytics", "Simpan kunci di tempat selamat", "Pulihkan simpanan sebelum import", "Add to Home Screen"]:
            ok(w in t, f"README ada: {w}")
        ok("—" not in t, "tiada em dash")
        await b.close()
asyncio.run(main()); print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
