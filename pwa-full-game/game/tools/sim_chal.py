#!/usr/bin/env python3
"""Simulasi cabaran dengan bot pasif (pengurus tak buat apa-apa selain susunan automatik). Guna: sim_chal.py <asia|escape|local> <seed...> [world=3]"""
import asyncio, sys, json
from pathlib import Path
from playwright.async_api import async_playwright
EB = int(__import__("os").environ.get("EB","0"))
EG = __import__("os").environ.get("EG","null")
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
BOT = """()=>{if(!S.user)return 0;const me=S.clubs[S.user];let n=0;
 const cand=Object.values(S.players).filter(p=>p.club!==S.user&&!p.loan&&(!p.club||S.clubs[p.club]&&S.clubs[p.club].tier>0)).sort((a,b)=>ability(b)-ability(a));
 for(const p of cand){if(n>=%d)break;const mine=me.players.map(id=>S.players[id]).filter(q=>q.pos===p.pos).map(q=>ability(q));
  const worst=mine.length?Math.min(...mine):0;if(ability(p)<=worst+0.5)continue;
  const fee=p.club?asking(p):0,w=wageFor(p);if(canBuy(S.user,p,fee,w))continue;try{doTransfer(p.id,S.user,fee,w,3);n++}catch(e){}}
 try{setUserAuto(S.prof.form)}catch(e){}return n}"""
RUN = """()=>{let n=0;while(!S.over&&!S.ended&&n<900){closeModal();closeSummary();if(S.job){S.job.conf=70;S.job.warn=0;S.job.ctr=S.season+9}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}
 return{n,err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null}}"""
async def one(b, kind, seed, extra, bot):
    pg = await b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    await pg.goto(f"{URL}?seed={seed}{extra}"); await pg.evaluate("()=>{window.__EB=%d;window.__EG=%s}" % (EB, EG)); await pg.wait_for_timeout(900)
    await pg.evaluate("()=>{ACT.newfromtitle();document.getElementById('mgr').value='Bot'}")
    await pg.evaluate("()=>{window.sackUser=function(){}}")
    out = {"seed": seed}
    if kind == "escape":
        await pg.evaluate("()=>{if(window.__EB)ESC_BUDGET6=window.__EB;if(window.__EG)ESC_GAP6=window.__EG;UI.chal='escape';escapeRun('Bot',35,'4-4-2')}")
        out["start"] = await pg.evaluate("()=>({pos:S.chal.pos0,gap:S.chal.gap0,tries:S.chal.tries,tier:S.clubs[S.user].tier,bal:S.clubs[S.user].bal})")
        if bot: out["bought"] = await pg.evaluate(BOT % bot)
        r = await pg.evaluate(RUN); out.update(r)
        out["res"] = await pg.evaluate("()=>S.chal&&S.chal.st+'|'+JSON.stringify(S.chal.end)")
    else:
        pick = "S.lg[3][" + str(seed % 20) + "]"
        if __import__("os").environ.get("PICK") == "top":
            pick = "S.lg[3].slice().sort((a,b)=>clubStrength(b)-clubStrength(a))[%d]" % (seed % 3)
        if kind == "local":
            pick = "(S.lg[3].filter(id=>locOK(S.clubs[id].state))[%d])" % (seed % 10)
        await pg.evaluate("()=>{UI.chal='%s';ACT.selclub(%s);ACT.startgame()}" % (kind, pick))
        out["start"] = await pg.evaluate("()=>({club:S.clubs[S.user].name,tier:S.clubs[S.user].tier,chal:S.chal&&S.chal.k})")
        for s in range(8 if kind == "asia" else 6):
            if bot: out["bought"] = out.get("bought", 0) + await pg.evaluate(BOT % bot)
            r = await pg.evaluate(RUN)
            if r["err"]: out["err"] = r["err"]; break
            st = await pg.evaluate("()=>S.chal?S.chal.st:'none'")
            tier = await pg.evaluate("()=>S.user&&S.clubs[S.user]?S.clubs[S.user].tier:-1")
            out.setdefault("path", []).append(tier)
            if st != "on": break
            await pg.evaluate("()=>{ACT.newseason2()}"); await pg.wait_for_timeout(500)
        out["res"] = await pg.evaluate("()=>S.chal&&S.chal.st+'|'+(S.chal.end?JSON.stringify(S.chal.end):'')")
    out["pageerrors"] = errs[:1]; await pg.close(); return out
async def main():
    kind = sys.argv[1]; seeds = [int(x) for x in sys.argv[2:] if x.isdigit()]; extra = "&world=3" if "world=3" in sys.argv else ""; bot = next((int(a[4:]) for a in sys.argv if a.startswith("bot=")), 0)
    async with async_playwright() as p:
        b = await p.chromium.launch(); res = []
        for sd in seeds:
            r = await one(b, kind, sd, extra, bot); res.append(r); print(json.dumps(r, ensure_ascii=False)[:330], flush=True)
        won = sum(1 for r in res if str(r.get("res","")).startswith("won"))
        print(f"MENANG {won}/{len(res)}")
asyncio.run(main())
