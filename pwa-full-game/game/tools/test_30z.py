"""3.0 multipemain peringkat 2 dan 3a (logik bilik): dua pelayar berasingan melalui server ujian tempatan.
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
FAST = "{stepMs:120,pollMs:60,readyMs:6000,lobbyMs:9000,setMs:5000,revealMs:1500,graceMs:1500,lostMs:2500,awayMs:12000}"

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
            ok(await until(h, "N.status==='lobby'") and await until(g, "N.view&&N.status==='lobby'"), "kedua-dua masuk bilik")
            r = await g.evaluate("()=>[N.view.mode,N.view.sides.map(s=>[s.mgr,Object.keys(s).sort().join()])]")
            ok(r[0] == "seimbang" and [x[0] for x in r[1]] == ["Zonan", "Kawan"] and r[1][0][1] == "kit,mgr,name,tier", f"bilik: mod Seimbang, hanya nama dan pengurus {r}")
            ok(await g.evaluate("()=>N.cmd({k:'ment',v:'G'}).why==='belum'") and await h.evaluate("()=>N.cmd({k:'ment',v:'G'}).why==='belum'"), "tiada arahan semasa dalam bilik")
            ok(await h.evaluate("()=>N.setMode('asal')&&N.view.mode==='asal'") and await until(g, "N.view.mode==='asal'"), "host tukar suis, kawan nampak")
            await h.evaluate("()=>N.setMode('seimbang')")
            await g.evaluate("()=>{N.draft.lu.form='4-3-3';N.draft.tac.form='4-3-3';N.draft.lu.ment='B';N.ready()}")
            ok(await until(h, "N.view.ready[1]===1&&N.status==='lobby'") and await until(g, "N.view.ready[1]===1"), "kawan Sedia: tunggu host")
            ok(await h.evaluate("()=>N.deadline-Date.now()>3000&&N.deadline-Date.now()<=5000&&N.setMode('asal')===false"), "kira detik 3 minit (dipendekkan) bermula, suis dikunci")
            await h.evaluate("()=>N.ready()")
            ok(await until(h, "N.status==='reveal'", 5) and await until(g, "N.status==='reveal'", 5), "dua-dua Sedia: paparan sebelum sepak mula")
            r = await g.evaluate("()=>[N.view.sides.map(s=>[s.form,s.ment,s.on.length]),N.view.cards.map(c=>c&&[c.mgr,c.ovr]),typeof N.view.night,N.view.venue,N.view.mode]")
            ok(r[0][1] == ["4-3-3", "B", 11] and r[1][0][0] == "Zonan" and r[1][1][0] == "Kawan" and r[2] == "boolean" and "Bukit Jalil" in r[3] and r[4] == "seimbang", f"susunan Sedia kawan dipakai; dua kad kelab; siang/malam; stadium {r}")
            ok(await g.evaluate("()=>N.cmd({k:'ment',v:'G'}).why==='belum'"), "paparan 15 saat: tonton sahaja")
            ok(await g.evaluate("async()=>{const c=document.createElement('canvas');await drawCardD(c,N.view.cards[0],'SEIMBANG');return c.width===1080&&c.height===1350}"), "kad kelab lawan boleh dilukis dengan label SEIMBANG")
            t = time.time()
            ok(await until(g, "N.view.min>=5", 6) and time.time() - t > .8, f"selepas paparan, sepak mula sendiri ({time.time()-t:.1f}s)")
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
            ok(await g.evaluate("()=>localStorage.getItem('pk3-mp')!==null&&!N.closed"), "bilik kekal selepas tamat (token disimpan)")
            await g.evaluate("()=>N.leave()")
            ok(await g.evaluate("()=>localStorage.getItem('pk3-mp')===null") and await until(h, "N.closed"), "keluar: token dibuang, host tahu bilik ditutup")

            # 2. kawan keluar app di tengah perlawanan, kemudian sambung semula
            code = await host(); await join(code); await until(h, "N.status==='lobby'"); await until(g, "N.view")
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
            code = await host(); await join(code); await until(h, "N.status==='lobby'"); await g.evaluate("()=>N.leave()")
            ok(await until(h, "N.status==='cancelled'", 10), "putus sebelum sepak mula: batal")
            # kunci sama ditolak
            code = await host()
            await h.evaluate("async c=>{window.N2=await mpJoin({code:c,lic:LIC,timing:%s})}" % FAST, code)
            ok(await h.evaluate("()=>N2.status==='error'&&N2.error==='same_key'"), "kunci sama jadi host dan kawan: ditolak")
            await h.evaluate("()=>N.leave()")
            # masa tamat: host Sedia, kawan tidak > susunan kawan dihantar sendiri
            code = await host(); await join(code); await until(h, "N.status==='lobby'"); await until(g, "N.view&&N.status==='lobby'")
            await g.evaluate("()=>{N.draft.lu.ment='G'}"); t = time.time(); await h.evaluate("()=>N.ready()")
            ok(await until(h, "N.status==='reveal'", 12) and time.time() - t > 4 and await h.evaluate("()=>N.view.sides[1].ment==='G'"), f"kawan tak tekan: masa habis, susunan terakhir dipakai ({time.time()-t:.1f}s)")
            await h.evaluate("()=>N.leave()"); await until(g, "N.status==='cancelled'")
            # kawan Sedia, host tidak
            code = await host(); await join(code); await until(h, "N.status==='lobby'"); await until(g, "N.view&&N.status==='lobby'")
            await h.evaluate("()=>{N.draft.lu.ment='B'}"); await g.evaluate("()=>N.ready()")
            ok(await until(h, "N.status==='reveal'", 12) and await h.evaluate("()=>N.view.sides[0].ment==='B'"), "host tak tekan: masa habis, susunan terakhir host dipakai")
            await h.evaluate("()=>N.leave()"); await until(g, "N.status==='cancelled'")
            # tiada siapa tekan Sedia
            code = await host(); await join(code); await until(h, "N.status==='lobby'"); t = time.time()
            ok(await until(h, "N.status==='cancelled'&&N.error==='idle'", 14) and time.time() - t > 7, f"tiada siapa Sedia: bilik tutup ({time.time()-t:.1f}s)")
            ok(await until(g, "N.status==='cancelled'&&N.error==='idle'"), "kawan dimaklumkan bilik tutup kerana tiada Sedia")
            # host keluar ke WhatsApp (app digantung lebih lama daripada had perlawanan): bilik mesti hidup
            nap = lambda pg, ms: asyncio.create_task(pg.evaluate("ms=>{const e=Date.now()+ms;while(Date.now()<e){}}", ms))
            await h.evaluate("async()=>{window.N=await mpHost({lic:LIC,timing:Object.assign(%s,{lobbyMs:40000})})}" % FAST); code = await h.evaluate("()=>N.code"); await h.wait_for_timeout(300)   # bilik lebih panjang daripada jumlah rehat dalam ujian
            z = nap(h, 6000); await asyncio.sleep(3.5); await join(code); await g.wait_for_timeout(600)
            ok(await g.evaluate("()=>N.status==='wait'&&!N.closed"), "kawan masuk semasa host di luar: menunggu, tak dibatalkan")
            await z
            ok(await until(h, "N.status==='lobby'", 5) and await until(g, "N.status==='lobby'", 5), "host kembali: dua-dua masuk bilik")
            z = nap(h, 4000); await z; await h.wait_for_timeout(500)
            ok(await h.evaluate("()=>N.status==='lobby'") and await g.evaluate("()=>N.status==='lobby'"), "host keluar sekejap dari bilik: bilik kekal")
            z = nap(g, 4000); await z; await h.wait_for_timeout(500)
            ok(await h.evaluate("()=>N.status==='lobby'") and await g.evaluate("()=>N.status==='lobby'"), "kawan keluar sekejap dari bilik: bilik kekal")
            await g.evaluate("()=>{N.draft.lu.form='3-5-2';N.draft.tac.form='3-5-2';N.ready()}"); await h.evaluate("()=>N.ready()")
            ok(await until(h, "N.status==='reveal'", 6) and await h.evaluate("()=>N.view.cards[1].form==='3-5-2'&&N.view.sides[1].form==='3-5-2'"), "kad kelab ikut formasi yang dipilih dalam bilik")
            await h.evaluate("()=>N.leave()"); await until(g, "N.status==='cancelled'")
            # 5. kod salah
            await join("ZZZZZZ"); ok(await g.evaluate("()=>N.status==='error'&&N.error==='no_room'"), "kod salah ditolak")
            ok(not errs, f"tiada pageerror {errs[:2]}")
            ok(await h.evaluate("()=>ERRLOG.length") == 0 and await g.evaluate("()=>ERRLOG.length") == 0, "ERRLOG kosong")
            await b.close()
    finally:
        srv.kill()
    print("GAGAL", len(fails)) if fails else print("SEMUA LULUS"); sys.exit(1 if fails else 0)
asyncio.run(main())
