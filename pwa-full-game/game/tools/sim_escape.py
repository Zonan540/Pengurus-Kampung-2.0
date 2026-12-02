"""Ukur kesukaran Great Escape: banyak dunia, dua jenis pengurus.
  idle = susunan automatik, tiada pindahan (had bawah)
  bot  = beli pemain terbaik yang mampu dibeli dengan bajet (tanpa runding; anggaran pengurus sederhana, bukan pakar)
python3 tools/sim_escape.py <seed_mula> <bilangan> <idle|bot> <bajet_RM> <fail_output> [gap_min gap_maks]"""
import asyncio, sys, json, time
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")

BOT = """(B)=>{const c=S.clubs[S.user];const d=B-ESC_BUDGET;c.tb=Math.max(0,c.tb+d);c.bal+=d;let n=0;const spent=[];
  for(let it=0;it<10;it++){
    const k={g:1,d:4,m:4,a:2};const mine=c.players.map(id=>S.players[id]).filter(Boolean);
    const gOf=p=>PGROUP[p.pos];const top={};for(const g in k){const l=mine.filter(p=>gOf(p)===g).map(ability).sort((a,b)=>b-a);top[g]=l[k[g]-1]!=null?l[k[g]-1]:0}
    const wbLeft=c.wb-wageBill(S.user);let best=null,bs=0;
    for(const p of Object.values(S.players)){if(p.club===S.user||p.loan||p.res||p.age>33)continue;const g=gOf(p);if(!top.hasOwnProperty(g))continue;const gain=ability(p)-top[g];if(gain<0.4)continue;
      const fee=p.club?asking(p):0;if(fee>c.tb)continue;const w=wageDemand(p,S.user,false);if(w>wbLeft)continue;
      let err=null;try{err=canBuy(S.user,p,fee,w,0,false)}catch(e){err='x'}if(err)continue;
      const sc=gain*gain/(fee+w*24+1e5);if(sc>bs){bs=sc;best={p,fee,w}}}
    if(!best)break;doTransfer(best.p.id,S.user,best.fee,best.w,3);n++;spent.push(Math.round(best.fee));setUserAuto(curTac().form)}
  return{n,spent:spent.reduce((a,b)=>a+b,0)}}"""
STEP = """(bot)=>{let n=0;const r0=S.t;while(!S.over&&!S.ended&&n<500){if(S.job){S.job.warn=0;S.job.offers.filter(o=>o.kind==='renew').forEach(o=>acceptJob(o.id))}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break;if(bot&&S.user&&chalRound()<30&&S.t%1===0)try{setUserAuto(curTac().form)}catch(e){}}
  return ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,200):null}"""

async def main():
    s0, n, pol, bud, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for seed in range(s0, s0 + n):
            t0 = time.time()
            pg = await b.new_page(); await pg.goto(f"{URL}?seed={seed}"); await pg.wait_for_timeout(900)
            if len(sys.argv) > 7: await pg.evaluate(f"()=>{{ESC_GAP[0]={int(sys.argv[6])};ESC_GAP[1]={int(sys.argv[7])}}}")
            await pg.evaluate("()=>{ACT.newfromtitle();ACT.chalsel('escape');document.getElementById('mgr').value='Sim';ACT.startgame()}")
            await pg.wait_for_function("()=>S&&S.user&&S.chal", timeout=300000)
            row = await pg.evaluate("()=>({seed:0,gap:S.chal.gap0,tries:S.chal.tries,pts0:S.chal.pts0,win:windowInfo()})")
            row['seed'] = seed; row['pol'] = pol; row['bud'] = bud
            if pol == 'bot': row['buy'] = await pg.evaluate(BOT, bud)
            else: await pg.evaluate("(B)=>{const c=S.clubs[S.user];const d=B-ESC_BUDGET;c.tb=Math.max(0,c.tb+d);c.bal+=d}", bud)
            err = await pg.evaluate(STEP, pol == 'bot')
            if err: row['err'] = err
            else:
                row['st'] = await pg.evaluate("()=>S.chal.st"); row['pos'] = await pg.evaluate("()=>S.chal.end?S.chal.end.pos:null")
                row['pts'] = await pg.evaluate("()=>S.chal.end?S.chal.end.pts:null")
            row['sec'] = round(time.time() - t0, 1)
            open(out, "a").write(json.dumps(row) + "\n"); await pg.close()
        await b.close()
asyncio.run(main())
