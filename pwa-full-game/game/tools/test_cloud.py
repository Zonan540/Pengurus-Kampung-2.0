"""3.0 simpanan awan: dua peranti, server sebenar (cloudAction) tempatan. Jalankan: python3 tools/build.py && python3 tools/test_cloud.py"""
import asyncio, json, subprocess, urllib.request
from pathlib import Path
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parent.parent; URL = "http://127.0.0.1:18790/"; KEY = "PK-ABCD-EFGH-JKLM-NPQR"
fails = []
def ok(c, m):
    print(("LULUS " if c else "GAGAL ") + m)
    if not c: fails.append(m)
def ctl(**b):
    return json.load(urllib.request.urlopen(urllib.request.Request(URL + "__t", data=json.dumps(b).encode(), method="POST")))

async def device(browser, name, did, activate=True):
    ctx = await browser.new_context(viewport={"width": 420, "height": 900}, service_workers="block")
    await ctx.route("**/googletagmanager.com/**", lambda r: r.abort())
    pg = await ctx.new_page(); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e)))
    await pg.goto(URL + "?seed=7")
    if activate:
        await pg.evaluate("""async([k,d])=>{const r=await (await fetch('/api/activate',{method:'POST',body:JSON.stringify({key:k,deviceId:d})})).json();
          localStorage.setItem('pk-did',d);localStorage.setItem('pk-lic',JSON.stringify({key:k,token:r.token,ok:Date.now()}))}""", [KEY, did])
        await pg.goto(URL + "?seed=7")
    await pg.wait_for_timeout(2500); await pg.evaluate("()=>{const g=document.getElementById('pkgate');if(g)g.remove()}")
    return ctx, pg
async def idle(pg):
    await pg.wait_for_timeout(250)
    await pg.wait_for_function("!CL.busy", timeout=20000); await pg.wait_for_timeout(150)
async def act(pg, name, arg=None):
    await pg.evaluate("([n,a])=>ACT[n](a)", [name, arg]); await idle(pg)
async def panel(pg):
    return await pg.evaluate("()=>{const e=document.getElementById('cloudpanel');return e?e.textContent:''}")
async def newcareer(pg, mgr):
    await pg.evaluate("""(m)=>{ACT.newfromtitle();const id=Object.keys(S.clubs).find(k=>S.clubs[k].tier==3);ACT.selclub(id);document.getElementById('mgr').value=m;ACT.startgame();closeModal();ACT.nav('saves');saveFlush()}""", mgr)
    await idle(pg)
