"""Gambar skrin bilik multipemain pada lebar telefon (dua pelayar) + semakan asas UI.
Jalankan selepas PK_DEV=1 python3 tools/build.py: python3 tools/shot_mp.py /tmp/mp/shot"""
import asyncio, os, subprocess, sys
from pathlib import Path
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/mp/shot"); OUT.mkdir(parents=True, exist_ok=True)
PORT = 18794; URL = f"http://127.0.0.1:{PORT}/?seed=%d"
KEY = "PK-ABCD-EFGH-JKLM-NPQR"; KEY2 = "PK-BBBB-EFGH-JKLM-NPQR"
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
START = """async(a)=>{ACT.newfromtitle();const id=Object.keys(S.clubs).filter(k=>S.clubs[k].tier==a.t)[a.i];ACT.chalsel('');ACT.selclub(id);document.getElementById('mgr').value=a.mgr;ACT.startgame();
  const r=await (await fetch('/api/activate',{method:'POST',body:JSON.stringify({key:a.key,deviceId:a.dev})})).json();MPU.test={lic:{key:a.key,deviceId:a.dev,token:r.token}};return r.ok}"""
async def main():
    srv = subprocess.Popen(["node", "--experimental-strip-types", str(ROOT / "tools/cloud_server.mts")], env={**os.environ, "PORT": str(PORT)}, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    srv.stdout.readline()
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); errs = []
            async def page(i, seed, mgr, tier):
                ctx = await b.new_context(service_workers="block", viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True); pg = await ctx.new_page()
                pg.on('pageerror', lambda e: errs.append(str(e)))
                await pg.add_init_script("window.PK_GATE_PWA=function(go){go()}")
                await pg.goto(URL % seed); await pg.wait_for_timeout(1200)
                await pg.evaluate("()=>{window.PK_GATE=function(go){go()}}")
                assert await pg.evaluate(START, {"i": i, "t": tier, "mgr": mgr, "key": KEY2 if i else KEY, "dev": "device-%012d" % i})
                await pg.evaluate("()=>{const q=document.getElementById('pkgate');if(q)q.remove();document.getElementById('modal').innerHTML='';const x=document.getElementById('toast');if(x)x.remove()}")
                return pg
            h = await page(0, 11, "Zonan", 3); g = await page(1, 12, "Faizal", 3)
            career = "()=>{const o=Object.assign({},S);delete o.bld;return JSON.stringify(o)}"
            s0 = [await h.evaluate(career), await g.evaluate(career)]
            shot = lambda pg, n, full=False: pg.screenshot(path=str(OUT / f"{n}.png"), full_page=False)
            tap = lambda pg, act, arg=None: pg.click(f'#mpx [data-act="{act}"]' + (f'[data-arg="{arg}"]' if arg is not None else ""))
            until = lambda pg, expr, sec=30: pg.wait_for_function("()=>" + expr, timeout=sec * 1000, polling=100)
            ok(await h.locator('[data-act="mpopen"]').count() >= 1, "butang Main dengan kawan di Utama")
            await h.click('[data-act="mpopen"]'); await g.click('[data-act="mpopen"]')
            await shot(h, "1-masuk")
            await tap(h, "mpcreate"); await until(h, "MPU.N&&MPU.N.code"); await h.wait_for_timeout(400)
            await shot(h, "2-kod")
            await h.evaluate("()=>{window.SHARED=null;navigator.share=async d=>{window.SHARED=d.text}}"); await tap(h, "mpshare")
            ok(await h.evaluate("()=>!!SHARED&&SHARED.includes(MPU.N.code)"), "butang Kongsi kod hantar teks berserta kod")
            code = await h.evaluate("()=>MPU.N.code")
            await g.fill("#mpcode", code.lower()); await tap(g, "mpjoin")
            await until(h, "MPU.N.status==='lobby'"); await until(g, "MPU.N&&MPU.N.status==='lobby'"); await h.wait_for_timeout(500)
            await shot(h, "3-bilik-host"); await shot(g, "4-bilik-kawan")
            await g.select_option('#mpx select[data-chg="mpform"]', "4-3-3"); await tap(g, "mpslot", 9)
            out = await g.evaluate("()=>MPU.N.draft.lu.xi[9]")
            await g.evaluate("()=>document.getElementById('mpx').scrollTop=420"); await g.wait_for_timeout(200); await shot(g, "5-pilih-pemain")
            pick = await g.evaluate("()=>MPU.N.draft.lu.bench[1]"); await tap(g, "mppick", pick)
            ok(await g.evaluate("a=>MPU.N.draft.lu.xi[9]===a[0]&&MPU.N.draft.lu.bench.includes(a[1])&&new Set([...MPU.N.draft.lu.xi,...MPU.N.draft.lu.bench]).size===11+MPU.N.draft.lu.bench.length", [pick, out]), "tukar pemain: masuk padang, yang keluar ke simpanan")
            n = await g.evaluate("()=>MPU.N.draft.lu.bench.length"); await tap(g, "mpbench", out)
            ok(await g.evaluate("()=>MPU.N.draft.lu.bench.length") == n - 1, "keluarkan simpanan")
            await tap(g, "mptab", "tac"); await tap(g, "mpment", "G"); await tap(g, "mptac", "press|H")
            await g.evaluate("()=>document.getElementById('mpx').scrollTop=0"); await shot(g, "6-taktik")
            await tap(g, "mptab", "sp"); cap = await g.evaluate("()=>MPU.N.draft.lu.xi[2]")
            await g.select_option('#mpx select[data-arg="cap"]', cap)
            await g.wait_for_timeout(1800)
            ok(await g.evaluate("c=>MPU.N.draft.cap[0]===c&&document.querySelector('#mpx select[data-arg=cap]').value===c", cap), "pilihan kekal selepas tinjauan server")
            await shot(g, "7-set-piece")
            await tap(g, "mpready"); await until(h, "MPU.N.view.ready[1]===1"); await g.wait_for_timeout(1800)
            await shot(g, "8-tunggu"); await shot(h, "9-lawan-sedia")
            await tap(h, "mpready")
            await until(h, "MPU.N.status==='reveal'"); await until(g, "MPU.N.status==='reveal'"); await h.wait_for_timeout(1500)
            await shot(h, "10-sebelum-mula-lawan")
            ok(await g.evaluate("a=>{const s=MPU.N.view.sides[1];return s.form==='4-3-3'&&s.ment==='G'&&s.tac.press==='H'&&s.on.some(e=>e.id==='g:'+a)}", pick), "susunan kawan sampai ke perlawanan")
            await h.wait_for_timeout(8000); await shot(h, "11-sebelum-mula-sendiri")
            await until(h, "MPU.N.status==='play'", 20); await h.wait_for_timeout(5000); await shot(g, "12-perlawanan-sementara")
            await tap(h, "mpquit"); await tap(h, "mpquit")
            ok(await h.locator("#mpx").count() == 0, "keluar (dua ketikan) tutup skrin")
            await until(g, "MPU.N.status==='cancelled'", 20); await g.wait_for_timeout(300); await shot(g, "13-batal")
            ok([await h.evaluate(career), await g.evaluate(career)] == s0, "simpanan kerjaya dua peranti tak berubah")
            wide = await g.evaluate("()=>{const e=document.getElementById('mpx');return e.scrollWidth<=e.clientWidth}")
            ok(wide, "tiada limpahan melintang")
            # teks dan warna jahat daripada peranti lain tak jadi HTML
            await tap(g, "mpclose"); await g.click('[data-act="mpopen"]')
            await g.evaluate("""()=>{const x='<img src=x onerror=window.PWN=1>';MPU.N={side:1,status:'lobby',T:MP_T,closed:true,draft:null,deadline:Date.now()+5000,view:{mode:x,ready:[0,0],sides:[{name:x,mgr:x,kit:[x,x]},{name:x,mgr:x}]}};mpUI();
              MPU.N.status='reveal';MPU.N.view={status:'reveal',venue:x,mode:x,sides:[{name:x,mgr:x,form:x,kit:['"onx=','red'],on:[{pos:x,name:x,x:x,y:x}]},{name:x,mgr:x,on:[]}],cards:[{name:x,kit:[x,x],crest:{txt:x}},null]};mpUI();
              MPU.N.status='play';MPU.N.view={clock:x,sc:[x,x],sides:[{name:x},{name:x}],log:[[x,0,x,x]]};mpUI()}""")
            await g.wait_for_timeout(500)
            ok(await g.evaluate("()=>!window.PWN&&!document.querySelector('#mpx img')"), "data jahat dipaparkan sebagai teks")
            ok(not errs, f"tiada pageerror {errs[:3]}")
            ok(await h.evaluate("()=>ERRLOG.length") == 0 and await g.evaluate("()=>ERRLOG.length") == 0, "ERRLOG kosong")
            await b.close()
    finally:
        srv.kill()
    print("GAGAL", len(fails)) if fails else print("SEMUA LULUS"); sys.exit(1 if fails else 0)
asyncio.run(main())
