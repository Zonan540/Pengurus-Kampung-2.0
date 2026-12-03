"""3.0 multipemain peringkat 1: enjin dua pemain. Jalankan: python3 tools/test_30x.py (selepas PK_DEV=1 python3 tools/build.py)."""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
START = """()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.chalsel('');ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame()}"""
# PACKS: kelab sendiri (host) dan kelab sama (kawan) supaya id bertembung diuji
SETUP = """()=>{window.A=mpPack(S.user);window.B=mpPack(Object.keys(S.clubs).filter(k=>S.clubs[k].tier==S.clubs[S.user].tier&&k!==S.user)[0])}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL + "?seed=11"); await pg.wait_for_timeout(900); await pg.evaluate(START); await pg.evaluate(SETUP)
        SNAP = "()=>{const o=Object.assign({},S);delete o.bld;return JSON.stringify(o)}"  # bld = cap yang ditulis autosimpan, bukan enjin
        before = await pg.evaluate(SNAP)
        r = await pg.evaluate("""()=>{const M=mpNew(A,B);const sd=M.m.sides;return{n:sd.map(x=>x.on.length),mine:sd[0].on.map(e=>e.id.slice(2)).join()===A.lu.xi.join(),tac:!!sd[0].tac,neutral:M.m.neutral,us:M.m.userSide}}""")
        ok(r['n'] == [11, 11] and r['mine'] and r['tac'] and r['us'] == -1 and r['neutral'], f"mula: 11 lawan 11, kesebelasan host kekal {r}")
        r = await pg.evaluate("""()=>{const M=mpNew(A,A);mpStep(M);const m=M.m,o=[];
          const sub=(s)=>mpCmd(M,s,{k:'sub',out:m.sides[s].on.filter(e=>!e.off&&e.pos!=='GK')[0].id,in:m.sides[s].bench[1]});
          o.push(sub(0).ok,sub(1).ok);o.push(mpCmd(M,1,{k:'ment',v:'G'}).ok,m.sides[1].ment,m.sides[0].ment);
          o.push(mpCmd(M,0,{k:'form',v:'4-3-3'}).ok,m.sides[0].form);o.push(mpCmd(M,0,{k:'tac',v:{press:'H'}}).ok,m.sides[0].tac.press);
          return{o,notes:M.notes.map(n=>n.s),subs:m.sides.map(x=>x.subs),ids:new Set(Object.keys(M.W.players)).size===A.players.length*2}}""")
        ok(r['o'][:4] == [True, True, True, 'G'] and r['o'][5:] == [True, '4-3-3', True, 'H'], f"arahan dua pihak bila-bila masa {r['o']}")
        ok(r['notes'] == [0, 1] and r['subs'] == [4, 4], f"notis pertukaran untuk lawan {r['notes']}")
        ok(r['ids'], "kelab sama dua pihak: id tak bertembung")
        r = await pg.evaluate("""()=>{const M=mpNew(A,B);mpStep(M);const n=M.m.log.length;mpCmd(M,0,{k:'form',v:'4-3-3'});mpCmd(M,1,{k:'ment',v:'S'});mpCmd(M,1,{k:'ment',v:'G'});mpCmd(M,0,{k:'tac',v:{press:'H',tempo:'L'}});mpCmd(M,0,{k:'tac',v:{press:'H'}});
          return{x:M.m.log.slice(n).map(l=>l.x),v:M.m.venue,mgr:[A.mgr,B.mgr]}}""")
        j = " | ".join(r['x'])
        ok(all(k in j for k in ['formasi kepada 4-3-3', 'bertukar kepada mod menyerang', 'tekanan kepada tinggi', 'tempo kepada perlahan']) and j.count('tekanan') == 1, f"ulasan perubahan taktik: {j}")
        ok(r['v'] == 'Stadium Nasional Bukit Jalil' and all(r['mgr']), f"Bukit Jalil, nama pengurus dibawa {r['mgr']}")
        r = await pg.evaluate("""()=>{const M=mpNew(A,B);mpStep(M);const bad=[null,{k:'x'},{k:'sub',out:'h:zzz',in:'zzz'},{k:'sub',out:M.m.sides[0].on[3].id,in:M.m.sides[1].bench[0]},
          {k:'ment',v:'constructor'},{k:'form',v:'__proto__'},{k:'tac',v:{press:'<img>'}}].map(c=>mpCmd(M,0,c).ok);
          let n=0;for(let i=0;i<9;i++){const on=M.m.sides[1].on.filter(e=>!e.off&&!e.red&&e.pos!=='GK');if(M.m.sides[1].bench.length&&mpCmd(M,1,{k:'sub',out:on[0].id,in:M.m.sides[1].bench[0]}).ok)n++}
          return{bad,n,side:mpCmd(M,7,{k:'ment',v:'S'}).ok}}""")
        ok(not any(r['bad']) and not r['side'], f"arahan palsu ditolak {r['bad']}")
        ok(r['n'] <= 5, f"had 5 pertukaran ({r['n']})")
        r = await pg.evaluate("""()=>{const out={g:0,d:0,w:[0,0],err:0,ph:[],ai:0};const keep=S;
          for(let i=0;i<300;i++){const M=mpNew(A,A);let k=0;while(mpStep(M)&&k++<200){if(i===0&&!out.ph.includes(M.m.phase))out.ph.push(M.m.phase)}
            const m=M.m;if(!m.done||S!==keep)out.err++;out.g+=m.sc[0]+m.sc[1];if(m.sc[0]===m.sc[1])out.d++;else out.w[m.sc[0]>m.sc[1]?0:1]++;
            out.ai+=m.subsLog.length-m.log.filter(l=>l.k==='inj').length;if(m.pens||m.et)out.err++}
          return out}""")
        ok(r['err'] == 0 and r['ph'] == ['1H', 'HT', '2H', 'ST', 'END'], f"300 perlawanan tamat, tiada masa tambahan/penalti {r['ph']}")
        ok(r['d'] > 0, f"seri kekal seri ({r['d']}/300)")
        ok(r['ai'] <= 0, f"komputer tak buat pertukaran bagi pihak pemain ({r['ai']})")
        ok(abs(r['w'][0] - r['w'][1]) < 45, f"skuad sama: tiada kelebihan host, menang {r['w']}, purata {r['g']/300:.2f} gol")
        ok(await pg.evaluate(SNAP) == before, "simpanan kerjaya tak berubah langsung")
        ok(not errs, f"tiada pageerror {errs[:2]}")
        await b.close()
    print("GAGAL", len(fails)) if fails else print("SEMUA LULUS"); sys.exit(1 if fails else 0)
asyncio.run(main())
