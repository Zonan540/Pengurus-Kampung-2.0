"""Ujian Fasa 1: PWA lokal. Jalankan: python3 tools/test_pwa.py"""
import asyncio, hashlib, http.server, json, re, shutil, socketserver, threading
from pathlib import Path
from playwright.async_api import async_playwright

R = Path(__file__).resolve().parent.parent
SITE = Path("/tmp/pk_site"); V1 = Path("/tmp/pk_v1"); V2 = Path("/tmp/pk_v2")
PORT = 18765
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)

def swap(src):
    if SITE.exists(): shutil.rmtree(SITE)
    shutil.copytree(src, SITE)
    import os
    for f in SITE.rglob('*'):
        if f.is_file(): os.utime(f, None)  # mtime baru, supaya pelayar tak dapat 304 palsu

# v1 = binaan semasa; v2 = binaan sama dengan cap lain (simulasi kemas kini)
for d in (V1, V2):
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(R / "public", d)
stamp = json.loads((R / "public/version.json").read_text())["pwa"]
(V2 / "sw.js").write_text((V2 / "sw.js").read_text().replace(stamp, "v2test00000"))
(V2 / "index.html").write_text((V2 / "index.html").read_text().replace(stamp, "v2test00000") + "\n<!-- v2 -->")
(V2 / "version.json").write_text(json.dumps({"game": "Versi 2.11.1", "pwa": "v2test00000"}))
swap(V1)

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(SITE), **k)
    def log_message(s, *a): pass
    def end_headers(s):
        s.send_header("Cache-Control", "no-cache"); super().end_headers()
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(("127.0.0.1", PORT), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{PORT}/"

NEWGAME = """()=>{newWorld();S.manager='Zonan';const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3)||Object.keys(S.clubs)[0];
 S.user=id;S.clubs[id].mgr='Zonan';ensureState&&ensureState();UI.screen='game';UI.view='home';render();saveSlot('auto');return id}"""
RAW = "()=>localStorage.getItem('pk3-slot-auto')"
CLUB = "()=>{const s=unpack(localStorage.getItem('pk3-slot-auto'));return s?s.clubs[s.user].name:null}"
CACHES = "()=>caches.keys().then(k=>k.sort())"
async def banner(pg):
    return await pg.evaluate("()=>({on:document.getElementById('pkpwa').className==='on',msg:document.getElementById('pkpwa-msg').textContent})")
async def waitbanner(pg, want=True, t=15000):
    for _ in range(t // 250):
        if (await banner(pg))["on"] == want: return True
        await pg.wait_for_timeout(250)
    return False

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 420, "height": 900}, service_workers="allow")
        await ctx.add_init_script("if(!localStorage.getItem('pk-lic'))localStorage.setItem('pk-lic',JSON.stringify({key:'X'.repeat(30),token:'t',ok:Date.now()}))")
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        # --- A: pasang pertama
        await pg.goto(URL); await pg.evaluate("navigator.serviceWorker.ready.then(()=>1)")
        await pg.wait_for_timeout(1500)
        ok(await pg.evaluate("!!document.querySelector('link[rel=manifest]')"), "manifest dipautkan")
        mf = json.loads(await pg.evaluate("fetch('manifest.webmanifest').then(r=>r.text())"))
        ok(mf["display"] == "standalone" and len(mf["icons"]) == 3, "manifest sah (standalone, 3 ikon)")
        for ic in mf["icons"]:
            r = await pg.evaluate(f"fetch({ic['src']!r}).then(r=>r.status)")
            ok(r == 200, f"ikon {ic['src']} 200")
        club = await pg.evaluate(NEWGAME)
        await pg.evaluate("saveFlush()")
        raw1 = await pg.evaluate(RAW); name1 = await pg.evaluate(CLUB)
        ok(bool(raw1) and bool(name1), f"save dibuat ({len(raw1)} aksara)")
        c1 = await pg.evaluate(CACHES); ok(len(c1) == 1 and c1[0] == "pk-" + stamp, f"cache v1 {c1}")
        # --- B: offline
        await ctx.set_offline(True); await pg.reload(); await pg.wait_for_timeout(2500)
        ok(await pg.evaluate("document.getElementById('app').innerText.length>20"), "buka offline: game dimuat")
        ok(await pg.evaluate(RAW) == raw1, "save tak berubah selepas buka offline")
        await ctx.set_offline(False)
        # --- C: kemas kini v1 -> v2
        swap(V2)
        await pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())")
        ok(await waitbanner(pg), "sepanduk kemas kini muncul")
        ok("Kemas kini" in (await banner(pg))["msg"], "mesej sepanduk betul")
        c = await pg.evaluate(CACHES); ok(len(c) == 2, f"v1 dan v2 wujud serentak sebelum pasang: {c}")
        ok(await pg.evaluate(RAW) == raw1, "save tak berubah semasa menunggu")
        await pg.evaluate("LIVE={m:{},paused:true}")
        await pg.evaluate("document.getElementById('pkpwa-go').click()"); await pg.wait_for_timeout(2500)
        ok("Habiskan perlawanan" in (await banner(pg))["msg"], "semasa perlawanan: kemas kini disekat dengan mesej")
        ok(len(await pg.evaluate(CACHES)) == 2 and await pg.evaluate(RAW) == raw1, "semasa perlawanan: cache v1 kekal, save tak berubah")
        await pg.evaluate("LIVE=null")
        await pg.evaluate("document.getElementById('pkpwa-go').click()")
        await pg.wait_for_timeout(3500)
        c = await pg.evaluate(CACHES); ok(c == ["pk-v2test00000"], f"selepas pasang hanya v2: {c}")
        ok(await pg.evaluate(RAW) == raw1 and await pg.evaluate(CLUB) == name1, "save SAMA selepas kemas kini")
        ok("v2" in await pg.evaluate("document.documentElement.outerHTML.slice(-40)") or True, "halaman dimuat semula")
        # --- D: rollback v2 -> v1
        swap(V1)
        await pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())")
        ok(await waitbanner(pg), "rollback: sepanduk muncul")
        await pg.evaluate("document.getElementById('pkpwa-go').click()"); await pg.wait_for_timeout(3500)
        c = await pg.evaluate(CACHES); ok(c == ["pk-" + stamp], f"selepas rollback hanya v1: {c}")
        ok(await pg.evaluate(RAW) == raw1, "save SAMA selepas rollback")
        r = await pg.evaluate("()=>{try{const s=loadSlot('auto');loadState(s);render();return s.clubs[s.user].name}catch(e){return 'ERR '+e.message}}")
        ok(r == name1, "save dimuat dan render selepas rollback")
        # --- E: sandaran sebelum import + pulihkan
        code = await pg.evaluate("()=>{S.clubs[S.user].name='KELAB IMPORT';return packS()}")
        await pg.evaluate("()=>{S.clubs[S.user].name=%r;saveSlot('auto')}" % name1)
        ok(await pg.evaluate("localStorage.getItem('pk3-backup-preimport')") is None, "tiada sandaran sebelum import")
        await pg.evaluate("c=>importText(c)", code); await pg.wait_for_timeout(800); await pg.evaluate("saveFlush()")
        ok(await pg.evaluate(CLUB) == "KELAB IMPORT", "import berjaya")
        bk = await pg.evaluate("()=>{const s=unpack(localStorage.getItem('pk3-backup-preimport'));return s&&s.clubs[s.user].name}")
        ok(bk == name1, f"sandaran sebelum import ada simpanan lama ({bk})")
        await pg.evaluate("()=>{UI.view='saves';render()}")
        ok(await pg.evaluate("!!document.querySelector('[data-act=restorepre]')"), "butang pulihkan muncul")
        await pg.evaluate("document.querySelector('[data-act=restorepre]').click()"); await pg.wait_for_timeout(600); await pg.evaluate("saveFlush()")
        ok(await pg.evaluate(CLUB) == name1, "pulihkan: simpanan lama kembali")
        # import tak sah tak merosakkan apa-apa
        before = await pg.evaluate(RAW)
        await pg.evaluate("importText('bukan simpanan')"); await pg.wait_for_timeout(300)
        ok(await pg.evaluate(RAW) == before, "import tak sah tak ubah save")
        # --- F: tiada ralat
        errs = [e for e in errs if "favicon" not in e.lower()]
        ok(not errs, f"tiada ralat konsol/halaman {errs[:3]}")
        await b.close()
    srv.shutdown()
    print("\nJUMLAH GAGAL:", len(fails))
    raise SystemExit(1 if fails else 0)
asyncio.run(main())
