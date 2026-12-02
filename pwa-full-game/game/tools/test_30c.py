"""3.0 bahagian 3: Anak Tempatan. Jalankan: python3 tools/test_30c.py (selepas PK_DEV=1 python3 tools/build.py)."""
import asyncio, sys, json
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)

START = """()=>{ACT.newfromtitle();ACT.chalsel('local');document.getElementById('mgr').value='Zonan';
  const cid=S.lg[3].find(c=>locOK(S.clubs[c].state));UI.selClub=cid;
  const c=S.clubs[cid];window.__pre={ids:[...c.players,...c.res],nonloc:[...c.players,...c.res].filter(id=>!isLoc(S.players[id],c.state)).length};ACT.startgame();return cid}"""
SEASON = """()=>{let n=0;while(!S.over&&!S.ended&&n<500){if(S.job){S.job.conf=90;S.job.warn=0;S.job.offers.filter(o=>o.kind==='renew').forEach(o=>acceptJob(o.id))}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}
  return{err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,300):null,over:S.over,user:S.user,no:S.seasonNo}}"""

async def newpage(b, seed):
    pg = await b.new_page(viewport={'width': 1100, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(f"{URL}?seed={seed}&world=3"); await pg.wait_for_timeout(1200)
    return pg, errs

async def local_start(b, seed):
    pg, errs = await newpage(b, seed)
    await pg.evaluate(START)
    await pg.wait_for_function("()=>S&&S.user&&S.chal", timeout=60000)
    return pg, errs

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # 1. skrin mula
        pg, errs = await newpage(b, 5)
        await pg.evaluate("()=>{ACT.newfromtitle();ACT.chalsel('local')}")
        h = await pg.evaluate("()=>document.getElementById('app').innerHTML")
        ok('sekurang-kurangnya 3 kelab liga' in h and 'tidak boleh diundur' in h, "penerangan cabaran ada peraturan 3 kelab dan amaran tak boleh diundur")
        info = await pg.evaluate("""()=>{const l=S.lg[3].map(c=>({c,ok:locOK(S.clubs[c].state)}));return{n:l.length,lock:l.filter(x=>!x.ok).length,dis:document.querySelectorAll('.ccard[disabled]').length,reason:(document.getElementById('app').innerHTML.match(/Negeri ini ada kurang 3 kelab liga/g)||[]).length}}""")
        print('   kad:', info)
        ok(info['n'] == 20 and info['dis'] == info['lock'] and info['reason'] == info['lock'], "kelab negeri <3 kelab dikunci dengan sebab")
        ok(info['n'] - info['lock'] >= 12, f"cukup kelab layak ({info['n']-info['lock']} daripada 20)")
        ok(await pg.evaluate("()=>document.querySelector('[data-act=startgame]').disabled"), "butang mula tak aktif sebelum pilih kelab")
        # kelab terkunci tak boleh dimulakan
        if info['lock']:
            r = await pg.evaluate("()=>{UI.selClub=S.lg[3].find(c=>!locOK(S.clubs[c].state));ACT.startgame();return{u:S.user,m:!!document.getElementById('modal').innerHTML}}")
            ok(not r['u'], "kelab terkunci: permainan tak bermula")
        await pg.close()
        # 2. mula, pemain ditukar
        pg, errs = await local_start(b, 5)
        r = await pg.evaluate("""()=>{const C=S.chal,c=S.clubs[S.user],ids=[...c.players,...c.res];const lu=(S.lu.xi||[]).filter(Boolean);
          return{k:C.k,st:C.st,state:C.state,st2:c.state,nonloc:ids.filter(id=>!isLoc(S.players[id],C.state)).length,same:JSON.stringify(ids.slice().sort())===JSON.stringify(window.__pre.ids.slice().sort()),
          pre:window.__pre.nonloc,sq:locSquad(),luok:lu.every(id=>S.players[id]&&S.players[id].club===S.user),gk:ids.filter(id=>S.players[id].pos==='GK').length,
          allMas:ids.every(id=>S.players[id].nat==='MAS'&&!S.players[id].imp),msg:S.inbox.some(m=>JSON.stringify(m).includes('Anak Tempatan')),err:ERRLOG.length}}""")
        print('   mula:', r)
        ok(r['k'] == 'local' and r['st'] == 'on' and r['state'] == r['st2'], "S.chal local aktif, negeri = negeri kelab")
        ok(r['nonloc'] == 0 and r['same'], f"semua pemain tempatan, id skuad sama (tukar di tempat; {r['pre']} diganti)")
        ok(r['luok'] and r['gk'] >= 2 and r['allMas'] and r['err'] == 0, "barisan sah, ada penjaga gol, semua MAS, tiada ralat")
        ok(r['msg'], "mesej papan cabaran dalam inbox")
        ok(await pg.evaluate("()=>{const h=vHome();return h.indexOf('Anak Tempatan')>=0&&h.indexOf('Skuad tempatan')>=0&&h.indexOf('chalrelease')>=0}"), "panel Utama: skuad tempatan + butang lepaskan sekatan")
        # 3. sekat pemain masuk
        r = await pg.evaluate("""()=>{const st=S.chal.state;const all=Object.values(S.players);
          const nl=all.find(p=>p.club&&p.club!==S.user&&S.clubs[p.club].tier>0&&!isLoc(p,st)&&!p.loan);
          const lo=all.find(p=>p.club&&p.club!==S.user&&S.clubs[p.club].tier>0&&isLoc(p,st)&&!p.loan);
          const fa=all.find(p=>!p.club&&!isLoc(p,st));
          const e1=canBuy(S.user,nl,1,1,false,false);const e3=fa?canBuy(S.user,fa,0,1,false,false):'x';const e4=fa?canBuy(S.user,fa,0,1,false,true):'x';
          const lr=loanRequest(nl.id,6,1);
          return{e1:String(e1),loc:lo?atErr(lo):'(tiada)',e3:String(e3),e4:String(e4),lr:lr.msg,lrok:lr.ok,haslo:!!lo,hasfa:!!fa}}""")
        print('   sekat:', r)
        ok('Bukan anak tempatan' in r['e1'], "beli pemain bukan tempatan disekat")
        ok(r['loc'] == '' and r['haslo'], "pemain tempatan dari kelab lain lulus semakan tempatan")
        ok((not r['hasfa']) or ('Bukan anak tempatan' in r['e3'] and 'Bukan anak tempatan' in r['e4']), "ejen bebas dan Bosman bukan tempatan disekat")
        ok(r['lrok'] is False and 'Bukan anak tempatan' in r['lr'], "pinjaman masuk bukan tempatan disekat")
        # 4. pelapis akademi
        r = await pg.evaluate("""()=>{const c=S.clubs[S.user];const a=[];for(let i=0;i<30;i++){const p=makeYouth(c);a.push(isLoc(p,c.state))}
          const o=S.lg[3].find(x=>x!==S.user);const co=S.clubs[o];const b=[];for(let i=0;i<30;i++){b.push(isLoc(makeYouth(co),co.state))}
          return{mine:a.every(Boolean),other:b.every(Boolean)}}""")
        ok(r['mine'], "pelapis akademi kelab pengguna: 30/30 tempatan")
        ok(not r['other'], "kelab lain tak terjejas (ada pelapis bukan tempatan)")
        # 5. simpan / muat
        ok(await pg.evaluate("()=>{saveFlush();saveSlot('auto');const s=unpack(localStorage.getItem('pk3-slot-auto'));return !!s&&s.chal&&s.chal.k==='local'&&s.chal.state===S.chal.state&&s.sv===SCHEMA}"), "simpan/muat: S.chal local + negeri kekal")
        # 6. musim penuh: skuad kekal tempatan, tiada ralat
        s1 = await pg.evaluate(SEASON)
        ok(s1['err'] is None and s1['over'], f"musim penuh tanpa ralat {s1}")
        r = await pg.evaluate("()=>{const C=S.chal;if(!S.user)return{gone:1,st:C.st};const[n,t]=locSquad();return{st:C.st,n,t}}")
        print('   selepas musim:', r)
        ok(r.get('gone') or r['n'] == r['t'] or r['st'] != 'on', "selepas musim: skuad kekal 100% tempatan")
        await pg.close()
        # 7. menang
        pg, errs = await local_start(b, 7)
        r = await pg.evaluate("""()=>{locSeasonEnd({user:{l:2,pos:1}});const a=S.chal.st;
          locSeasonEnd({user:{l:1,pos:3}});const b=S.chal.st;
          const c=S.clubs[S.user];const keep=c.players[0];const pl=S.players[keep];const oldbp=pl.bp;pl.bp='XX';locSeasonEnd({user:{l:1,pos:1}});const d=S.chal.st;pl.bp=oldbp;
          locSeasonEnd({user:{l:1,pos:1}});
          return{lower:a,third:b,notall:d,st:S.chal.st,ask:S.chal.ask,ach:!!(S.ach&&S.ach.chalnegeri),tro:(S.trophies||[]).some(t=>t.t==='Cabaran Anak Tempatan berjaya'),end:S.chal.end}}""")
        print('   menang:', r)
        ok(r['lower'] == 'on' and r['third'] == 'on', "juara divisyen bawah / bukan juara: cabaran terus")
        ok(r['notall'] == 'on', "juara tapi skuad tak 100% tempatan: tak menang")
        ok(r['st'] == 'won' and r['ask'] == 1 and r['ach'] and r['tro'], "juara Liga Kebangsaan 100% tempatan: menang, lencana, trofi, tetingkap pilihan dipasang")
        ok(await pg.evaluate("()=>{atErr(Object.values(S.players).find(p=>p.club&&!isLoc(p,S.chal.state)));return atErr(Object.values(S.players).find(p=>p.club&&!isLoc(p,S.chal.state)))===''}"), "selepas menang sekatan terangkat")
        r = await pg.evaluate("()=>{closeModal();const q=document.getElementById('summ');if(q)q.innerHTML='';S.celQ=[];UI.screen='game';window.seqDue=()=>false;chalAskOpen();return document.getElementById('modal').innerHTML}")
        ok('tidak boleh diundur' in r and 'chalcont' in r, "tetingkap pilihan: amaran keputusan tidak boleh diundur")
        ok(await pg.evaluate("()=>{mChalCard();return true}"), "kad kongsi dijana (menang)")
        await pg.wait_for_timeout(800)
        ok(await pg.evaluate("()=>/anak-tempatan/.test(UI.cardName||'')&&!!UI.cardCv"), "nama fail kad anak-tempatan")
        ok(not errs and await pg.evaluate("()=>ERRLOG.length===0"), "tiada ralat (menang)")
        await pg.close()
        # 8. lepaskan sekatan
        pg, errs = await local_start(b, 9)
        ok(await pg.evaluate("()=>{ACT.chalrelease();return document.getElementById('modal').innerHTML.includes('tidak boleh diundur')}"), "pengesahan lepaskan sekatan: amaran tak boleh diundur")
        r = await pg.evaluate("""()=>{ACT.chalreleaseok();return{st:S.chal.st,rel:S.chal.end.rel,ach:!!(S.ach&&S.ach.chalnegeri),free:atErr(Object.values(S.players).find(p=>p.club&&!isLoc(p,S.chal.state)))===''}}""")
        ok(r['st'] == 'lost' and r['rel'] and not r['ach'] and r['free'], "lepaskan: tamat tanpa lencana, sekatan terangkat")
        ok(await pg.evaluate("()=>{const h=vHome();return h.indexOf('Ditamatkan')>=0}"), "panel Utama: Ditamatkan")
        await pg.close()
        # 9. tinggalkan kelab
        pg, errs = await local_start(b, 11)
        r = await pg.evaluate("""()=>{chalLeave('dipecat');return{st:S.chal.st,rel:!!S.chal.end.rel,ach:!!(S.ach&&S.ach.chalnegeri),why:S.chal.end.why}}""")
        ok(r['st'] == 'lost' and not r['rel'] and not r['ach'] and 'Liga Kebangsaan' in r['why'], "tinggalkan kelab: gagal, tiada lencana")
        ok(not errs and await pg.evaluate("()=>ERRLOG.length===0"), "tiada ralat (gagal)")
        await pg.close()
        # 10. kerjaya biasa tak terjejas
        pg, errs = await newpage(b, 5)
        await pg.evaluate("()=>{ACT.newfromtitle();document.getElementById('mgr').value='Zonan';UI.selClub=S.lg[3][0];ACT.startgame()}")
        await pg.wait_for_function("()=>S&&S.user", timeout=60000)
        ok(await pg.evaluate("()=>!S.chal&&atErr(Object.values(S.players)[0])===''"), "kerjaya biasa: tiada S.chal, tiada sekatan")
        fp = await pg.evaluate("()=>Object.values(S.players).slice(0,200).map(p=>p.name+p.bp+p.a.pas).join('|').length+':'+S.nextP")
        print('   cap jari dunia (seed 5, biasa):', fp)
        await pg.close()
        await b.close()
    print('\nGAGAL:', len(fails)); sys.exit(1 if fails else 0)
asyncio.run(main())
