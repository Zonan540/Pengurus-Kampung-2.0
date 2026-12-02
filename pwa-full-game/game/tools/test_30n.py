#!/usr/bin/env python3
"""Ujian tawaran kontrak Super (dunia 120) + dunia lama tak berubah."""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
URL="file://"+str(Path(__file__).resolve().parent.parent/"public/index.html")
fails=0
def chk(n,ok,x=""):
    global fails
    print(("LULUS " if ok else "GAGAL ")+n,x)
    if not ok: fails+=1
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in ("6","3"):
            pg=await b.new_page();errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:150]))
            await pg.goto(URL+"?seed=7"+("&world=3" if w=="3" else ""));await pg.wait_for_timeout(900)
            await pg.evaluate("()=>{ACT.newfromtitle();document.getElementById('mgr').value='T'}")
            lg=2 if w=="6" else 1
            await pg.evaluate("()=>{ACT.selclub(S.lg[%d][5]);ACT.startgame()}"%lg)
            sup=1 if w=="6" else None
            r=await pg.evaluate("()=>({req:Math.min(...S.lg[%d].map(id=>repReq(S.clubs[id]))),reqUp:Math.max(...S.lg[%d].map(id=>repReq(S.clubs[id])))})"%((1 if w=="6" else 1),(1 if w=="6" else 1)))
            if w=="6":
                chk("W6 syarat Super 28",r["req"]==28 and r["reqUp"]==28,r)
                old=await pg.evaluate("()=>S.user")
                await pg.evaluate("()=>{S.job.rep=35;S.job.offers=[];const c=S.lg[1][0];addJobOffer(c,'end',null);window.__c=c}")
                el=await pg.evaluate("()=>S.lg[1].filter(id=>jobEligible(S.clubs[id])).length")
                chk("W6 rep35 layak ke kelab Super",el>0,el)
                await pg.evaluate("()=>{S.job.rep=20}")
                el2=await pg.evaluate("()=>S.lg[1].filter(id=>jobEligible(S.clubs[id])).length")
                chk("W6 rep20 tak layak",el2==0,el2)
                msg=await pg.evaluate("()=>{S.job.rep=35;return acceptJob(S.job.offers[0].id)}")
                st=await pg.evaluate("()=>({tier:S.clubs[S.user].tier,is:S.user===window.__c,hist:S.job.hist.length,left:S.job.hist[S.job.hist.length-2].end})")
                chk("terima = pindah ke Super, tinggalkan kelab lama",msg is None and st["tier"]==1 and st["is"] and st["left"]=="berpindah",st)
                still=await pg.evaluate("()=>S.clubs[%s].mgr!==S.manager"%repr(old))
                chk("kelab lama dapat pengurus lain",still)
            else:
                chk("W3 syarat tak berubah (clubP-20)",await pg.evaluate("()=>S.lg[1].every(id=>repReq(S.clubs[id])===clubP(S.clubs[id])-20)"))
            chk("tiada pageerror",not errs,errs)
            await pg.close()
        await b.close()
    print("JUMLAH GAGAL:",fails)
asyncio.run(m())
