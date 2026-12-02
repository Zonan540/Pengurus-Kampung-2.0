#!/usr/bin/env python3
"""3.0 langkah 8: "Lembaga" sahaja -> "Lembaga Pengarah" (nama penuh, atas arahan Zonan 2 Dis 2026). "Ahli Lembaga Pengarah" tak diubah.
Baris nota versi terbenam (PK_NOTA) tak disentuh. Hanya teks, tiada kesan pada simpanan."""
import re
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
lines = P.read_text(encoding="utf-8").split("\n")
pat = re.compile(r"(?<![A-Za-z])([Ll])embaga(?! [Pp]engarah)(?![A-Za-z])")
def fix(m): return m.group(1) + ("embaga Pengarah" if m.group(1)=="L" else "embaga pengarah")
n = 0
for i, l in enumerate(lines):
    if l.startswith("const PK_NOTA="): continue
    # lindungi "Ahli Lembaga Pengarah" -> sudah dipadankan oleh (?! [Pp]engarah)
    new = pat.sub(fix, l)
    if new != l: n += len(pat.findall(l)); lines[i] = new
P.write_text("\n".join(lines), encoding="utf-8")
print("diganti", n)
