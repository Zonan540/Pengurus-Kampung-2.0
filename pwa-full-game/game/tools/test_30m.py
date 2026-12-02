"""3.0 skrin pemilihan kelab dunia 120 kelab. Jalankan selepas PK_DEV=1 python3 tools/build.py"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
        await pg.goto(URL + "?seed=6"); await pg.wait_for_timeout(900)
        await pg.evaluate("()=>ACT.newfromtitle()")
        cnt = lambda: pg.evaluate("document.querySelectorAll('#cslist .ccard').length")
        ok(await pg.evaluate("document.querySelectorAll('[role=tab]').length") == 6, "W6: enam tab")
        ok(await cnt() == 20, "W6: tab lalai 20 kelab")
        ok(await pg.evaluate("document.querySelector('[role=tab][aria-selected=true]').textContent.includes('Kampung')"), "W6: tab lalai Liga Kampung")
        for tab, n in [(6, 'Amatur'), (4, 'Daerah'), (3, 'Negeri'), (2, 'Kebangsaan')]:
            await pg.evaluate("t=>ACT.cstab(t)", tab)
            ok(await cnt() == 20 and n in await pg.evaluate("document.querySelector('[role=tab][aria-selected=true]').textContent"), f"W6: tab {n} 20 kelab")
        await pg.evaluate("()=>ACT.cstab(3)")
        st = await pg.evaluate("S.clubs[S.lg[3][0]].state")
        await pg.evaluate("s=>{const e=document.getElementById('cs_st');e.value=s;e.dispatchEvent(new Event('change',{bubbles:true}))}", st)
        n_st = await cnt(); exp = await pg.evaluate("s=>S.lg[3].filter(i=>S.clubs[i].state===s).length", st)
        ok(n_st == exp and 0 < n_st <= 20, f"W6: penapis negeri {st} = {n_st}")
        nm = await pg.evaluate("S.clubs[S.lg[3][0]].name.slice(0,4).toLowerCase()")
        await pg.evaluate("q=>{const e=document.getElementById('cs_q');e.value=q;e.dispatchEvent(new Event('input',{bubbles:true}))}", nm)
        ok(0 < await cnt() <= 20 and await pg.evaluate("document.activeElement!==null"), "W6: carian menapis senarai")
        await pg.evaluate("()=>{const e=document.getElementById('cs_q');e.value='zzzzqq';e.dispatchEvent(new Event('input',{bubbles:true}))}")
        ok(await cnt() == 0 and 'Tiada kelab' in await pg.evaluate("document.getElementById('cslist').innerText"), "W6: carian tiada padanan")
        await pg.evaluate("()=>{UI.csQ='';UI.csState='';ACT.cstab(1)}")
        ok(await cnt() == 20 and await pg.evaluate("[...document.querySelectorAll('#cslist .ccard')].every(c=>c.disabled)"), "W6: tab Super semua dikunci")
        await pg.evaluate("()=>{UI.selClub=S.lg[1][0];ACT.startgame()}")
        ok(await pg.evaluate("!S.user"), "W6: kelab Super tak boleh dimulakan walau dipaksa")
        await pg.evaluate("()=>{ACT.cstab(6);UI.selClub=S.lg[6][0];document.getElementById('mgr').value='Z';ACT.startgame()}")
        ok(await pg.evaluate("S.user&&S.clubs[S.user].tier===6"), "W6: mula dari kelab Liga Amatur")
        # cabaran
        await pg.evaluate("()=>{ACT.newfromtitle();ACT.chalsel('asia')}")
        ok(await pg.evaluate("document.querySelectorAll('[role=tab]').length")==1 and await cnt()==20, "W6: cabaran Asia hanya tab Negeri")
        await pg.evaluate("()=>ACT.chalsel('local')")
        ok(await pg.evaluate("document.querySelectorAll('[role=tab]').length")==1, "W6: Anak Tempatan hanya tab Negeri")
        # kelab sendiri
        await pg.evaluate("()=>{ACT.newfromtitle()}")
        ok(await pg.evaluate("S.clubs[ownWeakest()].tier")==5 and 'Liga Kampung' in await pg.evaluate("document.body.innerText"), "W6: kelab sendiri ganti kelab Liga Kampung")
        # dunia lama
        await pg.goto(URL + "?seed=6&world=3"); await pg.wait_for_timeout(900)
        await pg.evaluate("()=>ACT.newfromtitle()")
        ok(await pg.evaluate("document.querySelectorAll('[role=tab]').length")==0 and await pg.evaluate("document.querySelectorAll('.ccard').length")==20, "W3: senarai asal 20 kelab tanpa tab")
        ok(not errs, f"tiada pageerror {errs}")
        await b.close()
    print("JUMLAH GAGAL:", len(fails))
asyncio.run(main())
