"""3.0 bahagian 2: Great Escape + tetingkap pilihan. Jalankan: python3 tools/test_30b.py (selepas PK_DEV=1 python3 tools/build.py)."""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)

ESC_START = """()=>{ACT.newfromtitle();ACT.chalsel('escape');document.getElementById('mgr').value='Zonan';ACT.startgame()}"""
SEASON = """()=>{let n=0;while(!S.over&&!S.ended&&n<500){if(S.job){S.job.warn=0;S.job.offers.filter(o=>o.kind==='renew').forEach(o=>acceptJob(o.id))}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}
  return{err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,300):null,over:S.over,user:S.user,no:S.seasonNo}}"""

async def esc_start(b, seed):
    pg = await b.new_page(viewport={'width': 1100, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(f"{URL}?seed={seed}"); await pg.wait_for_timeout(1200)
    await pg.evaluate(ESC_START)
    await pg.wait_for_function("()=>S&&S.user&&S.chal", timeout=120000)
    return pg, errs

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # 1. skrin mula: Great Escape tiada pilihan kelab
        pg = await b.new_page(viewport={'width': 1100, 'height': 900}); await pg.goto(f"{URL}?seed=5"); await pg.wait_for_timeout(1200)
        await pg.evaluate("()=>{ACT.newfromtitle();ACT.chalsel('escape')}")
        h = await pg.evaluate("()=>document.getElementById('app').innerHTML")
        ok('Mula Great Escape' in h and 'class="ccard' not in h and 'Kelab Liga Kampung' not in h, "skrin mula: butang Mula Great Escape, tiada senarai kelab")
        ok(await pg.evaluate("()=>!document.querySelector('[data-act=startgame]').disabled"), "skrin mula: butang aktif tanpa pilih kelab")
        await pg.close()
        # 2. mula Great Escape
        pg, errs = await esc_start(b, 5)
        r = await pg.evaluate("""()=>{const c=S.clubs[S.user],tb=leagueTable(1),k=tb.findIndex(x=>x.id===S.user),C=S.chal;
          return{k:C.k,st:C.st,tier:c.tier,pos:k+1,p:tb[k].p,pts:tb[k].pts,pts17:tb[16].pts,gap:tb[16].pts-tb[k].pts,rd:chalRound(),tries:C.tries,tb:c.tb,bud:C.bud,
          inb:S.inbox.length,hasMsg:S.inbox.some(m=>JSON.stringify(m).includes('Great Escape')),since:S.job.since,conf:S.job.conf,err:ERRLOG.length,ach:!!(S.ach&&S.ach.chalescape)}}""")
        print('   mula:', r)
        ok(r['k'] == 'escape' and r['st'] == 'on' and r['tier'] == 1, "S.chal escape aktif, kelab Liga Kebangsaan")
        ok(r['pos'] == 20 and r['p'] == 20 and r['rd'] == 20, "kelab tercorot selepas 20 pusingan")
        ok(8 <= r['gap'] <= 12, f"jurang ke kedudukan 17 dalam 8-12 mata ({r['gap']}, cubaan {r['tries']})")
        ok(r['tb'] >= r['bud'] and r['bud'] > 0, "bajet kecemasan ditambah")
        ok(r['hasMsg'] and r['inb'] <= 8, f"inbox bersih, mesej cabaran ada ({r['inb']} mesej)")
        ok(r['conf'] == 60 and r['err'] == 0, "keyakinan lembaga 60, tiada ralat")
        ok(await pg.evaluate("()=>vHome().indexOf('Great Escape')>=0&&vHome().indexOf('20 / 38')>=0"), "panel Utama: pusingan 20 / 38")
        # 3. lindungan pemecatan sehingga pusingan 30
        await pg.evaluate("()=>{S.job.conf=5;S.job.warn=1}")
        for _ in range(3):
            await pg.evaluate("()=>{if(LIVE){try{endLive()}catch(e){}}doAdvance()}")
        ok(await pg.evaluate("()=>!!S.user&&!S.job.ult&&S.chal.st==='on'&&!chalProtOff()"), "keyakinan 5 sebelum pusingan 30: tiada kata dua, tiada pemecatan")
        # 4. simpan dan muat semula
        ok(await pg.evaluate("()=>{saveFlush();saveSlot('auto');const s=unpack(localStorage.getItem('pk3-slot-auto'));return !!s&&s.chal&&s.chal.k==='escape'&&s.sv===SCHEMA}"), "simpan/muat: S.chal escape kekal")
        # 5. main hingga akhir musim; hasil menang atau kalah, tetingkap pilihan keluar sekali
        await pg.evaluate("()=>{S.job.conf=60;S.job.warn=0}")
        s1 = await pg.evaluate(SEASON)
        ok(s1['err'] is None and s1['over'], f"musim tamat tanpa ralat {s1}")
        st = await pg.evaluate("()=>({st:S.chal.st,ask:S.chal.ask,end:S.chal.end,user:!!S.user})")
        print('   akhir musim:', st)
        ok(st['st'] in ('won', 'lost') and st['end'] is not None, "cabaran selesai: menang atau kalah direkod")
        ok(st['user'] is False or st['ask'] == 1 or st['st'] == 'lost', "tetingkap pilihan dipasang apabila kelab masih diurus")
        # keadaan hujung musim sebenar: tetingkap muncul melalui sambutan, kemudian Game over / Bersara berfungsi dan ringkasan kerjaya dipaparkan
        await pg.evaluate("()=>celSoon()"); await pg.wait_for_timeout(700)
        for _ in range(6):
            if await pg.evaluate("()=>document.getElementById('modal').innerHTML.includes('Teruskan bersama')"): break
            if await pg.evaluate("()=>!!document.getElementById('modal').innerHTML"):
                await pg.evaluate("()=>{if(document.querySelector('#modal .cel'))ACT.celnext();else ACT.seqgo('x')}")
            await pg.evaluate("()=>celSoon()"); await pg.wait_for_timeout(700)
        ok(await pg.evaluate("()=>document.getElementById('modal').innerHTML.includes('Teruskan bersama')"), "hujung musim sebenar: tetingkap pilihan keluar selepas sambutan")
        await pg.evaluate("()=>ACT.chalend()")
        ok(await pg.evaluate("()=>S.ended&&S.job.dead&&document.getElementById('app').innerHTML.includes('Kerjaya')"), "hujung musim sebenar: Game over tamatkan kerjaya, ringkasan dipaparkan")
        ok(len(errs) == 0, f"tiada pageerror ({errs[:2]})")
        await pg.close()

        # 6. menang paksa: pilihan Teruskan, Letak jawatan, Bersara
        async def forced(kind, rec_pos, action):
            pg, errs = await esc_start(b, 7)
            await pg.evaluate("()=>{S.celQ=[];closeModal&&closeModal()}")
            await pg.evaluate("(a)=>{S.chal.st='on';escSeasonEnd({user:{l:1,pos:a,cid:S.user}});S.celQ=[]}", rec_pos)
            await pg.evaluate("()=>{render()}")
            await pg.wait_for_function("()=>document.getElementById('modal').innerHTML.includes('Teruskan bersama')", timeout=5000)
            m = await pg.evaluate("()=>document.getElementById('modal').innerHTML")
            res = {'bersara': 'Bersara' in m, 'gameover': 'Game over' in m, 'berjaya': 'berjaya' in m.split('<p>')[0], 'gagal': 'gagal' in m.split('<p>')[0]}
            ask0 = await pg.evaluate("()=>S.chal.ask")
            await pg.evaluate(f"()=>{{try{{ACT.{action}()}}catch(e){{if(!/user|up/.test(String(e)))throw e}}}}")
            return pg, res, ask0
        pg, res, ask0 = await forced('won', 14, 'chalcont')
        ok(res['bersara'] and res['berjaya'] and not res['gameover'], "menang: tetingkap berjudul berjaya, butang Bersara")
        ok(ask0 == 0, "tetingkap dipaparkan sekali (ask ditetapkan 0)")
        s = await pg.evaluate("()=>({st:S.chal.st,ch:S.chal.choice,user:!!S.user,ended:!!S.ended,pos:S.chal.end.pos,ach:!!S.ach.chalescape,tro:S.trophies.some(t=>/Great Escape/.test(t.t))})")
        ok(s['st'] == 'won' and s['ch'] == 'terus' and s['user'] and not s['ended'] and s['pos'] == 14, "Teruskan: kerjaya sambung, cabaran won")
        ok(s['ach'] and s['tro'], "lencana dan trofi Great Escape")
        card = await pg.evaluate("""async()=>{const cv=document.createElement('canvas');await drawChalCard(cv);return{w:cv.width,h:cv.height,png:cv.toDataURL('image/png').length>20000}}""")
        ok(card['w'] == 1080 and card['h'] == 1350 and card['png'], "kad Great Escape 1080x1350 PNG")
        await pg.evaluate("()=>mChalCard()"); await pg.wait_for_timeout(600)
        ok(await pg.evaluate("()=>UI.cardName.startsWith('kad-cabaran-escape-')"), "nama fail kad kad-cabaran-escape-...")
        await pg.close()
        pg, res, _ = await forced('won', 14, 'chalresign')
        s = await pg.evaluate("()=>({u:S.user,ch:S.chal.choice,st:S.chal.st,j:!!(S.job&&S.job.jobless)})")
        ok(s['u'] is None and s['ch'] == 'letak' and s['st'] == 'won' and s['j'], "Letak jawatan: tanpa kelab, cabaran kekal won")
        await pg.close()
        pg, res, _ = await forced('won', 14, 'chalend')
        s = await pg.evaluate("()=>({e:S.ended,ch:S.chal.choice,d:S.job.dead})")
        ok(s['e'] and s['d'] and s['ch'] == 'bersara', "Bersara: kerjaya tamat")
        await pg.close()
        pg, res, _ = await forced('lost', 19, 'chalend')
        ok(res['gameover'] and res['gagal'] and not res['bersara'], "kalah: tetingkap berjudul gagal, butang Game over")
        s = await pg.evaluate("()=>({e:S.ended,ch:S.chal.choice,st:S.chal.st,ach:!!(S.ach&&S.ach.chalescape)})")
        ok(s['e'] and s['ch'] == 'gameover' and s['st'] == 'lost' and not s['ach'], "kalah + Game over: kerjaya tamat, tiada lencana")
        await pg.close()
        # 7. tutup tetingkap tanpa pilih = Teruskan; tak muncul lagi
        pg, errs = await esc_start(b, 9)
        await pg.evaluate("()=>{S.celQ=[];escSeasonEnd({user:{l:1,pos:20,cid:S.user}});celSoon()}")
        await pg.wait_for_function("()=>document.getElementById('modal').innerHTML.includes('Great Escape gagal')&&document.getElementById('modal').innerHTML.includes('cel')", timeout=5000)
        ok(True, "kalah: sambutan keluar dahulu sebelum tetingkap pilihan")
        await pg.evaluate("()=>ACT.celnext()")
        await pg.wait_for_function("()=>document.getElementById('modal').innerHTML.includes('Teruskan bersama')", timeout=5000)
        await pg.evaluate("()=>ACT.close()"); await pg.evaluate("()=>render()"); await pg.wait_for_timeout(900)
        ok(await pg.evaluate("()=>!document.getElementById('modal').innerHTML.includes('Teruskan bersama')&&!!S.user&&S.chal.st==='lost'"), "tutup tetingkap: kerjaya sambung, tak muncul semula")
        await pg.close()
        # 8. tinggalkan kelab dalam Great Escape = gagal
        pg, errs = await esc_start(b, 11)
        await pg.evaluate("()=>resignUser()")
        s = await pg.evaluate("()=>({st:S.chal.st,why:S.chal.end.why,pos:S.chal.end.pos,ask:S.chal.ask||0})")
        ok(s['st'] == 'lost' and 'meninggalkan' in s['why'].lower() and s['ask'] == 0, f"letak jawatan: cabaran gagal tanpa tetingkap ({s['why'][:50]})")
        await pg.close()
        # 9. Jalan ke Asia juga dapat tetingkap pilihan
        pg = await b.new_page(viewport={'width': 1100, 'height': 900}); await pg.goto(f"{URL}?seed=13"); await pg.wait_for_timeout(1200)
        await pg.evaluate("""()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.chalsel('asia');ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame()}""")
        await pg.evaluate("()=>{S.celQ=[];chalSeasonEnd({asia:{acl:[S.user],al:[]},user:{l:3,pos:1,cid:S.user}});S.celQ=[];render()}")
        await pg.wait_for_function("()=>document.getElementById('modal').innerHTML.includes('Teruskan bersama')", timeout=5000)
        ok(await pg.evaluate("()=>document.getElementById('modal').innerHTML.includes('Jalan ke Asia berjaya')&&S.chal.st==='won'"), "Jalan ke Asia: tetingkap pilihan selepas menang")
        await pg.close()
        # 10. kerjaya biasa tidak terjejas
        pg = await b.new_page(viewport={'width': 1100, 'height': 900}); await pg.goto(f"{URL}?seed=11"); await pg.wait_for_timeout(1200)
        await pg.evaluate("""()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame()}""")
        ok(await pg.evaluate("()=>S.chal===null&&!!S.user&&!chalProtOff()"), "kerjaya biasa: tiada cabaran, tiada lindungan")
        await pg.close()
        await b.close()
    print("\nKESIMPULAN:", "SEMUA LULUS" if not fails else f"{len(fails)} GAGAL: {fails}")
    sys.exit(1 if fails else 0)
asyncio.run(main())
