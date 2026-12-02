#!/usr/bin/env python3
"""3.0 langkah 9: tala ekonomi dunia 120 (Zonan 2 Dis 2026). Dunia lama tak berubah.
1) Kelab AI Super/Kebangsaan belanja lebih banyak lebihan wang ke kos operasi (INV6) supaya tak menimbun.
2) Sumbangan perkongsian hak siaran untuk Liga Daerah/Kampung/Amatur (SOL6, darab TV).
3) Geran naik taraf (PROMO) lebih besar untuk tahap 3-5."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)
sub1("const v=Math.round(ex*INVEST_RATE/1000)*1000;", "const v=Math.round(ex*(WORLD===6?INV6[l]:INVEST_RATE)/1000)*1000;")
sub1("function aiInvest(){", "const INV6={1:.5,2:.4,3:.3,4:.3,5:.3,6:.3};\nfunction aiInvest(){")
sub1("function mkTier6(){const T=TIER3;", "const SOL6={4:1.12,5:1.3,6:1.3};\nfunction mkTier6(){const O=mkTier6a();for(const k in SOL6)O[k].tv=Math.round(O[k].tv*SOL6[k]);return O}\nfunction mkTier6a(){const T=TIER3;")
sub1("PROMO:{1:2e6,2:1200000,3:400000,4:200000,5:100000}", "PROMO:{1:2e6,2:1200000,3:500000,4:350000,5:250000}")
# 4) kos operasi asas lebih tinggi untuk Super dan Kebangsaan
sub1("for(const k in SOL6)O[k].tv=Math.round(O[k].tv*SOL6[k]);return O}", "for(const k in SOL6)O[k].tv=Math.round(O[k].tv*SOL6[k]);for(const k in OPX6)O[k].op=O[k].op.map(v=>Math.round(v*OPX6[k]));return O}")
sub1("const SOL6={4:1.12,5:1.3,6:1.3};", "const SOL6={4:1.12,5:1.3,6:1.3},OPX6={1:1.3,2:1.1};")
P.write_text(t, encoding="utf-8")
