"""Ujian tab Inbox PK Admin (API ditiru). Jalankan selepas build_admin.py ke /home/claude/pkadmin: python3 -I tools/test_admin_inbox.py"""
import asyncio, http.server, json, socketserver, threading, time
from pathlib import Path
from playwright.async_api import async_playwright
PORT = 18768; URL = f"http://127.0.0.1:{PORT}/"; ADMIN_DIR = Path("/home/claude/pkadmin/public")
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(ADMIN_DIR), **k)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", PORT), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
now = int(time.time() * 1000)
E = [
  {"id": "fail:cs_live_F1", "t": "fail", "at": now - 1000, "read": False, "st": "open", "why": "resend 500", "label": "stripe live_F1", "test": False},
  {"id": "pay:cs_live_P1", "t": "pay", "at": now - 5000, "read": False, "amt": 900, "cur": "myr", "label": "stripe live_P1", "test": False},
  {"id": "pay:cs_test_T1", "t": "pay", "at": now - 6000, "read": False, "amt": 900, "cur": "myr", "label": "stripe test_T1", "test": True},
  {"id": "itch:abcdef123456", "t": "itch", "at": now - 7000, "read": False, "item": "abcdef123456"},
  {"id": "ref:cs_old1", "t": "refund", "at": now - 8000, "read": True, "amt": 900, "label": "stripe cs_old1", "test": False, "old": True},
]
calls = []
async def api(route):
    b = json.loads(route.request.post_data or "{}"); calls.append(b); a = b["action"]
    J = lambda o, s=200: route.fulfill(status=s, content_type="application/json", body=json.dumps(o))
    if route.request.headers.get("authorization") != "Bearer tok": return await J({"error": "x"}, 401)
    if a == "inbox": return await J({"unread": 0, "open": 0, "entries": E})
    if a == "inbox_read":
        for e in E:
            if b.get("all") or e["id"] == b.get("id"): e["read"] = True
        return await J({"n": 1})
    if a == "inbox_done":
        for e in E:
            if e["id"] == b.get("id"): e["st"] = "done"; e["read"] = True
        return await J({"n": 1})
    if a == "stock": return await J({"free": 8, "sent": []})
    return await J({"error": "?"}, 400)
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); ctx = await br.new_context(viewport={"width": 400, "height": 850}); await ctx.route("**/api/admin", api)
        pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.fill("#tok", "tok"); await pg.click("#go"); await pg.wait_for_timeout(900)
        ok(await pg.evaluate("document.querySelector('.tabs button[data-t=inbox]').className") == "on", "log masuk terus buka Inbox bila ada belum dibaca atau kegagalan")
        ok(await pg.inner_text("#ibx") == "3", "bulatan = 3 (kegagalan, bayaran sebenar, itch; ujian dan lama tak dikira)")
        t = await pg.inner_text("#v-inbox")
        ok("GAGAL: kunci mungkin belum sampai" in t and "resend 500" in t, "kegagalan dipapar jelas dengan sebab")
        ok("Bayaran Stripe diterima RM9.00" in t and "UJIAN" in t, "bayaran dengan jumlah dan chip UJIAN")
        ok("Pembeli itch aktifkan kunci baharu (id abcdef)" in t and "Refund Stripe RM9.00" in t, "itch dan refund dipapar")
        ok("@" not in t, "tiada e-mel dalam Inbox")
        ok((await pg.inner_text("#v-inbox .card")).startswith(await pg.evaluate("document.querySelector('#v-inbox .card .mut').textContent")) and "GAGAL" in await pg.inner_text("#v-inbox .card"), "kegagalan di atas sekali")
        await pg.click("#v-inbox .card.fail button"); await pg.wait_for_timeout(500)
        ok(any(c["action"] == "inbox_done" for c in calls) and await pg.inner_text("#ibx") == "2", "Selesai memanggil inbox_done, bulatan turun ke 2")
        await pg.click("#v-inbox .card button >> nth=0"); await pg.wait_for_timeout(500)
        ok(any(c["action"] == "inbox_read" and c.get("id") for c in calls) and await pg.inner_text("#ibx") == "1", "Dibaca satu: bulatan 1")
        await pg.click("text=Tandakan semua dibaca"); await pg.wait_for_timeout(500)
        ok(await pg.evaluate("document.getElementById('ibx').className") == "hid", "semua dibaca: bulatan hilang")
        ok(not any(c["action"] in ("inbox_read", "inbox_done") and c.get("all") is None and c.get("id") is None for c in calls), "tiada panggilan tanpa id")
        ok(not errs, f"tiada ralat JS {errs}")
        # kosong: tab lalai Ambil kunci
        for e in E: e["read"] = True; e["st"] = "done" if e["t"] == "fail" else e.get("st")
        await pg.evaluate("sessionStorage.clear()"); await pg.reload(); await pg.fill("#tok", "tok"); await pg.click("#go"); await pg.wait_for_timeout(900)
        ok(await pg.evaluate("document.querySelector('.tabs button[data-t=claim]').className") == "on", "tiada belum dibaca: kekal di Ambil kunci")
        await br.close()
asyncio.run(main()); srv.shutdown()
print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
