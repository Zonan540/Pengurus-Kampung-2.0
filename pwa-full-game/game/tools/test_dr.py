"""2.12 huru-hara bilik persalinan. Jalankan: PK_DEV=1 python3 tools/build.py && python3 tools/test_dr.py"""
import asyncio, http.server, socketserver, threading
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18781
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
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 420, "height": 900}); pg = await ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await ctx.route("**/api/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"status":"ok"}'))
        await ctx.route("**/googletagmanager.com/**", lambda r: r.abort())
        await pg.goto(f"http://127.0.0.1:{PORT}/?seed=21")
        await pg.evaluate("()=>{localStorage.setItem('pk-lic',JSON.stringify({key:'PK-AAAA-BBBB-CCCC-DDDD',token:'t',ok:Date.now()}));localStorage.setItem('pk-did','device-0000000000000001')}")
        await pg.goto(f"http://127.0.0.1:{PORT}/?seed=21"); await pg.wait_for_timeout(2200)
        await pg.evaluate("""()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame()}""")
        await pg.evaluate("()=>{window.sackUser=function(){}}")
        # 1. panel reda
        await pg.evaluate("UI.view='morale';render()")
        t = (await pg.evaluate("document.body.textContent")).lower(); ok("suasana bilik persalinan" in t and "reda" in t, "panel Reda di Moral skuad")
        # 2. cemburu gaji
        r = await pg.evaluate("""()=>{const c=S.clubs[S.user];const ps=c.players.map(i=>S.players[i]).filter(p=>!p.res&&!p.loan).sort((a,b)=>ability(b)-ability(a));
          const star=ps[0];const peers=ps.slice(1).filter(q=>ability(q)>=ability(star)-2.4).slice(0,3);peers.forEach(q=>{q.wage=1000;q.moved=null;q.mor=70});star.wage=20000;
          const before=peers.map(q=>q.mor);const n0=S.inbox.length;drEnvy(star);
          return{dropped:peers.filter((q,i)=>q.mor<before[i]).length,env:peers.filter(q=>q.env===S.season).length,msg:S.inbox.length>n0&&/cemburu/.test(S.inbox[0].title||S.inbox[0].t||JSON.stringify(S.inbox[0]))}}""")
        ok(r["dropped"] >= 1 and r["env"] == r["dropped"], f"gaji bintang buat rakan setanding cemburu: {r}")
        ok(r["msg"], "mesej inbox cemburu dihantar")
        # 3. tiada kesan bila gaji tak naik jauh
        r = await pg.evaluate("""()=>{const c=S.clubs[S.user];const ps=c.players.map(i=>S.players[i]).filter(p=>!p.res&&!p.loan).sort((a,b)=>ability(b)-ability(a));
          ps.forEach(q=>{q.wage=5000;q.mor=70;delete q.env});const m0=ps.map(q=>q.mor);drEnvy(ps[0]);return ps.some((q,i)=>q.mor!==m0[i])}""")
        ok(r is False, "gaji sama rata: tiada kecemburuan")
        # 4. tegang -> memuncak -> krisis
        await pg.evaluate("""()=>{const T=moraleTiers();window._lead=[...T[0],...T[1]].slice(0,5).map(p=>p.id);window._lead.forEach(id=>S.players[id].mor=25);S.job.conf=70}""")
        await pg.evaluate("drMonth()"); ok(await pg.evaluate("S.dr.lvl")==1, "3+ pemain penting sedih: tahap 1 Tegang")
        ok(await pg.evaluate("S.dr.who.length>=3"), "senarai pemain bising direkod")
        await pg.evaluate("drMonth()"); ok(await pg.evaluate("S.dr.lvl")==2, "bulan seterusnya: tahap 2 Memuncak")
        await pg.evaluate("drMonth()"); ok(await pg.evaluate("S.dr.lvl")==3, "tahap 3 Krisis")
        conf = await pg.evaluate("S.job.conf"); await pg.evaluate("drMonth()"); ok(await pg.evaluate("S.job.conf")<conf and await pg.evaluate("S.dr.lvl")==3, "krisis: keyakinan lembaga turun setiap bulan, tahap tak lebih 3")
        # 5. kesan padanan
        r = await pg.evaluate("""()=>{const id=S.dr.who[0];const other=Object.keys(S.players).find(i=>!S.dr.who.includes(i));return[drMul(id),drMul(other)]}""")
        ok(r[0] < r[1] < 1, f"pemain bising dan lain-lain berprestasi lebih lemah: {r}")
        S_lvl0 = await pg.evaluate("(()=>{const l=S.dr.lvl;S.dr.lvl=0;const v=drMul(S.dr.who[0]);S.dr.lvl=l;return v})()"); ok(S_lvl0 == 1, "tahap Reda: pengganda 1")
        # 6. panel dan bincang
        await pg.evaluate("UI.view='morale';render()"); t = (await pg.evaluate("document.body.textContent")).lower(); ok("krisis" in t and "bincang seorang demi seorang" in t, "panel Krisis dengan butang bincang")
        ok(await pg.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1"), "tiada skrol ke tepi 420px")
        m0 = await pg.evaluate("S.dr.who.map(id=>S.players[id].mor)"); await pg.evaluate("ACT.drtalk()")
        m1 = await pg.evaluate("S.dr.who.map(id=>S.players[id].mor)"); ok(all(a > b for a, b in zip(m1, m0)), f"bincang menaikkan moral: {m0} -> {m1}")
        ok(await pg.evaluate("drCool()")>0, "bincang ada tempoh rehat 7 hari")
        m2 = await pg.evaluate("S.dr.who.map(id=>S.players[id].mor)"); await pg.evaluate("ACT.drtalk()"); ok(await pg.evaluate("S.dr.who.map(id=>S.players[id].mor)")==m2, "bincang kedua serta-merta tidak berkesan")
        await pg.evaluate("closeModal()")
        # 7. reda
        await pg.evaluate("S.players&&window._lead.forEach(id=>S.players[id].mor=80)"); await pg.evaluate("drMonth()")
        ok(await pg.evaluate("S.dr.lvl")==0 and await pg.evaluate("S.dr.who.length")==0, "moral pulih: suasana reda")
        # 8. main 60 hari dengan unrest aktif tanpa ralat, dan musim baharu reset
        await pg.evaluate("window._lead.forEach(id=>S.players[id].mor=20);drMonth();drMonth()")
        r = await pg.evaluate("""()=>{let n=0;while(!S.over&&!S.ended&&n<200){closeModal();closeSummary();if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}return{n,over:S.over,err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null,lvl:S.dr.lvl}}""")
        ok(r["err"] is None and r["over"], f"satu musim penuh dengan unrest aktif tanpa ralat: {r}")
        await pg.evaluate("newSeason()"); ok(await pg.evaluate("S.dr.lvl")==0, "musim baharu menetapkan semula suasana")
        # 9. renew hook
        r = await pg.evaluate("""()=>{const c=S.clubs[S.user];const ps=c.players.map(i=>S.players[i]).filter(p=>!p.res&&!p.loan).sort((a,b)=>ability(b)-ability(a));const cnt=x=>ps.filter(q=>q!==x&&ability(q)>=ability(x)-2.4).length;const star=ps.slice(0,8).sort((a,b)=>cnt(b)-cnt(a))[0];window._pe=ps.filter(q=>q!==star&&ability(q)>=ability(star)-2.4).slice(0,3);window._pe.forEach(q=>{q.wage=1000;q.moved=null;q.mor=70});star.wage=3000;star.ctr=S.season;
          c.wb=1e9;const dem=renewDemand(star,1);const res=renewTalk(star.id,Math.max(dem*1.3,40000),1);return{ok:res.ok,env:window._pe.filter(q=>q.env===S.season).length,np:window._pe.length}}""")
        ok(r["ok"] and r["np"] >= 1 and r["env"] == r["np"], f"sambung kontrak gaji tinggi mencetus cemburu: {r}")
        ok(not errs, f"tiada pageerror: {errs[:2]}")
        await b.close()
asyncio.run(main()); print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
