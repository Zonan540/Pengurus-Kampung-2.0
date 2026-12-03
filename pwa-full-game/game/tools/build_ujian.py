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
# LINK UJIAN (tapak ujian sahaja): /#k=PK-... isi kunci sendiri. Kalau peranti pegang kunci lain, lesen lama dibuang (save tak disentuh).
h = sub1(h, "window.PK_GATE_PWA=function(go0){", "window.PK_GATE_PWA=function(go0){\n"
         "    var HK=(location.hash.match(/[#&]k=(PK(?:-[A-Z0-9]{4}){4})(?![-A-Z0-9])/i)||[])[1];\n"
         "    if(HK){HK=HK.toUpperCase();var C=lic();if(C&&C.key!==HK){try{localStorage.removeItem(LS)}catch(e){}}"
         "try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}}\n")
h = sub1(h, "prompt(function(){go();document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible')recheck()})});",
         "prompt(function(){go();document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible')recheck()})});\n"
         "    if(HK){var I=document.getElementById('pkgk'),B=document.getElementById('pkgb');if(I&&B){I.value=HK;B.click()}}")
(P / "index.html").write_text(h, encoding="utf-8")
m = json.loads((P / "manifest.webmanifest").read_text())
m["name"] = m["short_name"] = "PK Ujian"
(P / "manifest.webmanifest").write_text(json.dumps(m, indent=1), encoding="utf-8")
(P / "_headers").write_text((P / "_headers").read_text() + "/*\n  X-Robots-Tag: noindex\n")
# Kunci ujian tetap: nilainya dalam env UJIAN_KEYS (rahsia, di Netlify sahaja). Didaftarkan bila pertama kali diaktifkan.
A = D / "netlify/functions/activate.mts"
a = A.read_text(encoding="utf-8")
a = sub1(a, 'import { getStore } from "@netlify/blobs"\n', 'import { getStore } from "@netlify/blobs"\nimport { createHash } from "node:crypto"\n')
a = sub1(a, "  try {\n    const r = await activate(",
         '  try {\n    const k = parseKey(body.key)!.key\n    if ((Netlify.env.get("UJIAN_KEYS") || "").split(",").includes(k))\n'
         '      await getStore({ name: "licenses", consistency: "strong" }).setJSON("r/" + createHash("sha256").update(k).digest("hex"),\n'
         '        { src: "wa", status: "active", created: Date.now(), label: "ujian dua peranti", devices: [] }, { onlyIfNew: true })\n'
         '    const r = await activate(')
A.write_text(a, encoding="utf-8")
print("siap", D, v)
