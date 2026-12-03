#!/usr/bin/env python3
"""3.0: istilah untuk pemain "awan" -> "server" (permintaan Zonan, 3 Dis). Perkataan penuh sahaja (lawan, kawan, tawaran tak disentuh)."""
import re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
for rel in ("src/index.src.html", "tools/readme.html"):
    p = R / rel
    t = p.read_text(encoding="utf-8")
    t, n = re.subn(r"(?<![A-Za-z])([Aa])wan(?![A-Za-z])", lambda m: "Server" if m.group(1) == "A" else "server", t)
    p.write_text(t, encoding="utf-8")
    print(rel, n)
