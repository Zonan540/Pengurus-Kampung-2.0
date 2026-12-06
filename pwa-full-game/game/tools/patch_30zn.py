#!/usr/bin/env python3
"""3.0 lancar: tarikh Nota Versi 3.0 jadi 6 Disember 2026 (hari lancar). Tiada ubah logik game."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
B = chr(92)
old = "<div class=" + B + '"date' + B + '">Disember 2026 ' + B + "u00b7 Dunia baharu dan main"
assert t.count(old) == 1, t.count(old)
t = t.replace(old, old.replace("Disember 2026", "6 Disember 2026"))
P.write_text(t, encoding="utf-8")
