#!/usr/bin/env python3
"""3.0: mesej kuota import ikut had sebenar (Super 3+3, lain 3+2)."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
old = "return natGroup(p.nat)==='A'?'Kuota import Asia (3) atau jumlah import (5) sudah penuh.':'Kuota import benua lain (2) atau jumlah import (5) sudah penuh.';"
new = "{const sp=WORLD===6&&S.clubs[cid].tier===1,tot=sp?6:5;return natGroup(p.nat)==='A'?`Kuota import Asia (3) atau jumlah import (${tot}) sudah penuh.`:`Kuota import benua lain (${sp?3:2}) atau jumlah import (${tot}) sudah penuh.`}"
assert t.count(old)==1
P.write_text(t.replace(old,new),encoding="utf-8")
