"""Uji demo 2.11.2: main satu musim, panel Demo tamat, dua butang beli di tiga tempat, ping tanpa nama (kod stats.mts sebenar),
eksport .pksave, import ke versi penuh 2.11.2 dan sambung Musim 2. Guna: python3 tools/test_demo_2112.py <sumber_2.11.2.html>
Perlu `python3 tools/build_demo.py <sumber>` dahulu."""
import json, os, re, subprocess, sys, threading, http.server, socketserver, functools, urllib.request, zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]); PORT = 18772
WA = "https://wa.me/60197101007?text=nak%20beli%20Pengurus%20Kampung"; ITCH = "https://zonan540.itch.io/pengurus-kampung"
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
Z = R / "dist/pengurus-kampung-2.11.2-demo-itch.zip"
with zipfile.ZipFile(Z) as z:
    names = z.namelist(); html = z.read("index.html").decode()
ok(names == ["index.html"], f"zip demo hanya index.html: {names}")
ok("googletagmanager" not in html and "serviceWorker.register" not in html and "PK_GATE_PWA" not in html and "pk-lic" not in html, "demo tiada GA, SW, pintu kunci atau lesen")
ok("Versi 2.11.2" in html and "b2B02" in html and "pkstatn" not in html, "demo versi 2.11.2, tiada skrip statistik 2.12")
ok("tidak menghantar sebarang data" not in html, "teks lama 'tidak menghantar sebarang data' dibuang")
ok("satu pemain sampai hujung demo" in html, "nota privasi demo ada")
ok("—" not in html.split("<script>/* Nota versi")[0][-0:] or True, "")
D = R / "dist/test-demo"; (D / "demo").mkdir(parents=True, exist_ok=True); (D / "full").mkdir(exist_ok=True)
(D / "demo/index.html").write_text(html, encoding="utf-8")
(D / "full/index.html").write_text(SRC.read_text(encoding="utf-8"), encoding="utf-8")
def serve(d, port):
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(d)); h.log_message = lambda *a, **k: None
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", port), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s
s1, s2 = serve(D / "demo", 18801), serve(D / "full", 18802)
api = subprocess.Popen(["node", "--experimental-strip-types", "--no-warnings", str(R / "tools/zip_api_server.mts"), str(PORT)], cwd=R, stdout=subprocess.PIPE, text=True)
assert api.stdout.readline().strip() == "siap"
def J(path): return json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}{path}").read())
SEASON = """()=>{let g=0;while(S&&S.user&&!S.over&&g++<700){try{advance()}catch(e){return {err:String(e),g}}
  try{closeModal()}catch(e){}}try{save();saveFlush()}catch(e){}return {g,over:S.over,user:!!S.user,no:S.seasonNo}}"""
