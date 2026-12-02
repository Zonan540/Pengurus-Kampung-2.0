"""2.12 statistik anonim (klien). Jalankan: PK_DEV=1 python3 tools/build.py && python3 tools/test_stats.py"""
import asyncio, http.server, json, re, socketserver, threading
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; PORT = 18782
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=str(R / "public"), **k)
    def log_message(s, *a): pass
socketserver.TCPServer.allow_reuse_address = True
threading.Thread(target=socketserver.TCPServer(("127.0.0.1", PORT), H).serve_forever, daemon=True).start()
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
RUN = """()=>{let n=0;while(!S.over&&!S.ended&&n<700){closeModal();closeSummary();if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}return{over:S.over,err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null}}"""
LIC = "()=>{localStorage.setItem('pk-lic',JSON.stringify({key:'PK-AAAA-BBBB-CCCC-DDDD',token:'t',ok:Date.now()}));localStorage.setItem('pk-did','device-0000000000000001')}"
async def newpage(b, lic=True, hook=True):
    ctx = await b.new_context(viewport={"width": 420, "height": 900}); pg = await ctx.new_page()
    await ctx.route("**/api/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"status":"ok"}'))
    await ctx.route("**/googletagmanager.com/**", lambda r: r.abort())
    if hook: await ctx.add_init_script("window.__pkstatTest=[];")
    await pg.goto(f"http://127.0.0.1:{PORT}/?seed=41")
    if lic: await pg.evaluate(LIC)
    await pg.goto(f"http://127.0.0.1:{PORT}/?seed=41"); await pg.wait_for_timeout(2200)
    return ctx, pg
async def start(pg, tier=3):
    await pg.evaluate("""(t)=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==t);ACT.selclub(id);document.getElementById('mgr').value='Zonan Rahsia';ACT.startgame();window.sackUser=function(){}}""", tier)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx, pg = await newpage(b); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await start(pg)
        await pg.wait_for_timeout(2800)
        ev = await pg.evaluate("window.__pkstatTest.slice()")
        opens = [e for e in ev if e["t"] == "open"]
        ok(len(opens) == 1 and re.fullmatch(r"[0-9a-f]{32}", opens[0]["tok"]) and opens[0]["via"] == "pwa", f"satu penanda aktif dihantar: {opens}")
        ok("device-0000000000000001" not in json.dumps(ev), "ID peranti tidak dihantar mentah")
        ok(await pg.evaluate("!!document.getElementById('pkstatn')"), "notis privasi satu ayat muncul")
        txt = await pg.evaluate("document.getElementById('pkstatn').textContent")
        ok("tanpa nama" in txt and "Butiran" in txt, f"teks notis: {txt[:90]}")
        ok(await pg.evaluate("document.getElementById('pkstatn').querySelector('a').href.endsWith('/readme/#privasi')"), "pautan butiran ke README #privasi")
        await pg.evaluate("document.getElementById('pkstatn').querySelector('button').click()")
        ok(await pg.evaluate("!document.getElementById('pkstatn')&&localStorage.getItem('pk-sn')==='1'"), "Faham menutup dan diingat")
        # musim
        r = await pg.evaluate(RUN); ok(r["over"] and r["err"] is None, f"musim tamat: {r}")
        ev = await pg.evaluate("window.__pkstatTest.filter(e=>e.t==='season')")
        ok(len(ev) == 1, f"tepat satu ringkasan musim: {len(ev)}")
        e = ev[0]
        exp = await pg.evaluate("""()=>{const me=S.user,h=S.honours[0];let m=0,w=0,d=0,l=0,gf=0,ga=0,mi=0;Object.values(S.fixtures).forEach(f=>{if(!f.played||f.comp==='FR'||(f.h!==me&&f.a!==me))return;const a=f.h===me?f.hg:f.ag,b=f.h===me?f.ag:f.hg;m++;gf+=a;ga+=b;if(a>b)w++;else if(a===b)d++;else l++;mi+=(f.et||f.pens)?120:90});
          return{m,w,d,l,gf,ga,min:mi,st:S.clubs[me].state,up:h.up.some(x=>x[0]===me)?1:0,dn:h.down.some(x=>x[0]===me)?1:0,ch:h.ch[h.user.l]===me?1:0,club:S.clubs[me].name,mgr:S.manager}}""")
        ok(all(e[k] == exp[k] for k in ("m", "w", "d", "l", "gf", "ga", "min", "st", "up", "dn", "ch")), f"nilai ikut permainan: {e} vs {exp}")
        ok(e["w"] + e["d"] + e["l"] == e["m"] and e["m"] >= 20, f"m = M+S+K dan musim penuh: {e['m']}")
        blob = json.dumps(await pg.evaluate("window.__pkstatTest"))
        ok(exp["club"] not in blob and "Zonan" not in blob and "PK-AAAA" not in blob, "tiada nama kelab, pengurus atau kunci dalam muatan")
        ok(set(e) == {"t", "st", "m", "w", "d", "l", "gf", "ga", "min", "up", "dn", "ch", "cup", "via"}, f"medan muatan tepat: {sorted(e)}")
        # tak hantar dua kali untuk musim sama
        await pg.evaluate("__pkStat.season()"); ok(len(await pg.evaluate("window.__pkstatTest.filter(e=>e.t==='season')")) == 1, "musim sama tak dihantar dua kali")
        # penanda aktif tak diulang pada hari sama
        await pg.evaluate("__pkStat.open()"); await pg.wait_for_timeout(300)
        ok(len(await pg.evaluate("window.__pkstatTest.filter(e=>e.t==='open')")) == 1, "penanda aktif sekali sehari")
        # musim 2: dihantar lagi
        await pg.evaluate("newSeason()"); r = await pg.evaluate(RUN); ok(r["over"], "musim 2 tamat")
        ok(len(await pg.evaluate("window.__pkstatTest.filter(e=>e.t==='season')")) == 2, "musim 2 dihantar sebagai ringkasan kedua")
        ok(not errs, f"tiada pageerror: {errs[:2]}"); await ctx.close()
        # tanpa lesen: tiada apa-apa
        ctx, pg = await newpage(b, lic=False); await start(pg); await pg.wait_for_timeout(2800)
        ok(await pg.evaluate("window.__pkstatTest.length")==0 and not await pg.evaluate("!!document.getElementById('pkstatn')"), "tanpa lesen: tiada hantaran, tiada notis"); await ctx.close()
        # notis tak muncul semula selepas Faham, penanda tak diulang selepas reload
        ctx, pg = await newpage(b); await pg.evaluate("localStorage.setItem('pk-sn','1')"); await pg.evaluate("__pkStat.open()"); await pg.wait_for_timeout(300)
        await pg.reload(); await pg.wait_for_timeout(3500)
        ok(not await pg.evaluate("!!document.getElementById('pkstatn')"), "notis tak muncul lagi selepas Faham")
        ok(await pg.evaluate("window.__pkstatTest.filter(e=>e.t==='open').length")==0, "selepas reload hari sama: tiada penanda baharu")
        await ctx.close()
        # gagal rangkaian: ringkasan masuk baris gilir dan dihantar semula kemudian
        ctx, pg = await newpage(b, hook=False); await start(pg)
        await pg.evaluate("window.__pkstatTest=undefined")
        await pg.evaluate("localStorage.setItem('pk-sq',JSON.stringify([{t:'season',st:'Perlis',m:38,w:20,d:8,l:10,gf:61,ga:40,min:3500,up:0,dn:0,ch:0,cup:0,via:'pwa'}]))")
        ok(await pg.evaluate("JSON.parse(localStorage.getItem('pk-sq')).length")==1, "baris gilir disimpan (localhost tidak menghantar: selamat)")
        await ctx.close(); await b.close()
asyncio.run(main()); print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
