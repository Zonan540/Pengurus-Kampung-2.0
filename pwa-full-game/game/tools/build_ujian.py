#!/usr/bin/env python3
"""Salinan untuk TAPAK UJIAN sahaja: dist/ujian/. Jalankan SELEPAS tools/build.py.
Tiada GA4, tiada statistik, nama PWA lain, noindex. public/ tidak disentuh."""
import json, shutil
from pathlib import Path
R = Path(__file__).resolve().parent.parent
D = R / "dist/ujian"
shutil.rmtree(D, ignore_errors=True)
D.mkdir(parents=True)
for n in ("public", "netlify"): shutil.copytree(R / n, D / n)
for n in ("netlify.toml", "package.json", "package-lock.json"): shutil.copy(R / n, D / n)

def tool(n): return (R / "tools" / n).read_text(encoding="utf-8")
def sub1(s, old, new):
    assert s.count(old) == 1, f"mesti 1 padanan: {old[:60]!r} ({s.count(old)})"
    return s.replace(old, new)

v = json.loads((R / "public/version.json").read_text())
P = D / "public"
h = (P / "index.html").read_text(encoding="utf-8")
h = sub1(h, tool("pwa-ga.html").replace("__GAME_V__", v["game"]), "")
GAME_URL = "https://pengurus-kampung-full-game.netlify.app"
h = sub1(h, tool("pwa-stats.html").replace("__SAPI__", "").replace("__PRIV__", GAME_URL + "/readme/#privasi")
             .replace("__SVIA__", "pwa").replace("__PWA_BUILD__", v["pwa"]), "")
assert "googletagmanager" not in h and "/api/stat" not in h
(P / "index.html").write_text(h, encoding="utf-8")
m = json.loads((P / "manifest.webmanifest").read_text())
m["name"] = m["short_name"] = "PK Ujian"
(P / "manifest.webmanifest").write_text(json.dumps(m, indent=1), encoding="utf-8")
(P / "_headers").write_text((P / "_headers").read_text() + "/*\n  X-Robots-Tag: noindex\n")
print("siap", D, v)
