"""Pilihan 'Biar dia pergi' (patch_30e). Jalankan: python3 tools/test_30e.py (selepas python3 tools/build.py)."""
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
OFFER = """()=>{const c=S.clubs[S.user];const p=c.players.map(i=>S.players[i]).filter(q=>q&&!q.loan&&!q.res).sort((a,b)=>ability(b)-ability(a))[0];
  p.ctr=S.season;S.pof.push({id:'f'+(S.nextO++),pid:p.id,from:aiClubs()[0],wage:p.wage,yrs:2,exp:S.t+3});window.__pid=p.id;window.__from=S.pof[S.pof.length-1].from;return p.id}"""
TO_WARN = """()=>{let n=0;while(blockers().length===0&&n<10){doAdvance();n++}return blockers().filter(b=>b.t.includes('pra-perjanjian')).length}"""
async def fresh(b):
    pg = await b.new_page(viewport={'width': 1100, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(f"{URL}?seed=5"); await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>{const g=document.getElementById('pkgate');if(g)g.remove()}")
    await pg.evaluate(START); await pg.wait_for_function("()=>S&&S.user", timeout=60000); await pg.wait_for_timeout(3500)
    ok(await pg.evaluate(TO_BOS), "sampai tetingkap Bosman")
    return pg, errs
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg, errs = await fresh(b)
        await pg.evaluate(OFFER); ok(await pg.evaluate(TO_WARN) == 1, "blocker pra-perjanjian keluar")
        # modal blocker ada butang
        await pg.evaluate("()=>{go()}")
        h = await pg.evaluate("()=>document.getElementById('modal').innerHTML")
        ok('Biar dia pergi' in h and 'data-act="pofgo"' in h, "modal 'Ada perkara perlu diselesaikan' ada butang Biar dia pergi")
        ok('data-act="pofgo"' in await pg.evaluate("()=>preLine(S.players[window.__pid])"), "baris profil ada butang")
        # klik sebenar butang dalam modal
        await pg.click('#modal [data-act="pofgo"]')
        h = await pg.evaluate("()=>document.getElementById('modal').innerText")
        ok('tidak boleh diundur' in h, "pengesahan dengan amaran tak boleh diundur")
        ok(await pg.evaluate("()=>S.pof.length===1&&!S.pre[window.__pid]"), "belum ada perubahan sebelum sahkan")
        await pg.click('#modal [data-act="pofgook"]')
        s = await pg.evaluate("()=>({pof:S.pof.length,pre:S.pre[window.__pid]&&S.pre[window.__pid].to===window.__from&&S.pre[window.__pid].from===S.user,bl:blockers().length,club:S.players[window.__pid].club===S.user,inbox:S.inbox[0].t})")
        ok(s['pof'] == 0 and s['pre'] and s['bl'] == 0 and s['club'], f"pra-perjanjian ditandatangani, blocker hilang, dia masih di kelab ({s})")
        await pg.evaluate("()=>{go()}")
        ok('Ada perkara perlu' not in await pg.evaluate("()=>document.getElementById('modal').innerText"), "go() tak lagi tersekat")
        await pg.evaluate("()=>{closeModal();for(let i=0;i<4;i++)try{doAdvance()}catch(e){}}")
        ok(await pg.evaluate("()=>!!S.pre[window.__pid]||S.players[window.__pid].club!==S.user"), "masa maju tanpa ralat")
        ok(not errs, f"tiada ralat JS {errs[:1]}"); await pg.close()
        # kelab tak mampu: tawaran gugur, tiada pra-perjanjian
        pg, errs = await fresh(b)
        await pg.evaluate(OFFER); await pg.evaluate(TO_WARN)
        await pg.evaluate("()=>{S.pof[0].wage=99999999}")
        await pg.evaluate("()=>pofGo(window.__pid)")
        s = await pg.evaluate("()=>({pof:S.pof.length,pre:!!S.pre[window.__pid],bl:blockers().length,t:S.inbox[0].t})")
        ok(s['pof'] == 0 and not s['pre'] and s['bl'] == 0 and 'tidak jadi' in s['t'], f"kelab tak mampu: tawaran gugur ({s})")
        ok(not errs, f"tiada ralat JS {errs[:1]}"); await pg.close()
        await b.close()
    print("\nGAGAL: %d" % len(fails) if fails else "\nSEMUA LULUS")
    raise SystemExit(1 if fails else 0)
asyncio.run(main())
