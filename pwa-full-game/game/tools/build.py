#!/usr/bin/env python3
"""Bina PWA: src/index.src.html (2.11.1, tak diubah) -> public/. Jalankan: python3 tools/build.py"""
import base64, hashlib, io, json, re, sys
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
SRC = (R / "src/index.src.html").read_text(encoding="utf-8")
# 2.11.1 asal: d13748f2...7642. arkib/patch_2112.py (2.11.2), arkib/patch_212a/b/c (2.12), arkib/patch_213a/b/c (2.13), patch_30a (3.0, Jalan ke Asia), patch_30b (3.0, Great Escape), patch_30c (3.0, Anak Tempatan), patch_30d (pembaikan pra-perjanjian tersangkut), patch_30e (biar dia pergi) mengubah sumber. 2.13.2 (patch_2132) digabung dari main. patch_30t (3.0, simpanan awan klien). patch_30u (3.0, jaga save lama). patch_30v (3.0, panduan simpan). patch_30w (awan -> server). patch_30x (3.0, enjin multipemain dua pihak). patch_30y (ulasan perubahan taktik). patch_30z (sambungan multipemain).
SRC_SHA = "ef3f26b331d10558a1dc7b8414fc3a5f3d01312f60e1faa47c67b81e344b5eb2"  # +30za +30zb +30zc +30zd +30ze +30zf +30zg +30zh +30zi +30zj
import os
assert os.environ.get("PK_DEV") or hashlib.sha256(SRC.encode()).hexdigest() == SRC_SHA, "index.src.html bukan versi yang diaudit"
GAME = re.search(r"const VERSION='([^']+)';const BUILD='([^']+)'", SRC)
GAME_V, GAME_B = GAME.group(1), GAME.group(2)

def sub1(s, old, new):
    assert s.count(old) == 1, f"mesti 1 padanan: {old[:60]!r} ({s.count(old)})"
    return s.replace(old, new)

