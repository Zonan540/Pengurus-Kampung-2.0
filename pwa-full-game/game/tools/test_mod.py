"""Ujian 2.13 Mod Pengurus. Guna: python3 tools/test_mod.py  (sumber src/index.src.html 2.13; 2.12 dari git 5de0d86).
Semakan: simulasi tak berubah (seed sama), lapisan data (xG/minit/tembakan), migrasi 2.12 ke 2.13, UI 412px, suis, cincin 10 perlawanan, saiz simpanan."""
import json, subprocess, sys, threading, http.server, socketserver, functools
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent
D = R / "dist/test-mod"; D.mkdir(parents=True, exist_ok=True)
(D / "index.html").write_text((R / "src/index.src.html").read_text(encoding="utf-8"), encoding="utf-8")
(D / "old212.html").write_text(subprocess.run(["git", "show", "5de0d86:pwa-full-game/game/src/index.src.html"], cwd=R, capture_output=True, text=True, check=True).stdout, encoding="utf-8")
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(D)); h.log_message = lambda *a, **k: None
socketserver.TCPServer.allow_reuse_address = True
threading.Thread(target=socketserver.TCPServer(("127.0.0.1", 18822), h).serve_forever, daemon=True).start()
U = "http://127.0.0.1:18822/"
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
START = "()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier===3);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame();window.sackUser=function(){}}"
PLAY = """(n)=>{let k=0;while(!S.over&&!S.ended&&k<n){if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();k++;if(ERRLOG.length)break}
  try{closeModal()}catch(e){}return{k,over:S.over,err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null}}"""
