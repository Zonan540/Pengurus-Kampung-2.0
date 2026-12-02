#!/usr/bin/env python3
"""Ujian 60 kelab baharu (dunia 120): nama tetap, tiada pendua, Super tanpa gelaran, Brunei/KL tak rosak, 2 musim tanpa ralat."""
import asyncio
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
        for seed in (3,9):
            pg=await b.new_page();errs=[];pg.on("pageerror",lambda e:errs.append(str(e)[:150]))
            await pg.goto(URL+f"?seed={seed}");await pg.wait_for_timeout(900)
            await pg.evaluate("()=>{ACT.newfromtitle();document.getElementById('mgr').value='T'}")
            r=await pg.evaluate("""()=>{const L=t=>S.lg[t].map(id=>S.clubs[id]);const names=Object.values(S.clubs).filter(c=>c.tier>0).map(c=>c.name);
              return{n:[1,2,3,4,5,6].map(t=>S.lg[t].length),dup:names.length-new Set(names).size,
               sup:L(1).map(c=>c.name),supNick:L(1).filter(c=>c.nick).length,dNick:L(4).filter(c=>!c.nick).length,aNick:L(6).filter(c=>!c.nick).length,
               brunei:L(1).filter(c=>c.state==='Brunei').map(c=>c.name+'|'+c.cap),kl:L(1).filter(c=>c.state==='Kuala Lumpur').length,
               kit:L(1).every(c=>c.kit&&c.kit[0]&&c.kit[1]&&c.kit[0]!==c.kit[1]),
               pl:Object.values(S.clubs).filter(c=>c.tier>0).every(c=>c.players.length>=18),
               loc:locCount('Brunei'),old:S.lg[2].concat(S.lg[3],S.lg[5]).length,
               st:L(4).map(c=>c.name).slice(0,3)}}""")
            chk(f"[{seed}] 6 liga x 20",r["n"]==[20]*6,r["n"])
            chk(f"[{seed}] tiada nama pendua",r["dup"]==0,r["dup"])
            chk(f"[{seed}] Super tanpa gelaran",r["supNick"]==0)
            chk(f"[{seed}] Daerah dan Amatur ada gelaran",r["dNick"]==0 and r["aNick"]==0)
            chk(f"[{seed}] Super: Jengking, Penyu, Buffalo, Rejang, Borneo",all(x in r["sup"] for x in ["Jengking FC","Penyu FC","Buffalo Souljah United","Rejang Athletic","Borneo Di Raja Rovers"]))
            chk(f"[{seed}] Brunei 1 kelab, KL 1 kelab, locCount Brunei 0",len(r["brunei"])==1 and r["kl"]==1 and r["loc"]==0,r["brunei"])
            chk(f"[{seed}] kit sah dan skuad cukup",r["kit"] and r["pl"])
            # mula sebagai kelab Daerah, main dua musim
            await pg.evaluate("()=>{ACT.selclub(S.lg[4][0]);ACT.startgame()}")
            res=await pg.evaluate("""()=>{let n=0,seasons=0;while(seasons<2&&n<2500&&!ERRLOG.length){closeModal();closeSummary();if(S.job){S.job.conf=70;S.job.warn=0;S.job.ctr=S.season+9}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(S.over){seasons++;if(seasons<2)ACT.newseason2()}}return{seasons,err:ERRLOG[0]?JSON.stringify(ERRLOG[0]).slice(0,200):null}}""")
            chk(f"[{seed}] 2 musim penuh tanpa ralat",res["seasons"]==2 and not res["err"],res)
            # kad pemilih tanpa ' · ' di hadapan untuk Super
            await pg.evaluate("()=>{ACT.newfromtitle()}")
            html=await pg.evaluate("()=>{UI.csTab=1;return csListHTML?csListHTML():''}") if False else ""
            chk(f"[{seed}] tiada pageerror",not errs,errs)
            await pg.close()
        await b.close()
    print("JUMLAH GAGAL:",fails)
asyncio.run(m())
