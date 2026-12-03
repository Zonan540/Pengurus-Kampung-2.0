"""Jaga save lama (patch_30u). Jalankan selepas build.py: python3 tools/test_30u.py"""
import asyncio, http.server, os, socketserver, subprocess, tempfile, threading
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18783
OLD = subprocess.run(["git", "show", os.environ.get("OLDREF", "origin/main") + ":pwa-full-game/game/src/index.src.html"], cwd=R, capture_output=True, text=True, check=True).stdout
assert "const SCHEMA=20" in OLD
T = Path(tempfile.mkdtemp()); (T / "old.html").write_text(OLD, encoding="utf-8")
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(R / "public"), **k)
    def translate_path(s, path): return str(T / "old.html") if path.split("?")[0] == "/old.html" else super().translate_path(path)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
threading.Thread(target=socketserver.TCPServer(("127.0.0.1", PORT), H).serve_forever, daemon=True).start()
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m, flush=True)
    if not c: fails.append(m)
BASE = f"http://127.0.0.1:{PORT}"
NEWGAME = "()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame();saveFlush()}"
LIC = "()=>{localStorage.setItem('pk-lic',JSON.stringify({key:'PK-AAAA-BBBB-CCCC-DDDD',token:'t',ok:Date.now()}));localStorage.setItem('pk-did','device-0000000000000001')}"
LS = "k=>localStorage.getItem(k)"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def page(vw=390):
            ctx = await b.new_context(viewport={"width": vw, "height": 800}, accept_downloads=True); pg = await ctx.new_page()
            errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            await ctx.route("**/api/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"status":"ok"}'))
            await ctx.route("**/googletagmanager.com/**", lambda r: r.abort())
            return ctx, pg, errs
        async def go(pg, path="/"):
            await pg.goto(BASE + path); await pg.wait_for_timeout(5000); await pg.evaluate("()=>{const n=document.getElementById('pkstatn');if(n)n.remove()}")
        modal = lambda pg: pg.evaluate("()=>document.getElementById('modal').innerText")

        # pemain baharu: tiada kad, tiada sandaran, tiada dialog
        ctx, pg, errs = await page(); await go(pg); await pg.evaluate(LIC); await go(pg)
        ok(await modal(pg) == "" and await pg.evaluate(LS, "pk3-kad30") == "1" and await pg.evaluate(LS, "pk3-backup-pra30") is None, "pemain baharu: tiada kad atau sandaran")
        await pg.evaluate(NEWGAME); await go(pg)
        ok(await modal(pg) == "" and await pg.evaluate(LS, "pk3-backup-pra30") is None, "kerjaya 3.0 selepas muat semula: tiada kad")
        ok(not errs, f"pemain baharu tanpa ralat {errs[:1]}"); await ctx.close()

        # pemain lama: save 2.13.2 -> 3.0
        ctx, pg, errs = await page(); await go(pg, "/old.html?seed=11"); await pg.evaluate(NEWGAME)
        raw = await pg.evaluate("()=>localStorage.getItem(skey('auto'))"); key = await pg.evaluate("()=>skey('auto')")
        await pg.evaluate(LIC); await go(pg)
        ok(await pg.evaluate(LS, "pk3-backup-pra30") == raw, "sandaran sama tepat dengan auto-save 2.13.2")
        m = await modal(pg); ok("Save lama anda berharga" in m, "kad keluar pada muat pertama")
        await pg.screenshot(path="/tmp/kad30.png")
        async with pg.expect_download() as d: await pg.click("#modal [data-act=bk30dl]")
        f = Path(await (await d.value).path()).read_text()
        await go(pg); ok("Save lama anda berharga" in await modal(pg), "kad keluar semula jika belum tekan Faham")
        await pg.click("#modal [data-act=kad30ok]"); await go(pg); ok(await modal(pg) == "", "selepas Faham, kad tak keluar lagi")

        # dialog skrin tajuk
        await pg.click("[data-act=newfromtitle]"); ok("Jaga kerjaya lama anda" in await modal(pg), "dialog keluar bila ada auto-save")
        await pg.screenshot(path="/tmp/dialog30.png")
        await pg.click("#modal [data-act=close]"); ok(await pg.evaluate("UI.screen") == "title", "Batal kekal di skrin tajuk")
        await pg.click("[data-act=newfromtitle]"); await pg.click("#modal [data-act=jagapilih]"); await pg.screenshot(path="/tmp/slot30.png")
        await pg.click("#modal [data-act=jagaslot][data-arg='1']")
        ok(await pg.evaluate("localStorage.getItem(skey('1'))") == raw and await pg.evaluate("UI.screen") == "game", "disalin ke Slot 1, terus ke pilih kelab")
        await go(pg); await pg.evaluate("()=>localStorage.setItem(skey('2'),'LAIN')")
        await pg.click("[data-act=newfromtitle]"); await pg.click("#modal [data-act=jagapilih]"); await pg.click("#modal [data-act=jagaslot][data-arg='2']")
        ok("Overwrite" in await modal(pg) and await pg.evaluate("localStorage.getItem(skey('2'))") == "LAIN", "slot terisi: tanya dulu, belum ditindih")
        await pg.click("#modal [data-act=jagatindih]"); ok(await pg.evaluate("localStorage.getItem(skey('2'))") == raw, "tindih selepas sahkan")
        await go(pg); await pg.click("[data-act=newfromtitle]"); await pg.click("#modal [data-act=jagaterus]")
        ok(await pg.evaluate("UI.screen") == "game" and await modal(pg) == "", "teruskan tanpa simpan")

        # storan penuh semasa salin
        await go(pg)
        await pg.evaluate("()=>{localStorage.removeItem(skey('3'));const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k===skey('3'))throw new DOMException('x','QuotaExceededError');return o.call(this,k,v)}}")
        await pg.click("[data-act=newfromtitle]"); await pg.click("#modal [data-act=jagapilih]"); await pg.click("#modal [data-act=jagaslot][data-arg='3']")
        ok("Storan pelayar penuh" in await modal(pg) and await pg.evaluate("UI.screen") == "title", "storan penuh: tak mula game baharu")

        # muat semula auto lama, naik taraf, sandaran tak berubah; panel padam
        await go(pg); await pg.evaluate("()=>{ACT.loadslot('1');save();saveFlush()}"); await go(pg)
        ok(await pg.evaluate(LS, "pk3-backup-pra30") == raw, "sandaran tak ditindih selepas naik taraf")
        await pg.click("[data-act=bk30del]"); await pg.click("[data-act=bk30del]")
        ok(await pg.evaluate(LS, "pk3-backup-pra30") is None, "padam sandaran dua langkah")
        ok(not errs, f"pemain lama tanpa ralat {errs[:1]}"); await ctx.close()

        # fail sandaran boleh diimport oleh 2.13.2
        ctx, pg, errs = await page(); await go(pg, "/old.html?seed=3")
        r = await pg.evaluate("t=>{const r=parseSave(t);if(!r.s)return r.err;loadState(r.s);return S.manager+'|'+(S.user?'ada':'tiada')}", f)
        ok(r == "Zonan|ada", f"2.13.2 boleh buka fail sandaran: {r}"); await ctx.close()

        # sandaran gagal kerana storan penuh -> kad suruh muat turun
        ctx, pg, errs = await page(); await go(pg, "/old.html?seed=11"); await pg.evaluate(NEWGAME)
        await ctx.add_init_script("const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='pk3-backup-pra30')throw new DOMException('x','QuotaExceededError');return o.call(this,k,v)}")
        await pg.evaluate(LIC); await go(pg)
        ok("sandaran automatik tidak dibuat" in await modal(pg), "storan penuh: kad minta muat turun"); await ctx.close()
        # panduan simpan: boleh dibuka dari skrin tajuk dan Save / Load, setiap nama butang wujud dalam game
        ctx, pg, errs = await page(); await go(pg); await pg.evaluate(LIC); await go(pg); await pg.evaluate(NEWGAME); await go(pg)
        await pg.click("[data-act=panduan]"); g = await modal(pg); ok("jaga save anda" in g.lower(), "panduan dibuka dari skrin tajuk")
        await pg.screenshot(path="/tmp/panduan.png")
        labels = await pg.evaluate("()=>[...new Set([...document.querySelectorAll('#modal li b')].map(e=>e.textContent))]")
        src = (R / "src/index.src.html").read_text(encoding="utf-8")
        skip = ("Bukan", "Dari ", "Tersilap", "satu slot", "Save / Load")
        for x in labels:
            if x.startswith(skip): continue
            n = src.count(x); ok(n >= 2, f"label panduan wujud dalam game: {x} ({n})")
        await pg.click("#modal [data-act=close]"); await pg.evaluate("()=>{ACT.loadslot('auto');UI.view='saves';render()}")
        await pg.click("[data-act=panduan]"); ok("jaga save anda" in (await modal(pg)).lower(), "panduan dibuka dari Save / Load")
        ok(not errs, f"panduan tanpa ralat {errs[:1]}"); await ctx.close()
        await b.close()
    print("JUMLAH GAGAL:", len(fails))
asyncio.run(main())
