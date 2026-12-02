#!/usr/bin/env python3
"""Bina PWA admin berasingan (tapak Netlify sendiri) ke /home/claude/pkadmin. Guna tools/admin.html sebagai asas."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent
O = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/claude/pkadmin")
(O / "public/icons").mkdir(parents=True, exist_ok=True)
PROD = "https://pengurus-kampung-full-game.netlify.app"
base = Image.open(R / "public/icons/icon-512.png").convert("RGB")
def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if Path(f).exists(): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
def icon(size, pad=0.0):
    im = base.resize((size, size), Image.LANCZOS); d = ImageDraw.Draw(im)
    h = int(size * 0.26); y = size - h - int(size * pad)
    d.rectangle([0, y, size, size - int(size * pad)], fill=(176, 36, 56)); f = font(int(h * 0.62))
    t = "ADMIN"; w = d.textlength(t, font=f); d.text(((size - w) / 2, y + h * 0.16), t, font=f, fill="white")
    if pad:
        c = Image.new("RGB", (size, size), (10, 22, 48)); inner = int(size * (1 - 2 * pad)); c.paste(im.resize((inner, inner), Image.LANCZOS), ((size - inner) // 2,) * 2); return c
    return im
icon(192).save(O / "public/icons/icon-192.png", optimize=True); icon(512).save(O / "public/icons/icon-512.png", optimize=True)
icon(512, 0.12).save(O / "public/icons/icon-maskable-512.png", optimize=True); icon(180).save(O / "public/icons/apple-touch-icon.png", optimize=True)
html = (R / "tools/admin.html").read_text(encoding="utf-8")
# logo PK tanpa latar (kunci kecerahan) untuk kad kongsi
lg = Image.open(R / "public/icons/icon-512.png").convert("RGB"); px = lg.load(); rgba = Image.new("RGBA", lg.size)
for yy in range(lg.size[1]):
    for xx in range(lg.size[0]):
        r_, g_, b_ = px[xx, yy]; lum = max(r_, g_, b_); a_ = max(0, min(255, int((lum - 70) * 255 / 90))); rgba.putpixel((xx, yy), (r_, g_, b_, a_))
rgba.save(O / "public/logo-pk.png", optimize=True)
# fon Saira Condensed dan Source Sans 3 diambil daripada sumber game (sudah terbenam, lesen OFL)
import re
_src = (R / "src/index.src.html").read_text(encoding="utf-8")
_ff = [m.group(0) for m in re.finditer(r"@font-face\{font-family:'(Saira Condensed|Source Sans 3)';[^}]*?font-weight:(?:600|700|800)[^}]*?\}", _src)]
assert len(_ff) >= 4, len(_ff)
html = html.replace("/*FONTS*/", "\n".join(_ff), 1)
assert html.count('<meta name="robots"') == 1
html = html.replace('<meta name="robots" content="noindex,nofollow">', '<meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#0a1630"><link rel="manifest" href="manifest.webmanifest">'
    '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="PK Admin">')
html = html.replace("<title>Admin</title>", "<title>PK Admin</title>")
html = html.replace("})();\n</script></body></html>", "if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});\n})();\n</script></body></html>")
assert "register('sw.js')" in html
(O / "public/index.html").write_text(html, encoding="utf-8")
# SW: lulus terus ke rangkaian. Tiada cache supaya data admin sentiasa segar; wujud hanya supaya pelayar tawar pemasangan.
(O / "public/sw.js").write_text("self.addEventListener('install',()=>self.skipWaiting());self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));\nself.addEventListener('fetch',()=>{});\n")
(O / "public/manifest.webmanifest").write_text(json.dumps({"name": "PK Admin", "short_name": "PK Admin", "lang": "ms", "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#0a1630", "theme_color": "#0a1630", "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=1))
(O / "netlify.toml").write_text(f'''[build]
  publish = "public"

# Panggilan API admin dihantar ke tapak utama (sama asal bagi pelayar, tiada CORS).
[[redirects]]
  from = "/api/admin"
  to = "{PROD}/api/admin"
  status = 200
  force = true

[[headers]]
  for = "/*"
  [headers.values]
    Cache-Control = "no-store"
    X-Robots-Tag = "noindex, nofollow"
''')
print("siap ->", O)