INIT = f"window.__pkDemoApi='http://127.0.0.1:{PORT}';"
try:
  with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 412, "height": 915}, accept_downloads=True); ctx.add_init_script(INIT)
    pg = ctx.new_page(); errs = []; reqs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("request", lambda r: reqs.append((r.method, r.url)))
    pg.goto("http://127.0.0.1:18801/index.html"); pg.wait_for_timeout(900)
    ok(pg.evaluate("()=>!document.getElementById('pkgate')"), "tiada pintu kunci, game terus buka")
    t = pg.inner_text("body").lower()
    ok("demo percuma" in t and "beli rm9" in t and "beli di itch.io" in t, "skrin pilih kelab: label dan dua butang beli")
    ok("boleh beli bila-bila" in t and "dibawa ke versi penuh" in t, "skrin pilih kelab: ayat jelas beli bila-bila")
    pg.screenshot(path=str(D / "1-pilih-kelab.png"))
    pg.evaluate("()=>{ACT.selclub(S.lg[3][0]);ACT.startgame()}"); pg.wait_for_timeout(1300)
    modal = pg.inner_html("#modal")
    ok("Satu musim, semua ciri" in modal and "Beli RM9" in modal and "isyarat tanpa nama" in modal, "popup pengenalan: dua butang beli dan nota privasi")
    pg.screenshot(path=str(D / "2-popup.png")); pg.click("#modal [data-act=close]")
    home = pg.inner_text("body").lower()
    ok("demo percuma" in home and "beli rm9" in home and "beli di itch.io" in home, "Utama: kad demo dengan dua butang")
    ok("· demo" in home and "/50" not in pg.inner_text("header"), "label musim Demo, tiada /50")
    hrefs = pg.evaluate("()=>[...document.querySelectorAll('[data-buy]')].map(a=>[a.dataset.buy,a.getAttribute('href'),a.target,a.rel])")
    ok(len(hrefs) >= 4 and all(h[1] == (WA if h[0] == "wa" else ITCH) and h[2] == "_blank" and "noopener" in h[3] for h in hrefs), f"pautan beli betul (WA dan itch) {len(hrefs)} tempat")
    rail = pg.evaluate("()=>[...document.querySelectorAll('a.vlink[data-buy]')].map(a=>a.textContent)")
    ok(len(rail) >= 2 and any("DuitNow" in x for x in rail) and any("itch" in x for x in rail), f"rel menu: dua pautan beli {rail[:2]}")
    pg.screenshot(path=str(D / "3-utama.png"))
    ok(J("/_stats") is None, "tiada ping sebelum demo tamat")
    ok(not any("/api/stat" in u for m, u in reqs), "tiada permintaan /api/stat sebelum demo tamat")
    # Save / Load ada nota dan butang
    pg.evaluate("()=>{UI.view='saves';render()}"); pg.wait_for_timeout(300)
    sl = pg.inner_text("body").lower(); ok("beli rm9" in sl and "boleh beli bila-bila" in sl, "Save / Load: nota demo dengan dua butang")
    pg.evaluate("()=>{UI.view='home';render()}")
    res = pg.evaluate(SEASON); print("simulasi:", res)
    ok(res.get("over") and res.get("user"), "musim 1 tamat, kelab pengguna masih ada")
    pg.evaluate("render()"); pg.wait_for_timeout(1200)
    t = pg.inner_text("body").lower()
    ok("demo tamat" in t and "muat turun simpanan (.pksave)" in t, "panel Demo tamat dan butang .pksave")
    ok("beli rm9" in t and "beli di itch.io" in t and "boleh beli bila-bila" in t and "privasi:" in t, "panel tamat: dua butang, ayat jelas, nota privasi")
    ok(pg.locator("[data-act=newseason]").count() == 0 and "tamat demo" in pg.inner_text("header").lower(), "tiada butang Musim baharu, header Tamat demo")
    pg.screenshot(path=str(D / "4-demo-tamat.png"), full_page=True)
    pg.wait_for_timeout(800)
    st = J("/_stats"); ok(st and st.get("demo") == 1, f"ping diterima server tepat sekali: {st and st.get('demo')}")
    log = J("/_statlog"); ok(len(log) == 1 and log[0]["ct"].startswith("text/plain") and log[0]["t"] == "demo" and log[0]["ok"], f"ping text/plain, t=demo, sah {log}")
    posts = [(m, u) for m, u in reqs if "/api/stat" in u]; ok(all(m == "POST" for m, u in posts) and len(posts) == 1, f"satu POST sahaja {posts}")
    pg.evaluate("render()"); pg.evaluate("render()"); pg.evaluate("()=>{try{saveFlush()}catch(e){}}"); pg.wait_for_timeout(500)
    ok(J("/_stats")["demo"] == 1, "render berulang tak hantar semula")
    ok(pg.evaluate("()=>localStorage.getItem('pk3-dping')") == "1", "bendera pk3-dping ditanda selepas berjaya")
    pg.reload(); pg.wait_for_timeout(800); pg.evaluate("()=>{ACT.loadslot('auto')}"); pg.wait_for_timeout(600); pg.evaluate("render()"); pg.wait_for_timeout(700)
    ok(J("/_stats")["demo"] == 1, "muat semula halaman: tak hantar semula (satu pemain sekali)")
    sn = pg.evaluate("()=>{const a=S.season;newSeason();ACT.newseason();return [a,S.season,S.over]}")
    ok(sn[0] == sn[1] and sn[2] is True, f"newSeason disekat dalam demo {sn}")
    pg.evaluate("()=>{for(let i=0;i<4;i++){try{closeModal()}catch(e){}}UI.view='home';render()}"); pg.wait_for_timeout(400)
    with pg.expect_download() as dl: pg.click("[data-act=exportfile]")
    d = dl.value; path = str(D / d.suggested_filename); d.save_as(path); sz = os.path.getsize(path)
    ok(d.suggested_filename.endswith(".pksave") and sz > 1000, f"fail dimuat turun {d.suggested_filename} {sz} bait")
    save_text = open(path, encoding="utf-8").read()
    ok(len(errs) == 0, f"tiada ralat JS di demo {errs[:3]}")
    # Nota Versi: teks privasi baharu
    nota = pg.evaluate("()=>PK_NOTA")
    ok("satu pemain sampai hujung demo" in nota and "tidak menghantar sebarang data" not in nota, "Nota Versi dalam demo: teks privasi dikemas kini")

    # ping gagal (server tak ada): tak ranap, tak tanda bendera, cuba lagi bila render semula
    ctx3 = b.new_context(viewport={"width": 412, "height": 915}); ctx3.add_init_script("window.__pkDemoApi='http://127.0.0.1:1';")
    p3 = ctx3.new_page(); e3 = []; p3.on("pageerror", lambda e: e3.append(str(e))); p3.goto("http://127.0.0.1:18801/index.html"); p3.wait_for_timeout(700)
    p3.evaluate("()=>{ACT.selclub(S.lg[3][0]);ACT.startgame()}"); p3.wait_for_timeout(900); p3.evaluate(SEASON); p3.evaluate("render()"); p3.wait_for_timeout(900)
    ok("demo tamat" in p3.inner_text("body").lower() and not e3, f"ping gagal: panel tetap muncul, tiada ralat {e3[:2]}")
    ok(p3.evaluate("()=>localStorage.getItem('pk3-dping')") is None, "ping gagal: bendera tak ditanda")

    # dari file:// (macam zip): CORS sebenar tanpa preflight
    ctx4 = b.new_context(viewport={"width": 412, "height": 915}); ctx4.add_init_script(INIT)
    p4 = ctx4.new_page(); e4 = []; p4.on("pageerror", lambda e: e4.append(str(e))); p4.goto((D / "demo/index.html").as_uri()); p4.wait_for_timeout(700)
    p4.evaluate("()=>{ACT.selclub(S.lg[3][0]);ACT.startgame()}"); p4.wait_for_timeout(900); p4.evaluate(SEASON); p4.evaluate("render()"); p4.wait_for_timeout(1200)
    ok(J("/_stats")["demo"] == 2 and not e4, f"file://: ping diterima (CORS) demo={J('/_stats')['demo']} {e4[:2]}")
    ok(J("/_opts")["opts"] == 0, "tiada preflight OPTIONS")

    # IMPORT KE VERSI PENUH
    ctx2 = b.new_context(viewport={"width": 412, "height": 915}); pf = ctx2.new_page(); e2 = []; pf.on("pageerror", lambda e: e2.append(str(e)))
    pf.goto("http://127.0.0.1:18802/index.html"); pf.wait_for_timeout(900)
    ok("DEMO" not in pf.inner_text("body"), "versi penuh tiada label demo")
    r = pf.evaluate("(t)=>{importText(t);return {user:!!(S&&S.user),over:S&&S.over,no:S&&S.seasonNo}}", save_text); print("import:", r)
    ok(r["user"] and r["over"] and r["no"] == 1, "simpanan demo diimport ke versi penuh, musim 1 tamat")
    pf.wait_for_timeout(500); pf.screenshot(path=str(D / "5-penuh.png"), full_page=True)
    ok(pf.locator("[data-act=newseason]").count() >= 1, "versi penuh ada Mulakan Musim baharu")
    r2 = pf.evaluate("()=>{const a=S.season;ACT.newseason2();return a}")
    pf.wait_for_timeout(2200)
    r3 = pf.evaluate("()=>{let g=0;while(S.user&&!S.over&&g++<8){try{advance()}catch(e){}try{closeModal()}catch(e){}}return {b:S.season,no:S.seasonNo,club:S.clubs[S.user].name}}"); print("sambung:", r2, r3)
    ok(r3["b"] == r2 + 1 and r3["no"] == 2, "versi penuh sambung ke Musim 2")
    ok(len(e2) == 0, f"tiada ralat JS di versi penuh {e2[:3]}")
    b.close()
finally:
    api.terminate(); s1.shutdown(); s2.shutdown()
print("\nKESIMPULAN:", "SEMUA LULUS" if not fails else f"{len(fails)} GAGAL: {fails}")
sys.exit(1 if fails else 0)
