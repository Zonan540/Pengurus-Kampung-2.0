#!/usr/bin/env python3
"""Bina demo percuma atas 2.11.2 (BUKAN sumber 2.12). Keluaran: dist/pengurus-kampung-2.11.2-demo-itch.zip (index.html tunggal).
Sumber demo = src/index.src.html pada commit 2.11.2 (75dc780), SHA dikunci di bawah. Guna: python3 tools/build_demo.py <sumber_2.11.2.html>
Tiada pintu kunci, tiada GA4, tiada service worker, tiada skrip statistik 2.12. Hanya isyarat demo tamat (tools/pwa-demo-ping.html)."""
import hashlib, subprocess, sys, zipfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent
src = Path(sys.argv[1]) if len(sys.argv) > 1 else None
SHA_2112 = "c004f290a259e59dde5abc22b18b591a31433b3b4becc2a8c8e41e9734f939a3"
assert src and hashlib.sha256(src.read_bytes()).hexdigest() == SHA_2112, "sumber bukan 2.11.2 yang dikunci"
GAME_URL = "https://pengurus-kampung-full-game.netlify.app"
out = R / "dist/demo"; out.mkdir(parents=True, exist_ok=True)
tmp = out / "demo.tmp.html"
subprocess.run([sys.executable, "-I", str(R / "tools/make_demo_2112.py"), str(src), str(tmp)], check=True)
h = tmp.read_text(encoding="utf-8"); tmp.unlink()
ping = (R / "tools/pwa-demo-ping.html").read_text(encoding="utf-8").replace("__DAPI__", GAME_URL)
i = h.rindex("</body>"); h = h[:i] + ping + h[i:]
assert "googletagmanager" not in h and "serviceWorker.register" not in h and "__DAPI__" not in h and "PK_GATE_PWA" not in h
(out / "index.html").write_text(h, encoding="utf-8")
Z = R / "dist/pengurus-kampung-2.11.2-demo-itch.zip"
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    zi = zipfile.ZipInfo("index.html", (2026, 11, 23, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = 0o644 << 16
    z.writestr(zi, h.encode())
print("siap demo", len(h), "bait", Z.name, Z.stat().st_size, "bait zip")
