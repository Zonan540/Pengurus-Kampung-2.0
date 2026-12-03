"""Migrasi save game LIVE (main, 2.13.2, SCHEMA 20) -> binaan 3.0 (public/). Jalankan selepas build.py:
python3 tools/test_migrasi30.py   (OLDREF=origin/main secara lalai)"""
import asyncio, http.server, os, socketserver, subprocess, tempfile, threading
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18779
REF = os.environ.get("OLDREF", "origin/main")
OLD = subprocess.run(["git", "show", REF + ":pwa-full-game/game/src/index.src.html"], cwd=R, capture_output=True, text=True, check=True).stdout
assert "const SCHEMA=20" in OLD, "sumber lama bukan SCHEMA 20"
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
    print(("LULUS " if c else "GAGAL ") + m, flush=True)
    if not c: fails.append(m)
FP = """()=>({user:S.user,mgr:S.manager,seasonNo:S.seasonNo,over:!!S.over,players:Object.keys(S.players).length,clubs:Object.keys(S.clubs).length,
  club:S.clubs[S.user].name,squad:Object.values(S.players).filter(p=>p.club===S.user).map(p=>p.name+':'+p.ovr+':'+p.wage).sort().join('|'),
  bal:S.clubs[S.user].bal,tr:(S.trophies||[]).length,tl:(S.tlog||[]).length})"""
PLAY = """(n)=>{let k=0;while(!S.over&&!S.ended&&k<n){if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();k++;if(ERRLOG.length)break}
  return{k,over:!!S.over,err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,240):null}}"""
# (seed, tier kelab, musim penuh sebelum simpan, hari tambahan; None = berhenti di hujung musim)
CASES = [(11, 3, 0, 5), (23, 2, 0, 70), (5, 1, 0, None), (41, 3, 2, 60), (77, 3, 5, 30)]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for seed, tier, seasons, days in CASES:
            tag = f"[seed {seed} tier {tier} +{seasons} musim {'hujung musim' if days is None else str(days)+' hari'}]"
            ctx = await b.new_context(viewport={"width": 1000, "height": 900}); pg = await ctx.new_page()
            errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            await ctx.route("**/api/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"status":"ok"}'))
            await ctx.route("**/googletagmanager.com/**", lambda r: r.abort())
            await pg.goto(f"http://127.0.0.1:{PORT}/old.html?seed={seed}"); await pg.wait_for_timeout(2500)
            await pg.evaluate("(t)=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==t);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame();window.sackUser=function(){}}", tier)
            for _ in range(seasons):
                await pg.evaluate(PLAY, 600); await pg.evaluate("()=>{if(!S.user&&S.job&&S.job.offers&&S.job.offers.length)takeJob(S.job.offers[0].cid);if(S.user&&!S.ended)newSeason()}")
            r = await pg.evaluate(PLAY, 600 if days is None else days)
            ok(r["err"] is None, f"{tag} main versi lama tanpa ralat: {r['err']}")
            await pg.evaluate("()=>{if(!S.user&&S.job&&S.job.offers&&S.job.offers.length)takeJob(S.job.offers[0].cid)}")
            ok(await pg.evaluate("!!S.user&&!S.ended"), f"{tag} pemain masih ada kelab sebelum simpan")
            await pg.evaluate("()=>{saveFlush();saveSlot('auto')}")
            before = await pg.evaluate(FP); code = await pg.evaluate("()=>packS()")
            await pg.evaluate("()=>{localStorage.setItem('pk-lic',JSON.stringify({key:'PK-AAAA-BBBB-CCCC-DDDD',token:'t',ok:Date.now()}));localStorage.setItem('pk-did','device-0000000000000001')}")
            await pg.goto(f"http://127.0.0.1:{PORT}/"); await pg.wait_for_timeout(3000)
            ok(await pg.evaluate("SCHEMA") == 22, f"{tag} halaman baharu SCHEMA 22")
            res = await pg.evaluate("()=>{const r=parseSave(localStorage.getItem(skey('auto')));if(!r.s)return r.err||'kosong';try{loadState(r.s)}catch(e){return String(e)}return null}")
            ok(res is None, f"{tag} auto-save lama dimuat: {res}")
            if res is not None: await ctx.close(); continue
            after = await pg.evaluate(FP)
            diff = [k for k in before if before[k] != after[k]]
            ok(not diff, f"{tag} data sama selepas muat; beza: " + ", ".join(f"{k}: {str(before[k])[:60]} -> {str(after[k])[:60]}" for k in diff))
            await pg.evaluate("()=>{window.sackUser=function(){};UI.view='home';render()}")
            for s in range(3):
                r = await pg.evaluate("""()=>{if(S.over&&!S.ended)newSeason();let n=0;while(!S.over&&!S.ended&&n<600){if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}
                  const nan=Object.values(S.players).filter(p=>[p.ovr,p.pot,p.age,p.wage].some(v=>typeof v==='number'&&!isFinite(v))).length;
                  saveFlush();saveSlot('auto');return{season:S.seasonNo,nan,ended:!!S.ended,user:!!S.user,err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,240):null}}""")
                ok(r["err"] is None and r["nan"] == 0, f"{tag} 3.0 musim {r['season']} tanpa ralat/NaN: {r['err']}")
                if r["ended"] or not r["user"]: break
            for v in ("home", "squad", "league", "saves", "stats", "clubs"):
                await pg.evaluate("(v)=>{if(S.user){UI.view=v;render()}}", v)
            imp = await pg.evaluate("(c)=>{const r=parseSave(c);if(!r.s)return r.err;loadState(r.s);return {season:S.seasonNo,user:S.user}}", code)
            ok(isinstance(imp, dict) and imp["user"] == before["user"] and imp["season"] == before["seasonNo"], f"{tag} kod .pksave lama boleh diimport: {imp}")
            ok(not errs, f"{tag} tiada pageerror: {errs[:2]}")
            await ctx.close()
        await b.close()
asyncio.run(main()); print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