# 1. ikon daripada favicon 192px sedia ada
fav = re.search(r'<link rel="icon" href="data:image/png;base64,([^"]+)"', SRC).group(1)
im = Image.open(io.BytesIO(base64.b64decode(fav))).convert("RGBA")
BG = (10, 22, 48, 255)  # #0a1630
def flat(size, pad=0.0):
    c = Image.new("RGBA", (size, size), BG)
    inner = int(size * (1 - 2 * pad))
    c.paste(im.resize((inner, inner), Image.LANCZOS), ((size - inner) // 2,) * 2, im.resize((inner, inner), Image.LANCZOS))
    return c.convert("RGB")
icons = {"icon-192.png": flat(192), "icon-512.png": flat(512),
         "icon-maskable-512.png": flat(512, 0.12), "apple-touch-icon.png": flat(180, 0.06)}
for n, i in icons.items():
    i.save(R / "public/icons" / n, optimize=True)

# 2. suntikan ke index.html (game tak disentuh kecuali sandaran import)
GAME_URL = "https://pengurus-kampung-full-game.netlify.app"
def gate(mode, api): return (R / "tools/pwa-gate.html").read_text(encoding="utf-8").replace("__MODE__", mode).replace("__API__", api)
GATE = (R / "tools/pwa-ga.html").read_text(encoding="utf-8").replace("__GAME_V__", GAME_V) + gate("pwa", "")
HEAD = (GATE + '<link rel="manifest" href="manifest.webmanifest">'
        '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">'
        '<meta name="apple-mobile-web-app-capable" content="yes">'
        '<meta name="mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-title" content="Pengurus Kampung">')
def stats(api, via): return (R / "tools/pwa-stats.html").read_text(encoding="utf-8").replace("__SAPI__", api).replace("__PRIV__", GAME_URL + "/readme/#privasi").replace("__SVIA__", via)
BODY = (R / "tools/pwa-client.html").read_text(encoding="utf-8") + stats("", "pwa")
def assemble(head, body):
    html = sub1(SRC, '<meta name="theme-color" content="#0a1630">', '<meta name="theme-color" content="#0a1630">' + head)
    i = html.rindex("</body>")
    assert html[i:].strip() == "</body>\n</html>" or html[i:].startswith("</body>"), "hujung fail tak dijangka"
    html = html[:i] + body + html[i:]

    # pintu kunci: game guna window.PK_GATE (stub dalam sumber); PWA letak versi sebenar
    html = sub1(html, "window.PK_GATE=function(go){go()};", "window.PK_GATE=window.PK_GATE_PWA||function(go){go()};")

    # sandaran automatik sebelum import (satu slot, ditimpa import seterusnya)
    html = sub1(html,
      "function importText(t){const r=parseSave(t);\n  if(!r.s){UI.saveMsg={ok:false,msg:r.err||'Kod atau fail simpanan tidak sah.'};render();return}\n",
      "function importText(t){const r=parseSave(t);\n  if(!r.s){UI.saveMsg={ok:false,msg:r.err||'Kod atau fail simpanan tidak sah.'};render();return}\n"
      "  try{saveFlush();const a=localStorage.getItem(skey('auto'));if(a)localStorage.setItem('pk3-backup-preimport',a)}catch(e){}\n")
    # butang pulihkan sandaran
    html = sub1(html,
      '<div class="row"><button class="btn sm" data-act="imppaste">Import kod</button></div></div>`}',
      '<div class="row"><button class="btn sm" data-act="imppaste">Import kod</button>${localStorage.getItem(\'pk3-backup-preimport\')?\'<button class="btn sm" data-act="restorepre">Pulihkan simpanan sebelum import</button>\':\'\'}</div></div>`}')
    html = sub1(html, "  imppaste:()=>{const t=val('impcode');importText(t)},",
      "  imppaste:()=>{const t=val('impcode');importText(t)},\n"
      "  restorepre:()=>{let s=null;try{s=unpack(localStorage.getItem('pk3-backup-preimport'))}catch(e){}if(!s){alertMsg('Sandaran tidak dapat dibaca.');return}"
      "try{loadState(s)}catch(e){logErr((e&&e.message)||e,'restorepre');alertMsg('Sandaran gagal dimuatkan.');return}save();UI.saveMsg={ok:true,msg:'Simpanan sebelum import dipulihkan.'};render()},")
    return html

html = assemble(HEAD, BODY)

# 3. service worker + version.json, dicap dengan cap kandungan
stamp = hashlib.sha256((html + (R / "tools/sw.tpl.js").read_text()).encode()).hexdigest()[:12]
(R / "public/index.html").write_text(html.replace("__PWA_BUILD__", stamp), encoding="utf-8")
(R / "public/sw.js").write_text((R / "tools/sw.tpl.js").read_text().replace("__PWA_BUILD__", stamp), encoding="utf-8")
(R / "public/version.json").write_text(json.dumps({"game": GAME_V, "gameBuild": GAME_B, "pwa": stamp}), encoding="utf-8")
(R / "public/manifest.webmanifest").write_text(json.dumps({
    "name": "Pengurus Kampung", "short_name": "Pengurus Kampung",
    "description": "Game pengurusan bola sepak teks kelab daerah Malaysia.",
    "lang": "ms", "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#0a1630", "theme_color": "#0a1630",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
    indent=1), encoding="utf-8")
(R / "public/_headers").write_text(
    "/index.html\n  Cache-Control: no-cache\n/\n  Cache-Control: no-cache\n/sw.js\n  Cache-Control: no-cache\n"
    "/version.json\n  Cache-Control: no-store\n/manifest.webmanifest\n  Cache-Control: no-cache\n"
    "/readme/*\n  Cache-Control: no-cache\n  X-Robots-Tag: noindex\n"
    "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()\n")
(R / "public/readme").mkdir(exist_ok=True)
(R / "public/readme/index.html").write_text((R / "tools/readme.html").read_text(encoding="utf-8"), encoding="utf-8")

# 5. zip itch: game sama, pintu kunci mod zip, tiada GA, tiada service worker, tiada manifest
import zipfile
zhtml = assemble(gate("zip", GAME_URL), stats(GAME_URL, "zip"))
# 2.13.1: notis di skrin mula (skrin title dan skrin pilih kelab), HANYA dalam zip (zip ialah versi terakhir di itch.io; kemas kini hanya di Netlify)
zhtml = sub1(zhtml, "function renderTitle(){",
  "function zipNote(){return UI.zipNoteOff?'':`<div class=\"banner\"><b>Zip ini versi terakhir di itch.io.</b> Semua kemas kini hanya di Netlify.<div class=\"row\" style=\"margin-top:8px\"><a class=\"btn sm primary\" href=\"https://pengurus-kampung-full-game.netlify.app/\" target=\"_blank\" rel=\"noopener\">Buka versi Netlify</a><button class=\"btn sm\" data-act=\"zipnote\">Tutup</button></div></div>`}\nfunction renderTitle(){")
zhtml = sub1(zhtml, "Sambung kerjaya kau atau mulakan yang baharu.</p></div>", "Sambung kerjaya kau atau mulakan yang baharu.</p></div>${zipNote()}")
zhtml = sub1(zhtml, "fmtDate(S.tl.find(e=>e.c&&e.c[0]==='L').d,'long')}.</p></div>", "fmtDate(S.tl.find(e=>e.c&&e.c[0]==='L').d,'long')}.</p></div>${zipNote()}")
zhtml = sub1(zhtml, "  newfromtitle:()=>{", "  zipnote:()=>{UI.zipNoteOff=1;render()},newfromtitle:()=>{")
assert "zipnote" in zhtml and "zipnote" not in html
assert "googletagmanager" not in zhtml and "serviceWorker.register" not in zhtml and "__MODE__" not in zhtml and "__API__" not in zhtml
D = R / "dist/itch"; D.mkdir(parents=True, exist_ok=True)
(D / "index.html").write_text(zhtml, encoding="utf-8")
ZIPN = "pengurus-kampung-" + GAME_V.replace("Versi ", "") + "-itch.zip"
with zipfile.ZipFile(R / "dist" / ZIPN, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for name, data in [("index.html", zhtml.encode()), ("BACA-DULU.txt", (R / "../itch/BACA-DULU.txt").resolve().read_bytes())]:
        zi = zipfile.ZipInfo(name, (2026, 11, 23, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = 0o644 << 16
        z.writestr(zi, data)
print("siap", GAME_V, GAME_B, "pwa", stamp, "zip", ZIPN)
