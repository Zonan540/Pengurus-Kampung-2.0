"""3.0 regresi (patch_30zl): pilihan skrin daripada kerjaya lama tak merosakkan kerjaya lain. Jalankan selepas PK_DEV=1 python3 tools/build.py"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
URL = (Path(__file__).resolve().parent.parent / "public/index.html").as_uri()
NEW = """()=>{ACT.newfromtitle();if(!S)baruGo();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier===3);ACT.selclub(id);
  document.getElementById('mgr').value='Z';ACT.startgame();window.sackUser=function(){};frEnsure()}"""
VIEWS = """()=>{const o=[];UI.view='home';render();for(const v of [...new Set([...document.querySelectorAll('[data-act=nav]')].map(e=>e.dataset.arg))]){try{UI.view=v;render()}catch(e){o.push(v+': '+e.message)}}return o}"""
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1100, "height": 900})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        async def buka(q):
            await pg.goto(URL + q); await pg.wait_for_timeout(900)
        # 1. tawaran persahabatan dipilih, tutup, muat kerjaya dengan tawaran lebih sedikit
        for seed in range(1, 40):
            await buka(f"?seed={seed}"); await pg.evaluate("localStorage.clear()"); await buka(f"?seed={seed}"); await pg.evaluate(NEW)
            if await pg.evaluate("S.fr.opts.length") >= 4: break
        await pg.evaluate("()=>{S.fr.opts=S.fr.opts.slice(0,3);saveFlush();saveSlot('1')}")
        await pg.evaluate("()=>{S.fr.opts.push(S.fr.opts[0],S.fr.opts[1]);ACT.fropen();[0,1,2,3,4].forEach(i=>ACT.frtog(String(i)));closeModal();ACT.loadslot('1');ACT.fropen()}")
        t = await pg.inner_text("#modal"); ok("Dipilih 0/3" in t, "selepas muat slot lain, tiada pilihan lama dalam tetingkap persahabatan")
        await pg.evaluate("()=>{closeModal();UI.frSel=[0,3,4];ACT.frok()}")
        ok(not await pg.evaluate("S.fr.done"), "pilihan tak sah (indeks luar senarai) tak dikira, jadual tak disahkan")
        n = await pg.evaluate("()=>{UI.frSel=[];ACT.fropen();[0,1,2].forEach(i=>ACT.frtog(String(i)));ACT.frok();return [S.fr.done,Object.values(S.fixtures).filter(f=>f.comp==='FR').length]}")
        ok(n == [True, 3], f"pilihan sah disahkan: {n}")
        # 2. tab liga dunia 120 kelab dibawa ke kerjaya dunia lama, dan sebaliknya
        await buka("?seed=4&world=3"); await pg.evaluate("localStorage.clear()"); await buka("?seed=4&world=3"); await pg.evaluate(NEW)
        await pg.evaluate("()=>{saveFlush();saveSlot('2')}")
        await buka("?seed=9"); await pg.evaluate(NEW)
        await pg.evaluate("()=>{UI.statLg=6;UI.awLg=6;UI.lgView=6;UI.tf.tier='6';ACT.loadslot('2')}")
        ok(await pg.evaluate("TIERS.length") == 3, "kerjaya lama dimuat (3 liga)")
        ok(await pg.evaluate("[UI.statLg,UI.awLg,UI.lgView,UI.tf.tier]") == [None, None, None, ""], "pilihan liga direset")
        v = await pg.evaluate(VIEWS); ok(not v, f"semua skrin kerjaya lama dilukis: {v}")
        await pg.evaluate("()=>{UI.awLg=6;UI.view='awards';render()}"); ok("Anugerah" in await pg.inner_text("main"), "Anugerah tahan walaupun tab tak sah")
        ok(not errs and not await pg.evaluate("ERRLOG.length"), f"tiada ralat {errs[:2]}")
        await b.close()
asyncio.run(main()); print("\nJUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