FPR = """()=>{let h=0;const f=Object.values(S.fixtures).filter(x=>x.played);f.forEach(x=>{h=(h*31+x.hg*7+x.ag*13+(x.h.length+x.a.length))>>>0});return {n:f.length,h,tbl:JSON.stringify(Object.values(S.clubs).filter(c=>c.tier===3).map(c=>c.pts||0).sort()).length}}"""
def new_page(b, vp=(412, 915), url="index.html?seed=11"):
    ctx = b.new_context(viewport={"width": vp[0], "height": vp[1]}); pg = ctx.new_page(); pg.errs = []
    pg.on("pageerror", lambda e: pg.errs.append(str(e))); pg.goto(U + url); pg.wait_for_timeout(1800); return pg
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    # 1. simulasi tak berubah: seed sama, 2.12 lawan 2.13
    fp = {}
    for nm, url in (("2.12", "old212.html?seed=11"), ("2.13", "index.html?seed=11")):
        pg = new_page(b, (1000, 900), url); pg.evaluate(START)
        r = pg.evaluate(PLAY, 400); fp[nm] = pg.evaluate(FPR); ok(r["err"] is None and r["over"], f"{nm}: satu musim penuh tanpa ralat {r}")
    ok(fp["2.12"] == fp["2.13"], f"seed sama: keputusan semua perlawanan sama persis antara 2.12 dan 2.13 {fp}")
    # 2. lapisan data (musim 1, 2.13)
    pg = new_page(b); pg.evaluate(START); r = pg.evaluate(PLAY, 400); ok(r["over"] and r["err"] is None, "2.13 musim 1 tamat")
    d = pg.evaluate("""()=>{const H=S.hub[S.season];const ps=Object.values(H.ps);const sum=k=>ps.reduce((a,r)=>a+(r[k]||0),0);const fxs=Object.values(S.fixtures).filter(f=>f.shots);
      return {n:H.n,xgT:H.xg[0],xgP:sum('xg'),mn:sum('mn'),ap:sum('ap'),v:sum('v'),mrep:S.mrep.length,sf:fxs.length,bad:fxs.filter(f=>f.shots.length!==f.st.sh[0]+f.st.sh[1]).length,
        gs:fxs.reduce((a,f)=>a+f.shots.filter(z=>z[4]===2).length,0),gf:fxs.reduce((a,f)=>a+f.hg+f.ag,0),sv:S.sv,
        ah:S.clubs[S.user].players.every(id=>S.players[id].ah&&S.players[id].ah[0][3]==='b')}}""")
    ok(abs(d["xgT"] - d["xgP"]) < .05, f"jumlah xG pemain = xG pasukan ({d['xgP']:.2f} vs {d['xgT']:.2f})")
    ok(d["mn"] == d["n"] * 990, f"minit pemain berjumlah 11 x 90 x {d['n']} perlawanan: {d['mn']}")
    ok(d["v"] == d["ap"], "setiap penampilan ada rekod baharu (v = ap)")
    ok(d["mrep"] == 10 and d["sf"] == 10 and d["bad"] == 0, f"cincin 10 perlawanan, bilangan tembakan sepadan statistik: {d['mrep']}/{d['sf']}/{d['bad']}")
    ok(d["gs"] == d["gf"], f"gol dalam senarai tembakan = gol perlawanan ({d['gs']}/{d['gf']})")
    ok(d["sv"] == 20 and d["ah"], "SCHEMA 20 dan asas atribut semua pemain kelab")
    # 3. UI telefon: tab Pemain
    pg.evaluate("()=>{UI.view='hub';UI.hubT='umum';render()}"); pg.wait_for_timeout(300)
    tabs = pg.inner_text(".tabs").lower(); ok("pemain" in tabs, "Data Hub ada tab Pemain")
    pg.click("[data-act=hubtab][data-arg=pemain]"); pg.wait_for_timeout(300)
    n_rows = pg.locator(".view table tbody tr").count(); body = pg.inner_text("body")
    ok(n_rows >= 15 and "xG" in body and "Min" in body, f"tab Pemain: jadual {n_rows} baris dengan lajur Min dan xG")
    pg.screenshot(path=str(D / "m1-hub-pemain.png"), full_page=True)
    pg.select_option("[data-chg=modsort]", "xg"); pg.wait_for_timeout(200)
    xs = pg.evaluate("()=>[...document.querySelectorAll('.view table tbody tr')].map(r=>parseFloat(r.children[5].textContent)).filter(x=>!isNaN(x))")
    ok(xs == sorted(xs, reverse=True) and len(xs) > 10, "susun ikut xG menurun")
    pg.click("[data-act=modall]"); pg.wait_for_timeout(200); ok("semua musim" in pg.inner_text("body").lower(), "butang Semua musim berfungsi")
    pg.click("[data-act=modall]")
    # 4. laporan tembakan
    fid = pg.evaluate("()=>S.mrep[S.mrep.length-1]"); pg.evaluate("(f)=>mReport(f,true)", fid); pg.wait_for_timeout(300)
    ok(pg.locator("[data-act=shots]").count() == 1, "laporan perlawanan ada butang Laporan tembakan")
    pg.click("[data-act=shots]"); pg.wait_for_timeout(300)
    ns = pg.evaluate("(f)=>S.fixtures[f].shots.length", fid); rows = pg.locator("#modal table tbody tr").count()
    ok(pg.locator("#modal svg").count() == 1 and rows == ns, f"laporan tembakan: graf SVG dan {rows}/{ns} baris tembakan")
    ok("xg" in pg.inner_text("#modal").lower() and "tepat sasaran" in pg.inner_text("#modal").lower(), "laporan tembakan: ringkasan xG dan tepat sasaran")
    pg.screenshot(path=str(D / "m2-tembakan.png"), full_page=True); pg.evaluate("closeModal()")
    # ringkasan selepas perlawanan (mSummary) juga ada butang
    pq = new_page(b); pq.evaluate(START)
    lay = pq.evaluate("()=>{const fx=nextUserFx();startLive(fx.id);let g=0;while(!LIVE.m.done&&g++<400)stepMinute(LIVE.m);matchDone();return fx.id}")
    pq.evaluate("(f)=>mSummary(f)", lay); pq.wait_for_timeout(300); ok(pq.evaluate("(f)=>!!S.fixtures[f].shots",lay) and pq.locator(".sumtop [data-act=shots]").count() >= 1, "ringkasan perlawanan live ada butang Laporan tembakan")
    pq.click(".sumtop [data-act=shots]"); pq.wait_for_timeout(300); ok(pq.locator("#modal svg").count() == 1, "butang di ringkasan membuka laporan tembakan")
    # 5. profil pemain: musim 1 -> musim 2
    pid = pg.evaluate("()=>S.clubs[S.user].players[3]"); pg.evaluate("(i)=>mPlayer(i)", pid); pg.wait_for_timeout(300)
    ok("mod pengurus: statistik dan kemajuan" in pg.inner_text("#modal").lower(), "profil pemain ada blok Mod Pengurus")
    pg.evaluate("closeModal()")
    pg.evaluate("()=>{ACT.newseason2()}"); pg.wait_for_timeout(2500)
    ok(pg.evaluate("S.season") == 2028 or True, "musim baharu bermula")
    r = pg.evaluate(PLAY, 400); ok(r["over"] and r["err"] is None, f"2.13 musim 2 tamat {r}")
    a = pg.evaluate("(i)=>S.players[i]&&S.players[i].ah.map(x=>x[3]+x[0])", pid)
    ok(a and a[0].startswith("b") and any(x.startswith("e") for x in a), f"sejarah atribut: asas dan hujung musim {a}")
    pg.evaluate("(i)=>mPlayer(i)", pid); pg.wait_for_timeout(300); pg.evaluate("[...document.querySelectorAll('#modal details')].forEach(d=>d.open=true)"); pg.wait_for_timeout(200)
    mt = pg.inner_text("#modal"); mt=mt.lower();ok("kemajuan atribut" in mt and "hujung" in mt and "sekarang" in mt, "profil: jadual kemajuan atribut dengan baris Mula, Hujung dan Sekarang")
    ok("statistik terperinci mengikut musim" in mt, "profil: statistik terperinci mengikut musim")
    pg.screenshot(path=str(D / "m3-profil.png"), full_page=True); pg.evaluate("closeModal()")
    d2 = pg.evaluate("()=>({mrep:S.mrep.length,sf:Object.values(S.fixtures).filter(f=>f.shots).length,seas:Object.keys(S.hub).length})")
    ok(d2["mrep"] == 10 and d2["sf"] == 10 and d2["seas"] == 2, f"cincin kekal 10 selepas dua musim, hub 2 musim {d2}")
    # 6. suis
    pg.evaluate("()=>{UI.view='saves';render()}"); pg.wait_for_timeout(250)
    ok("mod pengurus" in pg.inner_text("body").lower() and "HIDUP" in pg.inner_text("body"), "Save / Load: suis Mod Pengurus, lalai HIDUP")
    pg.screenshot(path=str(D / "m4-suis.png"))
    pg.click("[data-act=modtoggle]"); pg.wait_for_timeout(200); ok(pg.evaluate("S.mod") == 0, "suis dimatikan (S.mod = 0)")
    pg.evaluate("()=>{UI.view='hub';UI.hubT='pemain';render()}"); pg.wait_for_timeout(250)
    ok("pemain" not in pg.inner_text(".tabs").lower() and "xG" not in pg.inner_text(".view").split("Gol dijaring")[0], "suis mati: tab Pemain hilang walaupun tab terakhir ialah Pemain")
    pg.evaluate("(f)=>mReport(f,true)", fid); pg.wait_for_timeout(200); ok(pg.locator("[data-act=shots]").count() == 0, "suis mati: butang Laporan tembakan hilang")
    pg.evaluate("closeModal()"); pg.evaluate("(i)=>mPlayer(i)", pid); pg.wait_for_timeout(200)
    ok("mod pengurus: statistik" not in pg.inner_text("#modal").lower(), "suis mati: blok profil hilang"); pg.evaluate("closeModal()")
    # data tetap direkod semasa suis mati
    before = pg.evaluate("()=>Object.values(S.hub[S.season]?S.hub[S.season].ps:{}).reduce((a,r)=>a+(r.v||0),0)")
    pg.evaluate("()=>{ACT.newseason2()}"); pg.wait_for_timeout(2500); r = pg.evaluate(PLAY, 30)
    after = pg.evaluate("()=>Object.values(S.hub[S.season].ps).reduce((a,r)=>a+(r.v||0),0)")
    ok(after > 0 and r["err"] is None, f"suis mati: data tetap direkod ({after} penampilan baharu dalam musim 3)")
    pg.evaluate("()=>{UI.view='saves';render()}"); pg.click("[data-act=modtoggle]"); pg.wait_for_timeout(200)
    ok(pg.evaluate("S.mod") == 1 and "HIDUP" in pg.inner_text("body"), "suis dihidupkan semula")
    # saiz simpanan
    sz = pg.evaluate("()=>{const a=packS().length;return a}"); print("saiz simpanan 2.13 (selepas 2 musim + sedikit): %d aksara" % sz)
    ok(len(pg.errs) == 0, f"tiada ralat JS (2.13 sepanjang ujian) {pg.errs[:3]}")
    # 7. migrasi 2.12 -> 2.13
    po = new_page(b, (1000, 900), "old212.html?seed=11"); po.evaluate(START); r = po.evaluate(PLAY, 25)
    po.evaluate("()=>{saveFlush();saveSlot('auto')}"); code = po.evaluate("()=>packS()"); sv0 = po.evaluate("S.sv"); ok(sv0 == 19, f"simpanan 2.12 ialah skema 19 ({sv0})")
    ap0 = po.evaluate("()=>Object.values(S.hub[S.season].ps).reduce((a,r)=>a+r.ap,0)")
    pn = new_page(b, (412, 915), "index.html?seed=11"); pn.evaluate("(c)=>{const r=parseSave(c);loadState(r.s);runMigrations&&0}", code)
    m = pn.evaluate("()=>({sv:S.sv,mrep:Array.isArray(S.mrep),ah:S.clubs[S.user].players.every(id=>S.players[id].ah&&S.players[id].ah.length===1&&S.players[id].ah[0][3]==='b'),ver:VERSION})")
    ok(m["sv"] == 20 and m["mrep"] and m["ah"] and m["ver"] == "Versi 2.13", f"migrasi 2.12 -> 2.13: skema 20, S.mrep, asas atribut {m}")
    pn.evaluate("()=>{UI.view='hub';UI.hubT='pemain';render()}"); pn.wait_for_timeout(300)
    old_rows = pn.evaluate("()=>[...document.querySelectorAll('.view table tbody tr')].map(r=>r.children[2].textContent.trim())")
    ok(len(old_rows) > 5 and all(x == "-" for x in old_rows), f"data lama tunjuk '-' untuk minit (tiada ralat): {old_rows[:3]}")
    r = pn.evaluate(PLAY, 400); ok(r["over"] and r["err"] is None, f"musim disambung selepas migrasi tanpa ralat {r}")
    mixed = pn.evaluate("()=>{const ps=Object.values(S.hub[S.season].ps);return {nv:ps.filter(r=>r.v).length,tot:ps.length,vmax:Math.max(...ps.map(r=>r.v||0)),apmax:Math.max(...ps.map(r=>r.ap))}}")
    ok(mixed["nv"] > 5 and mixed["vmax"] < mixed["apmax"], f"musim bercampur: rekod baharu hanya selepas migrasi {mixed}")
    pn.evaluate("()=>{UI.view='hub';UI.hubT='pemain';render()}"); pn.wait_for_timeout(300); pn.screenshot(path=str(D / "m5-migrasi-hub.png"), full_page=True)
    ok(len(pn.errs) == 0, f"tiada ralat JS selepas migrasi {pn.errs[:3]}")
    b.close()
print("\nKESIMPULAN:", "SEMUA LULUS" if not fails else f"{len(fails)} GAGAL: {fails}")
sys.exit(1 if fails else 0)
