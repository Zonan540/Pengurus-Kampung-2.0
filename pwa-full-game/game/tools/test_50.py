"""Career 50 musim pada binaan PWA (public/index.html). Ukur saiz save, masa, ralat, dan muat semula."""
import asyncio, time, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':1100,'height':900})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto((__import__('pathlib').Path(__file__).resolve().parent.parent/'public/index.html').as_uri()+'?seed=7'+(__import__("sys").argv[1] if len(__import__("sys").argv)>1 else "")+''); await pg.wait_for_timeout(1500)
        await pg.evaluate("""()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame()}""")
        await pg.evaluate("()=>{window.sackUser=function(){}}")
        t0 = time.time(); rows = []
        for s in range(50):
            r = await pg.evaluate("""()=>{let n=0;while(!S.over&&!S.ended&&n<500){if(S.job){S.job.conf=70;S.job.warn=0}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}
              if(ERRLOG.length)return{fail:JSON.stringify(ERRLOG[0]).slice(0,300),season:S.seasonNo};
              const nan=Object.values(S.players).filter(p=>[p.ovr,p.pot,p.age,p.wage].some(v=>typeof v==='number'&&!isFinite(v))).length;
              const out={season:S.seasonNo,chars:packS().length,jsonKB:Math.round(JSON.stringify(S).length/1024),players:Object.keys(S.players).length,nan:nan,tlog:S.tlog.length};
              saveFlush();saveSlot('auto');out.ended=!!S.ended;if(!S.user&&S.job&&S.job.offers&&S.job.offers.length){out.rehired=S.job.offers[0].cid;takeJob(S.job.offers[0].cid)}
              if(S.user&&!S.ended)newSeason();return out}""")
            rows.append(r)
            if 'fail' in r: print('GAGAL', r); break
            if r.get('ended'): print('TAMAT', r); break
            if s in (0, 4, 9, 19, 29, 39, 49): print(r, f"{time.time()-t0:.0f}s", flush=True)
        # muat semula daripada localStorage selepas 50 musim
        ok = await pg.evaluate("()=>{const raw=localStorage.getItem('pk3-slot-auto');const s=unpack(raw);return {rawKB:Math.round(raw.length/1024),loaded:!!s,season:s&&s.seasonNo}}")
        ls = await pg.evaluate("()=>{let t=0;for(const k of Object.keys(localStorage))t+=(localStorage[k].length+k.length)*2;return Math.round(t/1024)}")
        print('muat semula:', ok, '| localStorage jumlah ~KB (UTF-16):', ls, '| pageerrors', errs[:3])
        await b.close()
asyncio.run(main())
