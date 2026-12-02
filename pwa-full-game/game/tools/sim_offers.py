#!/usr/bin/env python3
"""Simulasi tawaran kerja akhir musim: pengurus bot di kelab tier-T dunia 120. Guna: sim_offers.py <tier> <seeds...> [musim=7] [pick=top|mid]"""
import asyncio, sys, json, os
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
BOT = open(Path(__file__).with_name("sim_chal.py")).read().split('BOT = """')[1].split('"""')[0]
RUN = """()=>{let n=0;while(!S.over&&!S.ended&&n<900){closeModal();closeSummary();if(S.job){S.job.conf=70;S.job.warn=0;S.job.ctr=S.season+9}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}return{n,err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null}}"""
async def one(b, tier, seed, seasons, pickm):
    pg = await b.new_page(); errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    await pg.goto(f"{URL}?seed={seed}"); await pg.wait_for_timeout(900)
    await pg.evaluate("()=>{ACT.newfromtitle();document.getElementById('mgr').value='Bot'}")
    sel = "S.lg[%d].slice().sort((a,b)=>clubStrength(b)-clubStrength(a))[%s]" % (tier, "0" if pickm=="top" else "9")
    await pg.evaluate("()=>{S.clubs[S.lg[%d][0]];UI.chal=null;ACT.selclub(%s);ACT.startgame()}" % (tier, sel))
    out={"seed":seed,"start":await pg.evaluate("()=>S.clubs[S.user].name+' T'+S.clubs[S.user].tier"),"s":[]}
    await pg.evaluate("()=>{window.__orig=window.sackUser}")
    for s in range(seasons):
        await pg.evaluate(BOT % 8)
        r = await pg.evaluate(RUN)
        if r["err"]: out["err"]=r["err"]; break
        d = await pg.evaluate("""()=>{const J=S.job;return{rep:J.rep,tier:S.user?S.clubs[S.user].tier:-1,user:!!S.user,offers:J.offers.filter(o=>o.kind!=='renew').map(o=>S.clubs[o.cid].tier+(o.kind[0])),pos:(typeof leagueTable==='function'&&S.user)?leagueTable(S.clubs[S.user].tier).findIndex(r=>r.id===S.user)+1:0}}""")
        out["s"].append(d)
        if S.__dict__ if False else False: pass
        if not d["user"] or await pg.evaluate("()=>S.ended"): break
        await pg.evaluate("()=>{ACT.newseason2()}"); await pg.wait_for_timeout(400)
    out["pe"]=errs[:1]; await pg.close(); return out
async def main():
    tier=int(sys.argv[1]); seeds=[int(x) for x in sys.argv[2:] if x.isdigit() and int(x)>20 or False]
    args=[a for a in sys.argv[2:]]; seeds=[int(a) for a in args if a.isdigit()]
    seasons=next((int(a[6:]) for a in args if a.startswith("musim=")),7); pickm=next((a[5:] for a in args if a.startswith("pick=")),"top")
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for sd in seeds:
            r=await one(b,tier,sd,seasons,pickm); print(json.dumps(r,ensure_ascii=False),flush=True)
asyncio.run(main())
