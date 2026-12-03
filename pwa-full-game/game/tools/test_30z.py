"""3.0 multipemain peringkat 2: dua pelayar berasingan melalui server ujian tempatan.
Jalankan: python3 tools/test_30z.py (selepas PK_DEV=1 python3 tools/build.py). Masa dipendekkan melalui timing."""
import asyncio, os, subprocess, sys, time
from pathlib import Path
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parent.parent
PORT = 18791; URL = f"http://127.0.0.1:{PORT}/?seed=%d"
KEY = "PK-ABCD-EFGH-JKLM-NPQR"; KEY2 = "PK-BBBB-EFGH-JKLM-NPQR"
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
START = """async(a)=>{ACT.newfromtitle();const id=Object.keys(S.clubs).filter(k=>S.clubs[k].tier==3)[a.i];ACT.chalsel('');ACT.selclub(id);document.getElementById('mgr').value=a.mgr;ACT.startgame();
  const r=await (await fetch('/api/activate',{method:'POST',body:JSON.stringify({key:a.key,deviceId:a.dev})})).json();window.LIC={key:a.key,deviceId:a.dev,token:r.token};return r.ok}"""
FAST = "{stepMs:120,pollMs:60,readyMs:6000,lostMs:2500}"

async def main():
    srv = subprocess.Popen(["node", "--experimental-strip-types", str(ROOT / "tools/cloud_server.mts")], env={**os.environ, "PORT": str(PORT)}, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    srv.stdout.readline()
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); errs = []
            async def page(i, seed, mgr):
                ctx = await b.new_context(service_workers="block"); pg = await ctx.new_page()
                pg.on('pageerror', lambda e: errs.append(str(e)))
                await pg.add_init_script("window.PK_GATE_PWA=function(go){go()}")
                await pg.goto(URL % seed); await pg.wait_for_timeout(1200)
                await pg.evaluate("()=>{window.PK_GATE=function(go){go()}}")
                assert await pg.evaluate(START, {"i": i, "mgr": mgr, "key": KEY2 if i else KEY, "dev": "device-%012d" % i})
                return pg
            h = await page(0, 11, "Zonan"); g = await page(1, 12, "Kawan")
            async def host(): 
                await h.evaluate("async()=>{window.N=await mpHost({lic:LIC,timing:%s})}" % FAST); return await h.evaluate("()=>N.code")
            async def join(code): await g.evaluate("async c=>{window.N=await mpJoin({code:c,lic:LIC,timing:%s})}" % FAST, code)
            async def until(pg, expr, sec=40):
                try: await pg.wait_for_function("()=>" + expr, timeout=sec * 1000, polling=50); return True
                except Exception: return False
            career = "()=>{const o=Object.assign({},S);delete o.bld;return JSON.stringify(o)}"
            s0 = [await h.evaluate(career), await g.evaluate(career)]

            # 1. perlawanan penuh
            code = await host(); ok(len(code or "") == 6, f"host dapat kod {code}")
            await join(code)
            ok(await until(h, "N.status==='pre'") and await until(g, "N.view&&N.status==='pre'"), "kedua-dua masuk pra-perlawanan")
            r = await g.evaluate("()=>N.view.sides.map(s=>[s.name,s.mgr,s.on.length])")
            ok(r[0][1] == "Zonan" and r[1][1] == "Kawan" and r[0][2] == r[1][2] == 11, f"kawan nampak dua pasukan {r}")
            await g.evaluate("()=>N.cmd({k:'sub',out:N.view.sides[1].on[5].id,in:N.view.sides[1].bench[1].id})")
            ok(await until(g, "N.view.res.some(x=>x.why==='awal')&&N.view.sides[1].subs===5"), "pertukaran sebelum sepak mula ditolak")
            await h.evaluate("()=>N.ready()"); await g.evaluate("()=>N.ready()")
            ok(await until(g, "N.view.min>=5", 5), "dua-dua Sedia: sepak mula tanpa tunggu kira detik")
            await g.evaluate("()=>{const s=N.view.sides[1];N.cmd({k:'sub',out:s.on.filter(e=>e.pos!=='GK')[0].id,in:s.bench[1].id});N.cmd({k:'ment',v:'G'});N.cmd({k:'form',v:'4-3-3'})}")
            ok(await until(g, "N.view.sides[1].subs===4&&N.view.sides[1].ment==='G'&&N.view.sides[1].form==='4-3-3'"), "arahan kawan berkuat kuasa")
            ok(await until(h, "N.view.notes.some(n=>n.s===1)"), "host dimaklumkan pertukaran kawan")
            await h.evaluate("()=>{const s=N.view.sides[0];N.cmd({k:'sub',out:s.on.filter(e=>e.pos!=='GK')[0].id,in:s.bench[1].id})}")
            ok(await until(g, "N.view.notes.some(n=>n.s===0)&&N.view.log.some(l=>/mod menyerang/.test(l[3]))"), "kawan dimaklumkan pertukaran host; ulasan sampai")
            ok(await until(h, "N.status==='ht'") and await until(g, "N.status==='ht'"), "separuh masa: dua-dua menunggu")
            t = time.time()
            ok(await until(h, "N.status!=='ht'", 12) and time.time() - t > 4, f"tiada Sedia: kira detik habis, sambung sendiri ({time.time()-t:.1f}s)")
            ok(await until(h, "N.status==='done'") and await until(g, "N.status==='done'"), "tamat di dua peranti")
            a = await h.evaluate("()=>[N.view.sc,N.view.log.length,N.view.notes.length,N.view.clock,JSON.stringify(N.view).length]")
            c = await g.evaluate("()=>[N.view.sc,N.view.log.length,N.view.notes.length,N.view.clock,JSON.stringify(N.view).length]")
            ok(a[:4] == c[:4], f"skor, ulasan, notis sama: {a[:4]} (keadaan {a[4]} bait)")
            ok([await h.evaluate(career), await g.evaluate(career)] == s0, "simpanan kerjaya dua peranti tak berubah")
            ok(await g.evaluate("()=>localStorage.getItem('pk3-mp')===null"), "token bilik dibuang selepas tamat")

            # 2. kawan keluar app di tengah perlawanan, kemudian sambung semula
            code = await host(); await join(code); await until(h, "N.status==='pre'"); await until(g, "N.view")
            await h.evaluate("()=>N.ready()"); await g.evaluate("()=>N.ready()"); await until(g, "N.view.min>=3")
            await g.evaluate("()=>{N.closed=true;clearTimeout(N.timer)}")
            ok(await until(h, "N.peerGone&&(N.status==='play'||N.status==='ht')", 10), "kawan senyap: perlawanan host terus")
            await g.evaluate("async()=>{window.N=await mpJoin({resume:true,timing:%s})}" % FAST)
            ok(await until(g, "N.view&&N.view.min>=3"), "kawan masuk semula ke perlawanan sama")
            await g.evaluate("()=>N.cmd({k:'ment',v:'B'})")
            ok(await until(h, "N.view.sides[1].ment==='B'"), "arahan selepas sambung semula diterima")
            # 3. host hilang di tengah perlawanan
            await h.evaluate("()=>{N.closed=true;clearTimeout(N.timer)}")
            ok(await until(g, "N.status==='cancelled'", 10), "host senyap: perlawanan dibatalkan di pihak kawan")
            # 4. kawan hilang sebelum sepak mula
            code = await host(); await join(code); await until(h, "N.status==='pre'"); await g.evaluate("()=>N.leave()")
            ok(await until(h, "N.status==='cancelled'", 10), "putus sebelum sepak mula: batal")
            # kunci sama ditolak
            code = await host()
            await h.evaluate("async c=>{window.N2=await mpJoin({code:c,lic:LIC,timing:%s})}" % FAST, code)
            ok(await h.evaluate("()=>N2.status==='error'&&N2.error==='same_key'"), "kunci sama jadi host dan kawan: ditolak")
            await h.evaluate("()=>N.leave()")
            # 5. kod salah
            await join("ZZZZZZ"); ok(await g.evaluate("()=>N.status==='error'&&N.error==='no_room'"), "kod salah ditolak")
            ok(not errs, f"tiada pageerror {errs[:2]}")
            ok(await h.evaluate("()=>ERRLOG.length") == 0 and await g.evaluate("()=>ERRLOG.length") == 0, "ERRLOG kosong")
            await b.close()
    finally:
        srv.kill()
    print("GAGAL", len(fails)) if fails else print("SEMUA LULUS"); sys.exit(1 if fails else 0)
asyncio.run(main())
