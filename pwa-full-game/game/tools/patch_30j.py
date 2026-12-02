#!/usr/bin/env python3
"""3.0 dunia 120 kelab, langkah 3c: aiClubs() meliputi semua tahap (selepas patch_30i)."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
old = "function aiClubs(){return[...S.lg[1],...S.lg[2],...S.lg[3]].filter(c=>c!==S.user)}"
assert t.count(old) == 1
t = t.replace(old, "function aiClubs(){return TIERS.flatMap(l=>S.lg[l]).filter(c=>c!==S.user)}")
P.write_text(t, encoding="utf-8"); print("ok")
