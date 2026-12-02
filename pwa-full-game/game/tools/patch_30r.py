#!/usr/bin/env python3
"""3.0 langkah 10: bersihkan teks statik dunia lama (Zonan 2 Dis 2026). Dunia lama kekal sama (nilai W3 tak berubah)."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)
sub1("d:'Melayakkan kelab dari Liga Kampung ke Liga Juara Asia dalam 7 musim.'", "d:'Melayakkan kelab dari Liga Negeri ke Liga Juara Asia dalam 7 musim.'")
sub1("d:'Menyelamatkan kelab tercorot Liga Kebangsaan daripada penyingkiran selepas mengambil alih pada pusingan 20.'", "d:'Menyelamatkan kelab tercorot liga tertinggi daripada penyingkiran selepas mengambil alih pada pusingan 20.'")
sub1("<p>Dari padang kampung ke Liga Kebangsaan. Sambung kerjaya", "<p>Dari padang kampung ke Liga Super. Sambung kerjaya")
sub1("<p>Kau mengurus kelab Liga Kampung. Tamat dalam tiga teratas untuk naik ke Liga Negeri, kemudian ke Liga Kebangsaan. Kerjaya", "<p>${goalText()} Kerjaya")
sub1("function vHelp(){", """function goalText(){const c=S.user&&S.clubs[S.user];if(!c||!c.tier)return 'Kau mengurus sebuah kelab.';
  const up=UPN[c.tier-1],dn=UPN[c.tier];
  if(c.tier===1)return `Kau mengurus kelab ${LG_NAME[1]}. Tamat di tangga ${20-(dn||3)} atau lebih baik untuk kekal, dan buru gelaran juara.`;
  return `Kau mengurus kelab ${LG_NAME[c.tier]}. Tamat dalam ${up} teratas untuk naik ke ${LG_NAME[c.tier-1]}${c.tier>2?', kemudian terus mendaki sehingga '+LG_NAME[1]:''}.`}
function vHelp(){""")
sub1("kerana game memproses 60 kelab sekaligus.", "kerana game memproses ${NT*20} kelab sekaligus.")
sub1("{'Naik divisyen':3,'Saingan tempat naik':7,'Pertengahan carta':13,'Elak tangga corot':17}", "{'Naik divisyen':UPN[c.tier-1]||3,'Saingan tempat naik':(UPN[c.tier-1]||3)+4,'Pertengahan carta':13,'Elak tangga corot':20-(UPN[c.tier]||3)}")
sub1("{'Pencabar kejuaraan':3,'Separuh atas':8,'Pertengahan carta':14,'Elak penyingkiran':17}", "{'Pencabar kejuaraan':3,'Separuh atas':8,'Pertengahan carta':14,'Elak penyingkiran':20-(UPN[1]||3)}")
P.write_text(t, encoding="utf-8")
