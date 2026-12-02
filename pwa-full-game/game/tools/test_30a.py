"""3.0 bahagian 1: Jalan ke Asia. Jalankan: python3 tools/test_30a.py (selepas PK_DEV=1 python3 tools/build.py)."""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)

START = """()=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.chalsel(%s);ACT.selclub(id);document.getElementById('mgr').value='Zonan';ACT.startgame();return id}"""
# main satu musim; kekalkan kepercayaan lembaga, terima tawaran sambung kontrak, dan jangan dipecat
SEASON = """()=>{let n=0;while(!S.over&&!S.ended&&n<500){if(S.job){S.job.conf=70;S.job.warn=0;S.job.offers.filter(o=>o.kind==='renew').forEach(o=>acceptJob(o.id))}if(LIVE){try{endLive()}catch(e){}}doAdvance();n++;if(ERRLOG.length)break}
  return{err:ERRLOG.length?JSON.stringify(ERRLOG[0]).slice(0,300):null,over:S.over,no:S.seasonNo}}"""

async def fresh(b, seed, mode):
    pg = await b.new_page(viewport={'width': 1100, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(f"{URL}?seed={seed}"); await pg.wait_for_timeout(1200)
    cid = await pg.evaluate(START % mode)
    return pg, errs, cid

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # 1. mula kerjaya biasa: tiada cabaran
        pg, errs, cid = await fresh(b, 11, "''")
        ok(await pg.evaluate("()=>S.chal===null&&!!S.user"), "kerjaya biasa: S.chal null")
        ok(await pg.evaluate("()=>vHome().indexOf('Mod Cabaran')<0"), "kerjaya biasa: tiada panel cabaran di Utama")
        await pg.close()
        # 2. mula Jalan ke Asia
        pg, errs, cid = await fresh(b, 11, "'asia'")
        r = await pg.evaluate("()=>({c:S.chal,u:S.user,t:S.clubs[S.user].tier,inb:S.inbox.some(m=>/Jalan ke Asia/.test(m.t||m.title||JSON.stringify(m)))})")
        ok(r['c'] and r['c']['st'] == 'on' and r['c']['k'] == 'asia' and r['c']['cid'] == r['u'] and r['t'] == 3, "Jalan ke Asia: S.chal aktif, kelab Liga Kampung")
        ok(r['inb'], "Jalan ke Asia: mesej inbox cabaran")
        ok(await pg.evaluate("()=>vHome().indexOf('Jalan ke Asia')>=0&&vHome().indexOf('1 / 7')>=0"), "panel Utama: musim 1 / 7")
        # 3. satu musim biasa tanpa kelayakan: cabaran masih aktif, tiada ralat
        s1 = await pg.evaluate(SEASON); ok(s1['err'] is None and s1['over'], f"musim 1 tamat tanpa ralat {s1}")
        ok(await pg.evaluate("()=>S.chal.st==='on'&&!S.ach.chalasia"), "musim 1: cabaran masih aktif, tiada lencana")
        # 4. simpan dan muat semula
        ok(await pg.evaluate("()=>{saveFlush();saveSlot('auto');const s=unpack(localStorage.getItem('pk3-slot-auto'));return !!s&&s.chal&&s.chal.st==='on'&&s.sv===SCHEMA}"), "simpan/muat: S.chal dan SCHEMA 21 kekal")
        # 5. migrasi simpanan 2.13 (sv 20, tiada S.chal)
        ok(await pg.evaluate("()=>{const keep=S.chal;delete S.chal;S.sv=20;runMigrations();const r=S.chal===null&&S.sv===SCHEMA;S.chal=keep;return r}"), "migrasi 20 -> 21: S.chal null")
        # 6. menang: paksa kelayakan pada akhir musim 2
        await pg.evaluate("()=>{S.over=false;newSeason()}")
        await pg.evaluate("()=>{const o=asiaQualify;window.__oa=o;window.asiaQualify=function(t,f,h){const r=o(t,f,h);if(!r.acl.includes(S.user))r.acl.push(S.user);return r}}")
        s2 = await pg.evaluate(SEASON); ok(s2['err'] is None and s2['over'], f"musim 2 tamat tanpa ralat {s2}")
        w = await pg.evaluate("()=>({st:S.chal.st,no:S.chal.end&&S.chal.end.no,ach:!!(S.ach&&S.ach.chalasia),tro:(S.trophies||[]).some(t=>/Cabaran Jalan ke Asia berjaya/.test(t.t)),cel:(S.celQ||[]).length})")
        ok(w['st'] == 'won' and w['no'] == 2 and w['ach'] and w['tro'], f"menang pada musim 2: {w}")
        ok(await pg.evaluate("()=>vHome().indexOf('Berjaya')>=0&&vHome().indexOf('chalcard')>=0"), "panel Utama: Berjaya dan butang kad")
        # 7. kad PNG
        await pg.evaluate("()=>{closeModal();ACT.chalcard()}"); await pg.wait_for_timeout(1500)
        card = await pg.evaluate("()=>({w:UI.cardCv&&UI.cardCv.width,h:UI.cardCv&&UI.cardCv.height,src:(document.getElementById('cardimg')||{}).src||'',name:cardFile()})")
        ok(card['w'] == 1080 and card['h'] == 1350 and card['src'].startswith('data:image/png') and card['name'].startswith('kad-cabaran-asia-'), f"kad cabaran 1080x1350 PNG: {card['name']}")
        ok(len(errs) == 0, f"tiada pageerror (menang) {errs[:2]}")
        await pg.close()
        # 8. kalah: tujuh musim tanpa tempat
        pg, errs, cid = await fresh(b, 5, "'asia'")
        for i in range(7):
            s = await pg.evaluate(SEASON)
            if s['err']: break
            st = await pg.evaluate("()=>S.chal.st")
            if st != 'on': break
            await pg.evaluate("()=>{S.over=false;newSeason()}")
        l = await pg.evaluate("()=>({st:S.chal.st,no:S.chal.end&&S.chal.end.no,ach:!!(S.ach&&S.ach.chalasia),user:!!S.user,tier:S.clubs[S.user]?S.clubs[S.user].tier:null,err:ERRLOG.length})")
        # kelab Liga Kampung mungkin melayakkan diri secara sah (juara Piala FA); terima kedua-dua hasil yang sah
        ok(l['err'] == 0 and ((l['st'] == 'lost' and l['no'] == 7 and not l['ach']) or (l['st'] == 'won' and l['ach'])), f"tujuh musim: cabaran tamat sah {l}")
        await pg.evaluate("()=>{closeModal();ACT.chalcard()}"); await pg.wait_for_timeout(1500)
        ok(await pg.evaluate("()=>!!UI.cardCv&&UI.cardCv.height===1350"), "kad cabaran dijana selepas tamat")
        ok(len(errs) == 0, f"tiada pageerror (tujuh musim) {errs[:2]}")
        await pg.close()
        # 9. kalah kerana meninggalkan kelab
        pg, errs, cid = await fresh(b, 21, "'asia'")
        await pg.evaluate(SEASON)
        await pg.evaluate("()=>{resignUser()}")
        r = await pg.evaluate("()=>({st:S.chal.st,why:S.chal.end&&S.chal.end.why,ach:!!(S.ach&&S.ach.chalasia)})")
        ok(r['st'] == 'lost' and not r['ach'] and 'letak jawatan' in r['why'], f"letak jawatan: cabaran gagal ({r['why']})")
        # sambung dengan kelab lain: kerjaya normal, cabaran tak diaktifkan semula
        await pg.evaluate("()=>{const o=S.job.offers[0];if(o)takeJob(o.cid)}")
        ok(await pg.evaluate("()=>S.chal.st==='lost'"), "kelab baharu: status cabaran kekal gagal")
        ok(len(errs) == 0, f"tiada pageerror (letak jawatan) {errs[:2]}")
        await pg.close()
        # 10. benih sama, keputusan sama: cabaran tak ubah simulasi
        res = []
        for mode in ("''", "'asia'"):
            pg, errs, cid = await fresh(b, 33, mode)
            await pg.evaluate(SEASON)
            res.append(await pg.evaluate("()=>JSON.stringify(leagueTable(3).map(r=>[r.id,r.pts]))"))
            await pg.close()
        ok(res[0] == res[1], "benih sama: jadual liga musim 1 sama dengan dan tanpa cabaran")
        await b.close()
    print("\nGAGAL:" if fails else "\nSEMUA LULUS", fails if fails else "")
    sys.exit(1 if fails else 0)
asyncio.run(main())
