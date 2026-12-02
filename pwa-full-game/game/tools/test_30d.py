"""Pembaikan pra-perjanjian tersangkut (patch_30d). Jalankan: python3 tools/test_30d.py (selepas python3 tools/build.py)."""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)

START = """()=>{ACT.newfromtitle();document.getElementById('mgr').value='Zonan';UI.selClub=S.lg[S.w6?5:3][0];ACT.startgame()}"""
TO_BOS = """()=>{let n=0;while(!bosWin()&&n<400){if(S.job){S.job.conf=90;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++}
  if(S.job&&S.job.pk&&S.job.pk.st==='pend')S.job.pk.st='done';return bosWin()}"""
# tawaran kelab AI kepada pemain terbaik kau, bentuk sama seperti aiPre()
OFFER = """()=>{const c=S.clubs[S.user];const p=c.players.map(i=>S.players[i]).filter(q=>q&&!q.loan&&!q.res).sort((a,b)=>ability(b)-ability(a))[0];
  p.ctr=S.season;S.pof.push({id:'f'+(S.nextO++),pid:p.id,from:aiClubs()[0],wage:p.wage,yrs:2,exp:S.t+3});window.__pid=p.id;return p.id}"""
TO_WARN = """()=>{let n=0;while(blockers().length===0&&n<10){doAdvance();n++}return blockers().filter(b=>b.t.includes('pra-perjanjian')).length}"""
RENEW = """()=>{const p=S.players[window.__pid];const y=3;return renewTalk(p.id,r100(renewDemand(p,y)*1.1),y).ok}"""
STATE = """()=>({pof:S.pof.length,bl:blockers().map(b=>b.t),line:preLine(S.players[window.__pid]),n:praN(),ctr:S.players[window.__pid].ctr,season:S.season,
  berundur:S.inbox.filter(m=>m.t&&m.t.includes('berundur dari')).length})"""

async def fresh(b, seed=5):
    pg = await b.new_page(viewport={'width': 1100, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(f"{URL}?seed={seed}"); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>{const g=document.getElementById('pkgate');if(g)g.remove()}")
    await pg.evaluate(START); await pg.wait_for_function("()=>S&&S.user", timeout=60000); await pg.wait_for_timeout(3500)
    ok(await pg.evaluate(TO_BOS), "sampai tetingkap Bosman")
    return pg, errs

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # 1. sambung pada langkah amaran: blocker hilang, masa boleh jalan
        pg, errs = await fresh(b)
        await pg.evaluate(OFFER)
        ok(await pg.evaluate(TO_WARN) == 1, "amaran 'hampir teken' keluar")
        ok(await pg.evaluate(RENEW), "sambung kontrak berjaya")
        s = await pg.evaluate(STATE)
        ok(s['pof'] == 0 and not s['bl'], f"tawaran dibuang dan tiada blocker ({s})")
        ok(s['line'] == '' and s['n'] == 0, "profil tak lagi tulis 'mahu menandatangani'; kiraan tab Pra-perjanjian 0")
        ok(s['berundur'] == 1, "satu mesej 'berundur' dalam inbox")
        ok(s['ctr'] > s['season'], "kontrak benar-benar dipanjangkan")
        t0 = await pg.evaluate("()=>S.t")
        await pg.evaluate("()=>{go();if(document.getElementById('modal').innerText.includes('Ada perkara perlu diselesaikan'))throw new Error('masih tersekat')}")
        ok(True, "go() tak papar 'Ada perkara perlu diselesaikan'")
        await pg.evaluate("()=>{try{doAdvance()}catch(e){}}")
        ok(await pg.evaluate("(t)=>S.t>t", t0), "masa maju selepas sambung")
        ok(not errs, f"tiada ralat JS {errs[:1]}")
        await pg.close()
        # 2. simpanan lama yang sudah tersangkut (entri basi, kontrak sudah panjang) pulih sendiri
        pg, errs = await fresh(b)
        await pg.evaluate(OFFER); await pg.evaluate(TO_WARN)
        await pg.evaluate("()=>{const p=S.players[window.__pid];p.ctr=S.season+3}")  # keadaan lama: kontrak dipanjangkan tanpa buang S.pof
        s = await pg.evaluate("()=>{const bl=blockers().length;return{pof:S.pof.length,bl}}")
        ok(s['pof'] == 0 and s['bl'] == 0, f"simpanan tersangkut pulih sendiri ({s})")
        await pg.close()
        # 3. tawaran sah yang tak disambung: kekal menyekat, kemudian pemain teken
        pg, errs = await fresh(b)
        await pg.evaluate(OFFER)
        ok(await pg.evaluate(TO_WARN) == 1, "tawaran sah menyekat pada langkah amaran")
        ok(await pg.evaluate("()=>S.pof.length===1&&praN()===1&&preLine(S.players[window.__pid])!==''"), "tawaran sah masih dipapar")
        await pg.evaluate("()=>{let n=0;while(!(S.pre&&S.pre[window.__pid])&&n<6){doAdvance();n++}}")
        s = await pg.evaluate("()=>({pre:!!(S.pre&&S.pre[window.__pid]),pof:S.pof.length})")
        ok(s['pre'] and s['pof'] == 0, f"tak disambung: pemain teken pra-perjanjian ({s})")
        ok(not errs, f"tiada ralat JS {errs[:1]}")
        await pg.close()
        # 4. sambung awal (sebelum langkah amaran): tiada blocker, satu mesej berundur
        pg, errs = await fresh(b)
        await pg.evaluate(OFFER)
        ok(await pg.evaluate(RENEW), "sambung awal berjaya")
        s = await pg.evaluate(STATE)
        ok(s['pof'] == 0 and s['berundur'] == 1 and not s['bl'], f"sambung awal bersih ({s})")
        await pg.evaluate("()=>{for(let i=0;i<6;i++)doAdvance()}")
        s = await pg.evaluate(STATE)
        ok(s['berundur'] == 1, "pofTick tak hantar mesej berundur kali kedua")
        ok(not errs, f"tiada ralat JS {errs[:1]}")
        await pg.close()
        await b.close()
    print("\nGAGAL: %d" % len(fails) if fails else "\nSEMUA LULUS")
    raise SystemExit(1 if fails else 0)
asyncio.run(main())
