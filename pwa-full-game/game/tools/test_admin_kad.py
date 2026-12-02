"""Ujian kad kongsi statistik admin. Jalankan: python3 -I tools/test_admin_kad.py (selepas build_admin.py ke /home/claude/pkadmin)"""
import json, http.server, socketserver, threading, functools, base64
from playwright.sync_api import sync_playwright
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory="/home/claude/pkadmin/public");h.log_message=lambda *a,**k:None
socketserver.TCPServer.allow_reuse_address=True
threading.Thread(target=socketserver.TCPServer(("127.0.0.1",18833),h).serve_forever,daemon=True).start()
ST={"seasons":12,"m":468,"w":200,"d":90,"l":178,"gf":700,"ga":640,"min":42300,"up":3,"dn":2,"ch":1,"cup":4,"via":{"pwa":30,"zip":5},
 "byState":{"Selangor":{"seasons":5},"Perlis":{"seasons":4},"Negeri Sembilan":{"seasons":3}},"days":{"2026-11-22":{"open":7,"seasons":3},"2026-11-23":{"open":11,"seasons":4}},"maxOpen":{"n":11,"day":"2026-11-23"},"first":"2026-11-22","licenses":40,"today":"2026-11-23"}
EMPTY={"v":1,"seasons":0,"m":0,"w":0,"d":0,"l":0,"gf":0,"ga":0,"min":0,"up":0,"dn":0,"ch":0,"cup":0,"via":{"pwa":0,"zip":0},"byState":{},"days":{"2026-11-23":{"open":1,"seasons":0}},"maxOpen":{"n":1,"day":"2026-11-23"},"first":"2026-11-23","licenses":54,"today":"2026-11-23"}
cur={"d":ST}
__file__="x"
def api(route):
    b=json.loads(route.request.post_data or "{}");a=b.get("action")
    o={"free":46,"sent":[]} if a=="stock" else cur["d"] if a=="stats" else {}
    route.fulfill(status=200,content_type="application/json",body=json.dumps(o))
with sync_playwright() as p:
    br=p.chromium.launch(args=["--no-sandbox"]);ctx=br.new_context(viewport={"width":412,"height":900},accept_downloads=True);ctx.route("**/api/admin",api)
    pg=ctx.new_page();errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://127.0.0.1:18833/");pg.fill("#tok","tok");pg.click("#go");pg.wait_for_timeout(500);pg.click("[data-t=stat]");pg.wait_for_timeout(1500)
    def grab(name):
        d=pg.evaluate("document.querySelector('#v-stat canvas').toDataURL('image/png')");open(f"/tmp/{name}.png","wb").write(base64.b64decode(d.split(",")[1]))
    grab("kad-sebenar")
    pg.click("#cardsample");pg.wait_for_timeout(800);grab("kad-contoh")
    with pg.expect_download() as dl: pg.click("#cardpng")
    d=dl.value;d.save_as("/tmp/dl.png");print("fail muat turun:",d.suggested_filename)
    from PIL import Image
    im=Image.open("/tmp/dl.png");print("PNG saiz",im.size)
    pg.click("#cardsample");cur["d"]=EMPTY;pg.click("[data-t=claim]");pg.click("[data-t=stat]");pg.wait_for_timeout(600);grab("kad-kosong")
    pg.screenshot(path="/tmp/kad-halaman.png",full_page=True)
    fails=[]
    def ok(c,m):
        print(("LULUS " if c else "GAGAL ")+m)
        if not c: fails.append(m)
    ok(d.suggested_filename.startswith("pengurus-kampung-statistik-contoh-") and d.suggested_filename.endswith(".png"),"nama fail PNG contoh ada 'contoh'")
    ok(im.size==(1080,1350),"PNG 1080x1350")
    ok(pg.evaluate("document.getElementById('cardsample').textContent")=="Data contoh","butang kembali ke data sebenar")
    ok(not errs,"tiada ralat JS")
    px=Image.open("/tmp/kad-kosong.png").convert("RGB");ok(px.getpixel((5,5))==(79,140,255),"jalur biru atas (kad kosong dilukis)")
    print("KESIMPULAN:","SEMUA LULUS" if not fails else fails)
