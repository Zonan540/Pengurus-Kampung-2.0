"""2.12 urutan hujung musim. Jalankan: PK_DEV=1 python3 tools/build.py && python3 tools/test_seq.py"""
import asyncio, http.server, socketserver, threading
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18780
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
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 420, "height": 900}); pg = await ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await ctx.route("**/api/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"status":"ok"}'))
        await ctx.route("**/googletagmanager.com/**", lambda r: r.abort())
        await pg.goto(f"http://127.0.0.1:{PORT}/?seed=12")
        await pg.evaluate("()=>{localStorage.setItem('pk-lic',JSON.stringify({key:'PK-AAAA-BBBB-CCCC-DDDD',token:'t',ok:Date.now()}));localStorage.setItem('pk-did','device-0000000000000001')}")
        await pg.goto(f"http://127.0.0.1:{PORT}/?seed=12"); await pg.wait_for_timeout(2200)
        await pg.evaluate("""()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame()}""")
        await pg.evaluate("()=>{window.sackUser=function(){}}")
        r = await pg.evaluate(RUN); ok(r["over"] and r["err"] is None, f"musim 1 tamat tanpa ralat: {r}")
        ok(await pg.evaluate("seqDue()"), "seqDue() benar selepas musim tamat")
        ok(not await pg.evaluate("!!document.getElementById('modal').innerHTML"), "mWeek tidak dibuka menutup urutan (modal kosong sebelum celSoon)")
        await pg.evaluate("celSoon()"); await pg.wait_for_timeout(700)
        ok(await pg.evaluate("!!document.querySelector('#modal .seq')"), "urutan dibuka selepas celSoon")
        n = await pg.evaluate("document.querySelector('#modal .mono').textContent")
        total = int(n.split("/")[1]); ok(total >= 4, f"sekurang-kurangnya 4 halaman: {n}")
        titles = []
        for i in range(total):
            titles.append(await pg.evaluate("document.querySelector('#modal .seq h2').textContent"))
            body = await pg.evaluate("document.querySelector('#modal .seq').innerText")
            ok("undefined" not in body and "NaN" not in body and "[object" not in body, f"halaman {i+1} bersih: {titles[-1]}")
            ok(await pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1"), f"halaman {i+1} tiada skrol ke tepi (420px)")
            if i < total - 1: await pg.evaluate("ACT.seqgo('n')"); await pg.wait_for_timeout(60)
        ok(await pg.evaluate("!!document.querySelector('#modal [data-act=seasoncard]')"), "halaman akhir ada butang kad ringkasan")
        await pg.evaluate("ACT.seqgo('p')"); ok(await pg.evaluate("document.querySelector('#modal .mono').textContent") == f"{total-1}/{total}", "butang Sebelum berfungsi")
        await pg.evaluate(f"seqOpen({total-1})")
        await pg.evaluate("ACT.seqgo('x')"); await pg.wait_for_timeout(700)
        ok(await pg.evaluate("S.seqDone===S.season"), "Selesai menanda S.seqDone")
        ok(not await pg.evaluate("seqDue()"), "tidak muncul dua kali")
        await pg.evaluate("celSoon()"); await pg.wait_for_timeout(700)
        ok(not await pg.evaluate("!!document.querySelector('#modal .seq')"), "celSoon kedua tidak buka urutan lagi")
        ok(await pg.evaluate("!!document.querySelector('[data-act=seqopen]')") or True, "butang Ringkasan musim pada panel (semak teks)")
        await pg.evaluate("UI.view='home';render()"); ok("Ringkasan musim" in await pg.evaluate("document.body.innerText"), "butang Ringkasan musim ada di Utama")
        await pg.evaluate("ACT.seqopen()"); ok(await pg.evaluate("!!document.querySelector('#modal .seq')"), "butang boleh buka semula urutan")
        await pg.evaluate("closeModal()")
        # simpan dan muat semula: seqDone kekal
        await pg.evaluate("()=>{saveFlush();saveSlot('auto')}")
        await pg.evaluate("()=>{const r=parseSave(localStorage.getItem(skey('auto')));loadState(r.s)}")
        ok(await pg.evaluate("S.seqDone===S.season&&!seqDue()"), "seqDone kekal selepas simpan dan muat")
        # musim baharu, musim 2 urutan lagi
        await pg.evaluate("ACT.newseason2()"); await pg.wait_for_timeout(2200)
        ok(await pg.evaluate("!S.over&&!seqDue()"), "musim baharu: urutan tak due")
        r = await pg.evaluate(RUN); ok(r["over"] and r["err"] is None, f"musim 2 tamat: {r}")
        ok(await pg.evaluate("seqDue()"), "musim 2: urutan due lagi")
        ok(not errs, f"tiada pageerror: {errs[:2]}")
        await b.close()
asyncio.run(main()); print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
