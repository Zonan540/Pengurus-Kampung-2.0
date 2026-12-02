#!/usr/bin/env python3
"""Simulasi ekonomi enam tahap: pengurus pasif di kelab tier T. Cetak setiap hujung musim: purata/min baki, bilangan baki negatif, bil gaji/pendapatan per tahap.
Guna: sim_eco.py <tier> <musim> <seed...>"""
import asyncio, sys, json
from pathlib import Path
from playwright.async_api import async_playwright
URL="file://"+str(Path(__file__).resolve().parent.parent/"public/index.html")
RUN="""()=>{let n=0;while(!S.over&&!S.ended&&n<900){closeModal();closeSummary();if(S.job){S.job.conf=70;S.job.warn=0;S.job.ctr=S.season+9}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}return ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null}"""
STAT="""()=>{const o={};Object.keys(S.lg).forEach(t=>{const cs=S.lg[t].map(id=>S.clubs[id]);const b=cs.map(c=>c.bal/1e6);const wb=cs.map(c=>wageBill(c.id));
 o[t]={avg:+(b.reduce((a,x)=>a+x,0)/20).toFixed(2),min:+Math.min(...b).toFixed(2),neg:b.filter(x=>x<0).length,wage:+(wb.reduce((a,x)=>a+x,0)/20/1e6).toFixed(2),pl:+(cs.reduce((a,c)=>a+c.players.length,0)/20).toFixed(1)}});return o}"""
async def main():
    tier=int(sys.argv[1]);seasons=int(sys.argv[2]);seeds=[int(a) for a in sys.argv[3:] if a.isdigit()]
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for sd in seeds:
            pg=await b.new_page();errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:150]))
            await pg.goto(URL+f"?seed={sd}"+("&world=3" if "w3" in sys.argv else ""));await pg.wait_for_timeout(900)
            await pg.evaluate("()=>{ACT.newfromtitle();document.getElementById('mgr').value='B'}")
            await pg.evaluate("()=>{window.sackUser=function(){}}")
            await pg.evaluate("()=>{ACT.selclub(S.lg[%d][7]);ACT.startgame()}"%tier)
            print("seed",sd,"mula",await pg.evaluate("()=>S.clubs[S.user].name"),flush=True)
            for s in range(seasons):
                e=await pg.evaluate(RUN)
                if e: print("RALAT",e);break
                st=await pg.evaluate(STAT)
                print("m%02d"%(s+1)," | ".join("T%s avg%+.1f min%+.1f neg%d wb%.2f"%(t,v["avg"],v["min"],v["neg"],v["wage"]) for t,v in st.items()),flush=True)
                if await pg.evaluate("()=>S.ended"):break
                await pg.evaluate("()=>{ACT.newseason2()}");await pg.wait_for_timeout(300)
            await pg.close()
        await b.close()
asyncio.run(main())
