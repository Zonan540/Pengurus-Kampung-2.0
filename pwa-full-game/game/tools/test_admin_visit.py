"""Ujian tab Statistik admin: Kunci (dijana/terjual/diaktifkan) dan lawatan landing. Jalankan selepas build_admin.py ke /home/claude/pkadmin: python3 -I tools/test_admin_visit.py"""
import json, http.server, socketserver, threading, functools
from playwright.sync_api import sync_playwright
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory="/home/claude/pkadmin/public");h.log_message=lambda *a,**k:None
socketserver.TCPServer.allow_reuse_address=True
threading.Thread(target=socketserver.TCPServer(("127.0.0.1",18834),h).serve_forever,daemon=True).start()
BASE={"seasons":0,"m":0,"w":0,"d":0,"l":0,"gf":0,"ga":0,"min":0,"up":0,"dn":0,"ch":0,"cup":0,"via":{"pwa":0,"zip":0},"byState":{},"days":{},"maxOpen":{"n":0,"day":""},"first":"2026-11-22","today":"2026-11-26"}
FULL=dict(BASE,licenses=18,licensesAll=74,sold={"total":30,"stripe":7,"wa":21,"itch":2,"days":{"2026-11-25":3,"2026-11-26":1}},
  visits={"v":1,"first":"2026-11-26","days":{"2026-11-25":{"tiktok":{"v":40,"b":5},"kad":{"v":6,"b":1}},"2026-11-26":{"tiktok":{"v":22,"b":2},"terus":{"v":3,"b":0}}}})
NODATA=dict(BASE,licenses=0,licensesAll=0,sold={"total":0,"stripe":0,"wa":0,"itch":0,"days":{}},visits={"v":1,"first":"2026-11-26","days":{}})
cur={"d":FULL}
def api(route):
    a=json.loads(route.request.post_data or "{}").get("action")
    o={"free":46,"sent":[]} if a=="stock" else cur["d"] if a=="stats" else {"counted":0,"rows":[]} if a=="activated" else {}
    route.fulfill(status=200,content_type="application/json",body=json.dumps(o))
fails=[]
def ok(c,m):
    print(("LULUS " if c else "GAGAL ")+m)
    if not c: fails.append(m)
with sync_playwright() as p:
    br=p.chromium.launch(args=["--no-sandbox"]);ctx=br.new_context(viewport={"width":412,"height":900});ctx.route("**/api/admin",api)
    pg=ctx.new_page();errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://127.0.0.1:18834/");pg.fill("#tok","tok");pg.click("#go");pg.wait_for_timeout(500);pg.click("[data-t=stat]");pg.wait_for_timeout(1200)
    t=pg.inner_text("#v-stat")
    ok("Dikongsi: 74" in t and "Terjual: 30" in t and "Stripe 7" in t and "WhatsApp/TikTok 21" in t and "itch 2" in t and "Diaktifkan: 18" in t,"kotak Kunci: dikongsi 74, terjual 30, diaktifkan 18")
    ok("Jumlah: 71 lawatan, 8 klik Beli, 4 terjual" in t,"jumlah 14 hari betul (40+6+22+3 lawatan, 5+1+2 klik, 3+1 jual)")
    ok("tiktok" in t and "kad" in t and "terus" in t,"jadual ikut sumber")
    ok("Kunci: dikongsi 74, terjual 30, diaktifkan 18" in t,"ringkasan salin ada tiga angka")
    pg.screenshot(path="/tmp/admin-visit.png",full_page=True)
    cur["d"]=NODATA;pg.click("[data-t=claim]");pg.click("[data-t=stat]");pg.wait_for_timeout(800)
    ok("Belum ada data lawatan" in pg.inner_text("#v-stat"),"keadaan tiada data lawatan")
    ok(not errs,"tiada ralat JS: "+str(errs))
print("KESIMPULAN:","SEMUA LULUS" if not fails else fails)
