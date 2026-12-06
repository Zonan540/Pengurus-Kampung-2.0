"""Migrasi save 2.11.1 -> 2.11.2: save dicipta oleh sumber 2.11.1 asal (git) dibuka oleh binaan 2.11.2 (PWA), asal yang sama.
Kemudian main dua musim dan import kod .pksave lama. Jalankan: python3 tools/test_migrasi.py (selepas build.py)"""
import asyncio, http.server, json, socketserver, subprocess, tempfile, threading, time
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18772
import os
OLDV = os.environ.get("OLDV", "2.11.1")  # 2.11.1 (git 3cb81a6) atau 2.11.2 (salinan sandaran binaan yang di-deploy)
if OLDV == "2.11.2": OLD = Path("/home/claude/pk-2.11.2-backup/src/index.src.html").read_text(encoding="utf-8")
else: OLD = subprocess.run(["git", "show", "3cb81a6:pwa-full-game/game/src/index.src.html"], cwd=R, capture_output=True, text=True, check=True).stdout
assert f"const VERSION='Versi {OLDV}'" in OLD
T = Path(tempfile.mkdtemp()); (T / "old.html").write_text(OLD, encoding="utf-8")
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(R / "public"), **k)
    def translate_path(s, path):
        return str(T / "old.html") if path.split("?")[0] == "/old.html" else super().translate_path(path)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
threading.Thread(target=socketserver.TCPServer(("127.0.0.1", PORT), H).serve_forever, daemon=True).start()
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
FP = """()=>({user:S.user,mgr:S.manager,seasonNo:S.seasonNo,players:Object.keys(S.players).length,clubs:Object.keys(S.clubs).length,
  club:S.clubs[S.user].name,tl:(S.tlog||[]).length,tr:(S.trophies||[]).length,ver:typeof VERSION!=='undefined'?VERSION:null})"""
PLAY = """(n)=>{let k=0;while(!S.over&&!S.ended&&k<n){if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();k++;if(ERRLOG.length)break}return{k,err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null}}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1000, "height": 900}); pg = await ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await ctx.route("**/api/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"status":"ok"}'))
        await ctx.route("**/googletagmanager.com/**", lambda r: r.abort())
        # simpan dengan versi 2.11.1 asal
        await pg.goto(f"http://127.0.0.1:{PORT}/old.html?seed=11"); await pg.wait_for_timeout(2200)
        ok(f"Versi {OLDV}" == await pg.evaluate("VERSION"), f"halaman lama ialah {OLDV}")
        await pg.evaluate("""()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame()}""")
        await pg.evaluate("()=>{window.sackUser=function(){}}")
        r = await pg.evaluate(PLAY, 70); ok(r["err"] is None, f"2.11.1 main 70 hari tanpa ralat: {r}")
        await pg.evaluate("()=>{saveFlush();saveSlot('auto')}")
        before = await pg.evaluate(FP); code = await pg.evaluate("()=>packS()")
        ok(before["seasonNo"] >= 1 and before["players"] > 300, f"save lama sah: {before}")
        keys_before = await pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('pk')).sort()")
        # lesen supaya pintu tak muncul, kemudian buka 2.11.2 pada asal yang sama
        await pg.evaluate("()=>{localStorage.setItem('pk-lic',JSON.stringify({key:'PK-AAAA-BBBB-CCCC-DDDD',token:'t',ok:Date.now()}));localStorage.setItem('pk-did','device-0000000000000001')}")
        await pg.goto(f"http://127.0.0.1:{PORT}/"); await pg.wait_for_timeout(2500)
        ok(await pg.evaluate("VERSION") == "Versi 2.12", "halaman baharu ialah 2.12")
        ok(not await pg.evaluate("!!document.getElementById('pkgate')"), "lesen sedia ada: tiada pintu")
        ok(await pg.evaluate("S===null"), "2.11.2 mula di skrin tajuk, S belum dimuat")
        await pg.evaluate("()=>{const r=parseSave(localStorage.getItem(skey('auto')));loadState(r.s)}")
        after = await pg.evaluate(FP)
        same = {k: before[k] for k in before if k != "ver"} == {k: after[k] for k in after if k != "ver"}
        ok(same, f"save 2.11.1 dimuat 2.11.2 sama: {after}")
        # main dua musim penuh pada 2.11.2
        for s in range(2):
            r = await pg.evaluate("""()=>{let n=0;while(!S.over&&!S.ended&&n<600){if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}
              const nan=Object.values(S.players).filter(p=>[p.ovr,p.pot,p.age,p.wage].some(v=>typeof v==='number'&&!isFinite(v))).length;
              const o={season:S.seasonNo,nan,err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null};saveFlush();saveSlot('auto');if(S.user&&!S.ended)newSeason();return o}""")
            ok(r["err"] is None and r["nan"] == 0, f"2.11.2 musim {r['season']} selesai tanpa ralat atau NaN")
        # import kod .pksave 2.11.1 ke binaan baharu
        res = await pg.evaluate("""(c)=>{const r=parseSave(c);return {ok:!!r.s,season:r.s&&r.s.seasonNo,user:r.s&&r.s.user}}""", code)
        ok(res["ok"] and res["user"] == before["user"] and res["season"] == before["seasonNo"], f"kod .pksave 2.11.1 boleh diimport: {res}")
        keys_after = await pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('pk3-')).sort()")
        ok(all(k in keys_after for k in keys_before if k.startswith("pk3-")), "kunci simpanan pk3-* kekal (tiada yang hilang)")
        ok(not errs, f"tiada pageerror: {errs[:2]}")
        await b.close()
asyncio.run(main()); print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
