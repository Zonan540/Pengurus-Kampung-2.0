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
  const r=await (await fetch('/api/activate',{method:'POST',body:JSON.stringify({key:a.key,deviceId:a.dev})})).json();MPU.test={lic:{key:a.key,deviceId:a.dev,token:r.token},timing:{stepMs:900,pollMs:400,readyMs:25000}};return r.ok}"""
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
            for x in (h, g): await x.evaluate("()=>{window.SFX={};for(const n of ['sndWhistle','sndRoar','sndChant','sndGroan']){const f=window[n];window[n]=(...a)=>{SFX[n]=(SFX[n]||0)+1;return f(...a)}}}")
            await until(h, "MPU.N.status==='play'", 20); await until(g, "MPU.N.status==='play'&&MPU.N.view.min>=8", 30); await g.wait_for_timeout(600)
            await shot(g, "12-perlawanan"); 
            ok(await g.evaluate("()=>{const c=document.getElementById('mpm-cv');return c.width>0&&c.getContext('2d').getImageData(c.width/4,c.height/3,1,1).data[1]>80}"), "padang 2D dilukis di pihak kawan")
            await tap(g, "mpmtab", "taktik"); await tap(g, "mplment", "B"); await tap(g, "mpltac", "press|L")
            await g.select_option('#mpx select[data-chg="mplform"]', "4-4-2")
            await until(h, "MPU.N.view.sides[1].ment==='B'&&MPU.N.view.sides[1].tac.press==='L'&&MPU.N.view.sides[1].form==='4-4-2'")
            ok(True, "taktik, mentaliti dan formasi kawan berkuat kuasa semasa main")
            await g.wait_for_timeout(1500); await g.evaluate("()=>document.getElementById('mpx').scrollTop=250"); await shot(g, "13-taktik")
            await tap(g, "mpmtab", "tukar"); await g.wait_for_timeout(300)
            outs = g.locator('#mpx [data-act="mpout"]'); await outs.nth(8).click(); await g.wait_for_timeout(900)
            await g.locator('#mpx [data-act="mpin"]').nth(1).click(); await g.wait_for_timeout(900)
            await g.locator('#mpx [data-act="mpsubok"]').scroll_into_view_if_needed(); await g.evaluate("()=>document.getElementById('mpx').scrollTop=250"); await shot(g, "14-tukar")
            await tap(g, "mpsubok"); await until(g, "MPU.N.view.sides[1].subs===4"); await until(h, "MPU.notice&&MPU.notice.s===1")
            await h.wait_for_timeout(400); await shot(h, "15-notis-lawan")
            ok("Lawan" in await h.inner_text("#mpm-ban"), "host dimaklumkan pertukaran kawan di skrin")
            await tap(h, "mpmtab", "tukar"); await h.locator('#mpx [data-act="mpout"]').nth(9).click(); await h.wait_for_timeout(900); await h.locator('#mpx [data-act="mpin"]').nth(0).click(); await h.wait_for_timeout(900); await tap(h, "mpsubok")
            await until(g, "MPU.notice&&MPU.notice.s===0"); ok(True, "kawan dimaklumkan pertukaran host")
            ok(await g.evaluate("()=>!!SND.amb&&SND.ctx.state==='running'&&SFX.sndWhistle>=1") and await h.evaluate("()=>!!SND.amb&&SFX.sndWhistle>=1"), "bunyi penonton dan wisel hidup di dua peranti")
            await g.click('#mpm-foot [data-act="snd"]'); ok(await g.evaluate("()=>!SND.amb&&!sndOn()"), "butang senyap")
            await g.wait_for_timeout(900); await g.click('#mpm-foot [data-act="snd"]'); await g.wait_for_timeout(900); ok(await g.evaluate("()=>!!SND.amb&&sndOn()"), "bunyi dihidupkan semula")
            ok(await g.locator('#mpm-tabs [data-arg="rating"]').count() == 0, "tab Rating dibuang semasa main")
            await tap(g, "mpmtab", "tukar"); await g.wait_for_timeout(900)
            ok(await g.evaluate("()=>{const r=[...document.querySelectorAll('#mpm-body .mpm-pl.rt b')].map(e=>+e.textContent);return r.length>=10&&r.every(x=>x>=3.5&&x<=10)&&!document.querySelector('.mpr-box')}"), "rating sendiri dalam tab Pertukaran, lawan tertutup")
            await tap(g, "mpopp"); await g.wait_for_timeout(300)
            ok(await g.evaluate("()=>document.querySelectorAll('.mpr-box .mpr b').length>=11"), "rating lawan boleh dibuka")
            await g.evaluate("()=>document.getElementById('mpx').scrollTop=300"); await shot(g, "15b-tukar-rating")
            await g.locator(".mpr-box").scroll_into_view_if_needed(); await shot(g, "15c-rating-lawan")
            # bola bergerak sepanjang minit
            xs = await g.evaluate("async()=>{await new Promise(r=>{const f=()=>MPU.plan?r():setTimeout(f,50);f()});const a=[];for(let i=0;i<14;i++){await new Promise(r=>setTimeout(r,60));a.push(VZ.ball.x+','+VZ.ball.y)}return a}")
            ok(len(set(xs)) >= 9, "bola sentiasa bergerak antara minit (%d kedudukan)" % len(set(xs)))
            await tap(g, "mpmtab", "stat"); await g.wait_for_timeout(1200); await g.evaluate("()=>document.getElementById('mpx').scrollTop=300"); await shot(g, "16-statistik")
            await until(h, "MPU.N.status==='ht'", 90); await until(g, "MPU.N.status==='ht'", 30); await g.wait_for_timeout(600)
            await g.evaluate("()=>document.getElementById('mpx').scrollTop=0"); await shot(g, "17-separuh-masa")
            await tap(g, "mpready"); await g.wait_for_timeout(500)
            ok("Menunggu lawan" in await g.inner_text("#mpm-ban"), "separuh masa: lepas Sedia, menunggu lawan")
            await tap(h, "mpready"); await until(h, "MPU.N.status==='play'", 8); ok(True, "dua-dua Sedia: babak kedua mula")
            await until(h, "MPU.N.view.done", 90); await until(g, "MPU.N.view.done", 40); await g.wait_for_timeout(800)
            await tap(g, "mpmtab", "ulasan"); await g.evaluate("()=>document.getElementById('mpx').scrollTop=0"); await g.wait_for_timeout(900); await shot(g, "18-tamat")
            r = [await x.evaluate("()=>[MPU.N.view.sc,document.querySelector('.mpm-score').textContent,document.querySelector('#mpm-ban').textContent]") for x in (h, g)]
            ok(r[0][:2] == r[1][:2], f"keputusan sama di dua peranti {r[0][1]} | {r[0][2]} / {r[1][2]}")
            await tap(g, "mpmtab", "tukar"); await g.wait_for_timeout(900)
            ok("Pemain terbaik:" in await g.inner_text(".mpr-best") and await g.locator(".mpr-box").count() == 2 and await g.locator('[data-act="mpout"]').count() == 0, "selepas tamat: rating dua pasukan dan pemain terbaik")
            await g.evaluate("()=>document.getElementById('mpx').scrollTop=300"); await shot(g, "18c-pemain-tamat")
            ok(await g.evaluate("()=>JSON.stringify(MPU.N.view).length<60000"), "saiz keadaan jauh bawah had server 96KB: %d" % await g.evaluate("()=>JSON.stringify(MPU.N.view).length"))
            # kad keputusan
            for x in (h, g): await tap(x, "mpmtab", "kad"); await until(x, "!!(MPU.kad&&MPU.kad.url&&document.querySelector('.mpm-kad'))", 15)
            ok(await g.evaluate("async()=>{const i=new Image();i.src=MPU.kad.url;await i.decode();return i.width===1080&&i.height===1350&&MPU.kad.file.type==='image/png'&&MP_TB.startsWith('data:image')}"), "kad PNG 1080x1350 dengan logo TBPM")
            import base64
            async def png(pg, n): (OUT / f"{n}.png").write_bytes(base64.b64decode((await pg.evaluate("()=>MPU.kad.url")).split(",")[1]))
            await png(g, "kad-sebenar")
            await g.locator(".mpm-kad").scroll_into_view_if_needed(); await shot(g, "18b-tab-kad")
            async with g.expect_download() as dl: await tap(g, "mpkaddl")
            ok((await dl.value).suggested_filename.startswith("kad-persahabatan-"), "muat turun kad")
            await g.evaluate("()=>{window.SF=null;navigator.share=async d=>{window.SF=d.files[0].name};navigator.canShare=()=>true;MPU.html='';document.getElementById('mpm-body').mpHTML=null;mpUI()}"); await tap(g, "mpkadshare")
            ok(await g.evaluate("()=>!!SF&&SF.endsWith('.png')"), "kongsi kad hantar fail PNG")
            await tap(h, "mpclose"); await tap(g, "mpclose")
            # keluar di tengah perlawanan
            await h.click('[data-act="mpopen"]'); await g.click('[data-act="mpopen"]'); await tap(h, "mpcreate"); await until(h, "MPU.N&&MPU.N.code")
            await g.fill("#mpcode", await h.evaluate("()=>MPU.N.code")); await tap(g, "mpjoin"); await until(h, "MPU.N.status==='lobby'"); await until(g, "MPU.N&&MPU.N.status==='lobby'")
            await tap(h, "mpready"); await tap(g, "mpready"); await until(g, "MPU.N.status==='play'", 30)
            await tap(h, "mpquit"); await h.wait_for_timeout(5000)
            ok(await h.locator("#mpask").count() == 1, "kotak tanya Keluar kekal sampai dijawab"); await shot(h, "19a-tanya-keluar")
            await h.click('[data-act="mpstay"]'); ok(await h.locator("#mpask").count() == 0 and await h.evaluate("()=>MPU.N.status==='play'"), "Kekal: sambung main")
            await tap(h, "mpquit"); await h.click('[data-act="mpleave"]')
            ok(await h.locator("#mpx").count() == 0 and await h.locator("#mpask").count() == 0, "Keluar dalam kotak tanya tutup skrin")
            ok(await h.evaluate("()=>!SND.amb"), "bunyi berhenti bila keluar")
            await until(g, "MPU.N.status==='cancelled'", 20); await g.wait_for_timeout(300); ok(await g.evaluate("()=>!SND.amb"), "bunyi berhenti bila perlawanan batal"); await shot(g, "19-batal")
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
            # penjaring bawah skor dan bola gol pada momentum
            await g.evaluate("""()=>{mpMatchReset();const sd={name:'A',mgr:'x',on:[],bench:[]};MPU.N={side:1,status:'play',T:MP_T,closed:true,deadline:0,ready(){},view:{status:'play',phase:'2H',clock:"60'",half:2,sc:[1,1],sides:[sd,sd],log:[],notes:[],mom:Array(60).fill(.5),ev:[["12'",0,'goal','Ali Bakar',0,12],["55'",1,'goal','Chong Wei',1,55]]}};MPU.html='';MPU.mtab='stat';mpUI()}""")
            await g.wait_for_timeout(400)
            ok(await g.evaluate("()=>{const x=document.querySelector('.mpm-gol').textContent;return x.includes(\"Ali Bakar 12'\")&&x.includes(\"Chong Wei 55' (pen)\")&&document.querySelectorAll('#mpm-body .smom circle').length===2}"), "penjaring di bawah skor dan pada momentum")
            await shot(g, "20-gol")
            # kad paling penuh: nama panjang, ramai penjaring
            await g.evaluate("""()=>{const on=[],mk=(n,kit,tier)=>({name:n,mgr:'Muhammad Faizal bin Abdullah',kit,tier,on,bench:[]});const ev=[];['Ahmad Syafiq Rahman','Ravi Kumar','Chong Wei Hong','Nik Hakimi','Daniel Lim','Faris Azman','Syazwan Idris','Amirul'].forEach((n,i)=>ev.push([(5+i*9)+"'",0,'goal',n,i==2?1:0,5+i*9]));ev.push(["45+2'",0,'goal','Ravi Kumar',0,47],["88'",1,'goal','Hafiz',1,88]);
              mpMatchReset();MPU.mtab='kad';MPU.N={side:0,status:'done',T:MP_T,closed:true,deadline:0,view:{status:'done',done:true,phase:'FT',clock:"90'",mode:'seimbang',venue:'Stadium Nasional Bukit Jalil',sc:[9,1],sides:[mk('Persatuan Bola Sepak Kampung Sungai Buloh',['#c8102e','#ffffff'],1),mk('Seri Menanti United',['#c8102e','#101010'],4)],log:[],notes:[],mom:[],ev,st:{po:[61,39],sh:[24,5],ot:[15,2],xg:[5.43,.61]}}};MPU.html='';mpUI()}""")
            await until(g, "!!(MPU.kad&&MPU.kad.url)", 15); await png(g, "kad-penuh")
            await h.evaluate("()=>{document.getElementById('modal').innerHTML='';const f=Object.values(S.fixtures).find(f=>(f.h===S.user||f.a===S.user)&&!f.played);startLive(f.id);LIVE.talk=null;LIVE.paused=false;LIVE.speed=80;tick()}")
            await h.wait_for_timeout(2500)
            ok(await h.evaluate("()=>LIVE.m.min>5&&Object.keys(VZ.pos).length===22&&document.getElementById('pitch2d').width>0"), "perlawanan kerjaya: padang 2D masih berfungsi")
            ok(not errs, f"tiada pageerror {errs[:3]}")
            ok(await h.evaluate("()=>ERRLOG.length") == 0 and await g.evaluate("()=>ERRLOG.length") == 0, "ERRLOG kosong")
            await b.close()
    finally:
        srv.kill()
    print("GAGAL", len(fails)) if fails else print("SEMUA LULUS"); sys.exit(1 if fails else 0)
asyncio.run(main())
