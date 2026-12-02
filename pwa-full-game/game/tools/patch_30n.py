#!/usr/bin/env python3
"""3.0 dunia 120 kelab, langkah 6: tawaran kontrak daripada kelab Super (selepas patch_30m).
Simulasi: pengurus Kebangsaan terbaik cuma capai reputasi ~30-33, tetapi syarat kelab Super 48 -> tawaran tak pernah datang.
Dunia baharu: syarat reputasi kelab Super diturunkan 32 mata (clubP-52). Selebihnya guna mekanik sedia ada
(maks 2 tawaran akhir musim, 50% setiap satu, terima = tinggalkan kelab lama). Dunia lama tak berubah."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)
sub1("function repReq(c){return clubP(c)-20}", "const REQ_SUPER6=52;\nfunction repReq(c){return clubP(c)-(WORLD===6&&c.tier===1?REQ_SUPER6:20)}")
P.write_text(t, encoding="utf-8")
