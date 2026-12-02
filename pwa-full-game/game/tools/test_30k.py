"""3.0 cabaran dalam dunia 120 kelab: syarat menang/kalah dan teks ikut dunia. Jalankan: PK_DEV=1 python3 tools/build.py && python3 tools/test_30k.py"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
URL = "file://" + str(Path(__file__).resolve().parent.parent / "public/index.html")
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
START = """(k)=>{ACT.newfromtitle();document.getElementById('mgr').value='Zonan';window.sackUser=function(){};UI.chal=k;const id=S.lg[3].filter(i=>k!=='local'||locOK(S.clubs[i].state))[0];ACT.selclub(id);ACT.startgame();return S.user}"""
async def world(b, extra, w6):
    pg = await b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:150]))
    await pg.goto(URL + "?seed=4" + extra); await pg.wait_for_timeout(900)
    tag = "W6 " if w6 else "W3 "
    # Jalan ke Asia
    await pg.evaluate(START, "asia")
    ok(await pg.evaluate("S.chal&&S.chal.k==='asia'&&S.clubs[S.user].tier===3"), tag + "asia: bermula tahap 3 (" + ("Liga Negeri" if w6 else "Liga Kampung") + ")")
    txt = await pg.evaluate("S.inbox.map(m=>m.t+' '+m.b).join(' ')")
    ok(("Liga Negeri" in txt and "Liga Super" in txt) if w6 else ("Liga Kampung" in txt and "Liga Kebangsaan" in txt), tag + "asia: teks inbox ikut dunia")
    await pg.evaluate("()=>{const C=S.chal;chalSeasonEnd({asia:{acl:[C.cid]},user:{pos:1,l:1}})}")
    ok(await pg.evaluate("S.chal.st==='won'"), tag + "asia: menang bila cid dalam acl")
    # Anak Tempatan
    await pg.evaluate(START, "local")
    ok(await pg.evaluate("S.chal&&S.chal.k==='local'"), tag + "local: bermula")
    top = 2 if w6 else 1
    if w6:
        for l, pos, want in [(3, 1, 0), (2, 1, 0), (1, 5, 1), (1, 19, 0), (1, 18, 1)]:
            await pg.evaluate("()=>chalSeasonEnd({user:{pos:%d,l:%d}})" % (pos, l))
            ok(await pg.evaluate("S.chal.st==='on'&&(S.chal.sup||0)===%d" % want), tag + f"local: liga {l} tempat {pos} -> kiraan Super {want}")
        await pg.evaluate("()=>chalSeasonEnd({user:{pos:3,l:1}})")
        ok(await pg.evaluate("S.chal.st==='won'&&S.chal.end.sup===2"), tag + "local: 2 musim berturut-turut di Liga Super menang")
        ok(await pg.evaluate("S.inbox.some(m=>/bertahan 2 musim/i.test(m.b))"), tag + "local: teks menang ikut dunia")
    else:
        await pg.evaluate("()=>chalSeasonEnd({user:{pos:1,l:%d}})" % (top + 1))
        ok(await pg.evaluate("S.chal.st==='on'"), tag + "local: juara liga bawah belum menang")
        await pg.evaluate("()=>chalSeasonEnd({user:{pos:1,l:%d}})" % top)
        ok(await pg.evaluate("S.chal.st==='won'"), tag + "local: juara Liga Kebangsaan menang")
    ok(await pg.evaluate("locCount('Brunei')===0&&!locOK('Brunei')"), tag + "local: Brunei tak boleh dipilih")
    # Great Escape (guna pembantu)
    ok(await pg.evaluate("escSafe()") == (18 if w6 else 17), tag + "escape: kedudukan selamat")
    await pg.evaluate("()=>{ACT.newfromtitle();document.getElementById('mgr').value='Z';UI.chal='escape';escapeRun('Z',35,'4-4-2')}")
    ok(await pg.evaluate("S.chal&&S.chal.k==='escape'&&S.clubs[S.user].tier===1"), tag + "escape: kelab tahap 1")
    await pg.evaluate("()=>{window.sackUser=function(){};const C=S.chal;chalSeasonEnd({user:{pos:escSafe()+1,l:1}})}")
    ok(await pg.evaluate("S.chal.st==='lost'"), tag + "escape: satu tempat di bawah selamat gagal")
    await pg.evaluate("()=>{S.chal.st='on';chalSeasonEnd({user:{pos:escSafe(),l:1}})}")
    ok(await pg.evaluate("S.chal.st==='won'"), tag + "escape: tempat selamat menang")
    ok(not errs if False else not errs, tag + f"tiada pageerror {errs}")
    await pg.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        await world(b, "", True); await world(b, "&world=3", False)
    print("JUMLAH GAGAL:", len(fails))
asyncio.run(main())