async def mgr(pg): return await pg.evaluate("S&&S.manager")

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        _, nolic = await device(b, "tanpa key", "x", activate=False)
        ok(not await nolic.evaluate("clAvail()"), "tanpa key: panel tidak wujud")
        ctxA, A = await device(b, "telefon", "device-telefon-000001")
        ok("Simpanan Server" in await panel(A) and "Aktifkan" in await panel(A), "skrin tajuk: panel dengan butang Aktifkan")
        await newcareer(A, "Telefon")
        ok(ctl()["keys"] == [], "sebelum aktif: tiada apa dihantar ke server")
        ok("termasuk nama pengurus" in await panel(A), "teks persetujuan dipapar")
        await act(A, "clon"); ok("Tiada save game di server" in await panel(A), "aktif: awan masih kosong")
        # 1. naik dari telefon
        await act(A, "clup"); ok("Berjaya disimpan ke server" in await panel(A), "1. muat naik dari telefon")
        await act(A, "clup"); ok("Tunggu seminit dan cuba lagi." in await panel(A), "had kadar: mesej tunggu seminit")
        # 2. tarik di PC
        ctxB, B = await device(b, "pc", "device-komputer-00002")
        await act(B, "clon"); ok("Di server sekarang" in await panel(B), "PC nampak simpanan di server dari skrin tajuk")
        await act(B, "clget"); ok(await mgr(B) == "Telefon", "2. PC tarik kerjaya telefon")
        ok("dimuatkan" in await panel(B), "mesej berjaya ambil")
        # 3. konflik dua peranti
        ctl(add=61000); await B.evaluate("S.manager='DiPC';save();saveFlush()"); await act(B, "clup")
        ok("Berjaya" in await panel(B), "PC muat naik versi baharu tanpa konflik palsu")
        ctl(add=61000); await A.evaluate("S.manager='DiTelefon';ACT.nav('saves');save();saveFlush()"); await act(A, "clup")
        ok("Dua save game tak sama" in await panel(A), "3. telefon nampak konflik, tiada timpa senyap")
        await act(A, "clget"); ok(await mgr(A) == "DiPC", "pilih server: versi PC dimuatkan")
        await act(A, "clrestore"); ok(await mgr(A) == "DiTelefon", "sandaran peranti boleh dipulihkan")
        ctl(add=61000); await B.evaluate("S.manager='DiPC2';save();saveFlush()"); await act(B, "clup")
        ctl(add=61000); await act(A, "clup"); ok("Dua save game tak sama" in await panel(A), "konflik kedua dikesan")
        await act(A, "clforce"); ok("Berjaya" in await panel(A), "pilih peranti ini: ganti isi server")
        await act(A, "clvers"); ok("Ambil" in await panel(A), "versi lama disenaraikan")
        # notis: server lebih baharu daripada peranti ini
        peek = "async()=>{CL_PEEK=0;CL.seen=null;ACT.nav('home');await clPeek();return !!document.getElementById('clnewcard')}"
        ok(not await A.evaluate(peek), "notis: tiada bila peranti sudah sama dengan server")
        before = await mgr(B)
        ok(await B.evaluate(peek), "notis: keluar bila server lebih baharu")
        ok(await mgr(B) == before, "notis: tiada muat turun automatik")
        await B.locator("#clnewcard").screenshot(path="/tmp/cloud-notis.png")
        await B.evaluate("ACT.clseen()"); ok(await B.evaluate("!document.getElementById('clnewcard')"), "notis: butang Nanti menutup kad")
        await A.evaluate("ACT.nav('saves')"); await B.evaluate("ACT.nav('saves')")
        # kerjaya baharu tak menimpa senyap
        ctl(add=61000); await newcareer(B, "KerjayaBaharu"); await act(B, "clup")
        ok("Dua save game tak sama" in await panel(B), "kerjaya baharu: ditanya sebelum timpa")
        # muat naik automatik: hidden dan hujung musim
        ctl(add=61000); await A.evaluate("S.manager='AutoHidden';save();saveFlush()")
        await A.evaluate("()=>{Object.defineProperty(document,'visibilityState',{value:'hidden',configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"); await idle(A)
        ok(await A.evaluate("clGet().dirty===false"), "auto: muat naik bila game disembunyikan")
        await A.evaluate("()=>{delete document.visibilityState}")
        ctl(add=61000); await A.evaluate("()=>{clSet({mark:null});S.over=true;save();saveFlush()}"); await A.wait_for_timeout(500); await idle(A)
        ok(await A.evaluate("clGet().dirty===false&&clGet().mark.endsWith(':1')"), "auto: muat naik pada penghujung musim")
        await A.evaluate("()=>{S.over=false;save();saveFlush()}")
        # 5. tanpa internet
        ctl(add=61000); await ctxA.set_offline(True)
        await A.evaluate("clUpload(false)"); await idle(A)
        ok(await A.evaluate("!CL.msg||CL.msg.ok") and await A.evaluate("clGet().dirty"), "5. auto gagal senyap, kekal dirty")
        await act(A, "clup"); ok("Tiada sambungan internet. Save game anda di peranti selamat." in await panel(A), "5. manual tanpa internet: mesej betul")
        ok(await A.evaluate("()=>{S.manager='MainOffline';save();saveFlush();return unpack(localStorage.getItem('pk3-slot-auto')).manager==='MainOffline'}"), "5. game dan autosave jalan tanpa internet")
        await ctxA.set_offline(False)
        ctl(fail=True); await act(A, "clup"); ok("Server tidak dapat dihubungi." in await panel(A), "server rosak: mesej betul"); ctl(fail=False)
        # 4. padam
        await act(A, "clask", "del"); ok("Sahkan padam" in await panel(A), "padam perlu pengesahan")
        await act(A, "cldel"); ok(ctl()["keys"] == [], "4. data awan dipadam semua")
        ok(await mgr(A) == "MainOffline" and not await A.evaluate("clGet().on"), "simpanan peranti kekal, awan dimatikan")
        await act(B, "clup"); ok("Data server sudah dipadam" in await panel(B) or "Dua save" in await panel(B), "peranti lain ditanya sebelum muat naik semula")
        ok(ctl()["keys"] == [], "peranti lain tak muat naik semula sendiri")
        ok(await B.evaluate("document.documentElement.scrollWidth<=window.innerWidth+1"), "tiada skrol ke tepi (420px)")
        await B.locator("#cloudpanel").screenshot(path="/tmp/cloud-b.png")
        await act(A, "clon"); await act(A, "clup"); await A.locator("#cloudpanel").screenshot(path="/tmp/cloud-a.png")
        # key salah
        await A.evaluate("()=>{localStorage.setItem('pk-lic',JSON.stringify({key:'PK-AAAA-AAAA-AAAA-AAAA',token:'t',ok:Date.now()}))}")
        await act(A, "clcheck"); ok("Key ini tidak boleh guna simpanan server." in await panel(A), "key tak sah: mesej betul")
        for pg in (A, B): ok(not pg.errs, f"tiada pageerror {pg.errs[:2]}")
        await b.close()

srv = subprocess.Popen(["node", "--experimental-strip-types", str(R / "tools/cloud_server.mts")], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
try:
    srv.stdout.readline(); asyncio.run(main())
finally:
    srv.kill()
print("JUMLAH GAGAL:", len(fails)); raise SystemExit(1 if fails else 0)
