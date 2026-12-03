"""2.13.2 kad ulasan. Jalankan: python3 tools/build.py && python3 tools/test_ulasan.py"""
import asyncio, http.server, socketserver, threading
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18797
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(R / "public"), **k)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
threading.Thread(target=socketserver.TCPServer(("127.0.0.1", PORT), H).serve_forever, daemon=True).start()
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
RUN = """()=>{let n=0;while(!S.over&&!S.ended&&n<700){closeModal();closeSummary();if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}
  return{n,over:S.over,err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null}}"""
URL = "https://example.invalid/borang"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        src = (R / "public/index.html").read_text(encoding="utf-8")
        import re
        for url in ("", URL):
            ctx = await b.new_context(viewport={"width": 420, "height": 900}, service_workers="block")
            pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            html = re.sub(r"const ULASAN_URL='[^']*';", lambda m: f"const ULASAN_URL='{url}';", src)
            def pagi(h):
                return lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=h)
            await ctx.route(re.compile(r"http://127\.0\.0\.1:\d+/(\?.*)?$"), pagi(html))
            await ctx.route("**/api/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"status":"ok"}'))
            await ctx.route("**/googletagmanager.com/**", lambda r: r.abort())
            await ctx.route("https://example.invalid/**", lambda r: r.fulfill(status=200, body="borang"))
            await pg.goto(f"http://127.0.0.1:{PORT}/?seed=12")
            await pg.evaluate("()=>{localStorage.setItem('pk-lic',JSON.stringify({key:'PK-AAAA-BBBB-CCCC-DDDD',token:'t',ok:Date.now()}));localStorage.setItem('pk-did','device-0000000000000001')}")
            await pg.goto(f"http://127.0.0.1:{PORT}/?seed=12"); await pg.wait_for_timeout(2200)
            await pg.evaluate("""()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame()}""")
            await pg.evaluate("()=>{window.sackUser=function(){}}")
            card = "()=>{closeModal();UI.view='home';render();return !!document.querySelector('.ulasankad')}"
            fb = "()=>{UI.view='feedback';render();return !!document.querySelector('[data-act=ulasanbuka]')}"
            tag = "URL kosong" if not url else "ada URL"
            ok(not await pg.evaluate(card), f"{tag}: tiada kad sebelum musim tamat")
            r = await pg.evaluate(RUN); ok(r["over"] and r["err"] is None, f"{tag}: musim 1 tamat: {r}")
            await pg.evaluate("S.seqDone=S.season")
            if not url:
                ok(not await pg.evaluate(card), "URL kosong: tiada kad selepas musim")
                ok(not await pg.evaluate(fb), "URL kosong: tiada butang di Maklum balas")
            else:
                ok(await pg.evaluate(card), "kad keluar selepas satu musim")
                await pg.wait_for_function("!document.getElementById('splash')||getComputedStyle(document.getElementById('splash')).display==='none'||getComputedStyle(document.getElementById('splash')).opacity==='0'",timeout=15000); await pg.wait_for_timeout(1500)
                await pg.evaluate("closeSummary();closeModal();window.scrollTo(0,0)")
                await pg.screenshot(path="/tmp/ulasan_kad.png")
                ok(await pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1"), "tiada skrol ke tepi")
                await pg.evaluate("()=>{saveFlush();saveSlot('auto');ACT.newseason2()}"); await pg.wait_for_timeout(2200)
                ok(await pg.evaluate(card), "simpanan di musim 2 masih tunjuk kad")
                await pg.click("[data-act=ulasantutup]")
                ok(not await pg.evaluate(card), "Tutup: kad hilang")
                await pg.reload(); await pg.wait_for_timeout(2200)
                await pg.evaluate("()=>{loadState(parseSave(localStorage.getItem(skey('auto'))).s);UI.screen='game'}")
                ok(not await pg.evaluate(card), "Tutup: kekal hilang selepas muat semula")
                await pg.evaluate("()=>{localStorage.removeItem('pk3-ulasan')}")
                ok(await pg.evaluate(card), "kad kembali bila bendera dipadam")
                await pg.wait_for_timeout(3000); await pg.evaluate("closeSummary();closeModal()")
                async with ctx.expect_page() as np:
                    await pg.click(".ulasankad [data-act=ulasanbuka]")
                new = await np.value; await new.wait_for_load_state()
                ok(new.url == URL, f"Tulis ulasan buka borang: {new.url}")
                ok(not await pg.evaluate(card), "Tulis ulasan: kad tak keluar lagi")
                ok(await pg.evaluate(fb), "butang kekal di Maklum balas")
                await pg.screenshot(path="/tmp/ulasan_fb.png")
            ok(not errs, f"{tag}: tiada ralat halaman: {errs[:2]}")
            await ctx.close()
        await b.close()
    print("GAGAL:" if fails else "SEMUA LULUS", fails if fails else ""); raise SystemExit(1 if fails else 0)
asyncio.run(main())
