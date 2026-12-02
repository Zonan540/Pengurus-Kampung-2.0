#!/usr/bin/env python3
"""3.0 dunia 120 kelab, langkah 3b: totw dibina daripada TIERS ketika musim baharu (selepas patch_30h)."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)
sub1("S.aw.totw={1:[],2:[],3:[]};", "S.aw.totw=Object.fromEntries(TIERS.map(l=>[l,[]]));")
P.write_text(t, encoding="utf-8"); print("ok")
