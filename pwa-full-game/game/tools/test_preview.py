"""Ujian pratonton 3.0. Jalankan selepas: python3 tools/build_preview.py"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "dist/pratonton/pengurus-kampung-3.0-pratonton.html")
fails = []
def ok(c, m, x=""):
    print(("LULUS " if c else "GAGAL ") + m, x if not c else "")
    if not c: fails.append(m)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 420, "height": 860}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await pg.goto(URL + "?seed=21"); await pg.wait_for_timeout(4500)
        ok("3.0 Pratonton" in await pg.evaluate("document.body.innerText"), "label dan kad pratonton di skrin mula")
        ok("Dalam pembangunan" in await pg.evaluate("document.body.innerText"), "kad dalam pembangunan")
        await pg.evaluate("()=>{ACT.newfromtitle()}"); await pg.wait_for_timeout(500)
        ok("Dalam pembangunan" in await pg.evaluate("document.body.innerText"), "kad juga di skrin kerjaya baharu")
        await pg.evaluate("()=>{ACT.cstab(5);document.getElementById('mgr').value='Z';ACT.selclub(S.lg[5][3]);ACT.startgame()}"); await pg.wait_for_timeout(500)
        ok(await pg.evaluate("S.w6===1&&S.clubs[S.user].tier===5"), "dunia 120, mula Liga Kampung")
        # storan berasingan
        raw = await pg.evaluate("()=>{const a=[];for(let i=0;i<Storage.prototype.constructor.length+0;i++);return Object.keys(localStorage)}")
        ok(len(raw) > 0 and all(k.startswith("PRE.") for k in raw), "kunci storan beraspek PRE. sahaja", raw[:4])
        ok(await pg.evaluate("storageKB()") >= 0, "storageKB jalan")
        await pg.evaluate("()=>{document.getElementById('pvt').click()}")
        await pg.evaluate("()=>{document.querySelector('[data-pv=s1]').click()}"); await pg.wait_for_timeout(500)
        ok(await pg.evaluate("S.over===true"), "lompat 1 musim berhenti di penghujung musim", await pg.evaluate("document.getElementById('pvm').textContent"))
        await pg.evaluate("()=>{document.querySelector('[data-pv=o]').click()}"); await pg.wait_for_timeout(300)
        ok(await pg.evaluate("S.job.offers.length>0&&UI.view==='jobs'"), "tawaran Liga Super ditambah", await pg.evaluate("document.getElementById('pvm').textContent"))
        ok(await pg.evaluate("S.job.offers.some(o=>{const c=S.clubs[o.cid];return c&&c.tier===1})"), "tawaran daripada kelab Liga Super", await pg.evaluate("JSON.stringify(S.job.offers).slice(0,160)"))
        s_before = await pg.evaluate("S.season")
        await pg.evaluate("()=>{document.querySelector('[data-pv=s1]').click()}"); await pg.wait_for_timeout(500)
        ok(await pg.evaluate("S.season")>s_before, "klik kedua lompat ke musim berikutnya", await pg.evaluate("document.getElementById('pvm').textContent"))
        ok(await pg.evaluate("document.getElementById('pvm').textContent.includes('Selesai')"), "mesej lompat dipaparkan")
        ok(not await pg.evaluate("JSON.stringify(S).includes('NaN')"), "tiada NaN dalam keadaan")
        ok(not errs, "tiada pageerror", errs)
        await b.close()
    print("JUMLAH GAGAL:", len(fails))
asyncio.run(main())
