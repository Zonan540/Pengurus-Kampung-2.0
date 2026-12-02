"""Ukur kesukaran Jalan ke Asia: banyak dunia, pengurus automatik (susunan automatik, tiada pindahan). Had bawah, bukan pemain mahir.
python3 tools/sim_asia.py <seed_mula> <bilangan> <strong|random> <fail_output>"""
import asyncio, sys, json
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
SEASON = """()=>{let n=0;while(!S.over&&!S.ended&&n<500){if(S.job){S.job.conf=70;S.job.warn=0;S.job.offers.filter(o=>o.kind==='renew').forEach(o=>acceptJob(o.id))}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}
  return ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null}"""
async def main():
    s0, n, pol, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for seed in range(s0, s0 + n):
            pg = await b.new_page(); await pg.goto(f"{URL}?seed={seed}"); await pg.wait_for_timeout(900)
            await pg.evaluate("""(pol)=>{ACT.newfromtitle();ACT.chalsel('asia');const l=S.lg[3].slice().sort((a,b)=>clubStrength(b)-clubStrength(a));const id=pol==='strong'?l[0]:l[Math.floor(R()*l.length)];ACT.selclub(id);document.getElementById('mgr').value='Sim';ACT.startgame()}""", pol)
            row = {"seed": seed, "pol": pol, "tiers": [], "pos": []}
            for k in range(7):
                err = await pg.evaluate(SEASON)
                if err: row["err"] = err; break
                row["tiers"].append(await pg.evaluate("()=>S.clubs[S.chal.cid]?S.clubs[S.chal.cid].tier:null"))
                row["pos"].append(await pg.evaluate("()=>S.honours[0].user?S.honours[0].user.pos:null"))
                st = await pg.evaluate("()=>S.chal.st")
                if st != 'on': row["st"] = st; row["no"] = k + 1; break
                await pg.evaluate("()=>{S.over=false;newSeason()}")
            row.setdefault("st", await pg.evaluate("()=>S.chal.st"))
            open(out, "a").write(json.dumps(row) + "\n"); await pg.close()
        await b.close()
asyncio.run(main())
