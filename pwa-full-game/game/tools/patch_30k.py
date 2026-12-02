#!/usr/bin/env python3
"""3.0 dunia 120 kelab, langkah 4: tiga cabaran dalam dunia baharu (selepas patch_30j).
Great Escape di Liga Super (selamat = ke-18 ke atas, dua terbawah turun), Jalan ke Asia dari Liga Negeri (tahap 3),
Anak Tempatan: menang bila juara Liga Kebangsaan (tahap 2 dunia baharu). Dunia lama tidak berubah."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)

# pembantu
sub1("const ESC_TRY=25,ESC_GAP=[8,12],ESC_RD=20,ESC_PROT=30,ESC_BUDGET=1000000;",
 "const ESC_TRY=25,ESC_GAP=[8,12],ESC_RD=20,ESC_PROT=30,ESC_BUDGET=1000000;let ESC_BUDGET6=3000000,ESC_GAP6=[8,11];\n"
 "function escSafe(){return WORLD===6?18:17}function escBudget(){return WORLD===6?ESC_BUDGET6:ESC_BUDGET}\n"
 "function escGap(){return WORLD===6?ESC_GAP6:ESC_GAP}function escDown(){return 20-escSafe()===3?'Tiga':'Dua'}function locTop(){return WORLD===6?2:1}")
# Great Escape
sub1("d=gap<ESC_GAP[0]?ESC_GAP[0]-gap:gap>ESC_GAP[1]?gap-ESC_GAP[1]:0;", "d=gap<escGap()[0]?escGap()[0]-gap:gap>escGap()[1]?gap-escGap()[1]:0;")
sub1("gap=tb[16].pts-tb[19].pts,d=", "gap=tb[escSafe()-1].pts-tb[19].pts,d=")
sub1("cid=row.id,gap=tb[16].pts-row.pts;", "cid=row.id,gap=tb[escSafe()-1].pts-row.pts;")
sub1("c.tb+=ESC_BUDGET;c.bal+=ESC_BUDGET;", "c.tb+=escBudget();c.bal+=escBudget();")
sub1("bud:ESC_BUDGET,tries}", "bud:escBudget(),tries}")
sub1("if(l===1&&pos<=17){chalEnd('won'", "if(l===1&&pos<=escSafe()){chalEnd('won'")
sub1("const gapTxt=k>=17?`${tb[16].pts-me.pts} mata ke kedudukan 17`:`${me.pts-tb[17].pts} mata atas zon turun`;",
     "const gapTxt=k>=escSafe()?`${tb[escSafe()-1].pts-me.pts} mata ke kedudukan ${escSafe()}`:`${me.pts-tb[escSafe()].pts} mata atas zon turun`;")
sub1("Tamat musim di kedudukan 17 ke atas untuk berjaya. Tiga terbawah turun. Meninggalkan kelab ini menamatkan cabaran.${rd",
     "Tamat musim di kedudukan ${escSafe()} ke atas untuk berjaya. ${escDown()} terbawah turun. Meninggalkan kelab ini menamatkan cabaran.${rd")
# teks inbox Great Escape (bajet, kedudukan)
import re
m = re.search(r"Kelab di tangga terbawah dengan \$\{row\.pts\} mata, \$\{gap\} mata di belakang kedudukan 17, iaitu zon selamat\. Tinggal \$\{38-row\.p\} perlawanan\. Tamat musim di kedudukan 17 ke atas", t)
assert m
t = t.replace(m.group(0), m.group(0).replace("kedudukan 17, iaitu", "kedudukan ${escSafe()}, iaitu").replace("di kedudukan 17 ke atas", "di kedudukan ${escSafe()} ke atas"))
sub1("<span class=\"mute\">Menjalankan 20 pusingan Liga Kebangsaan</span>", "<span class=\"mute\">Menjalankan 20 pusingan ${LG_NAME[1]}</span>")
sub1("Kau tak pilih kelab. Game jalankan 20 pusingan Liga Kebangsaan, kemudian kau ambil alih kelab di tangga terbawah dengan 18 perlawanan berbaki. Tamat musim di kedudukan 17 ke atas untuk berjaya. Tiga terbawah turun.",
     "Kau tak pilih kelab. Game jalankan 20 pusingan '+LG_NAME[1]+', kemudian kau ambil alih kelab di tangga terbawah dengan 18 perlawanan berbaki. Tamat musim di kedudukan '+escSafe()+' ke atas untuk berjaya. '+escDown()+' terbawah turun.")
# Jalan ke Asia: nama liga ikut dunia
sub1("bermula dari Liga Kampung. Tempat Liga Juara Asia: empat teratas Liga Kebangsaan atau juara Piala FA.",
     "bermula dari ${LG_NAME[3]}. Tempat Liga Juara Asia: empat teratas ${LG_NAME[1]} atau juara Piala FA.")
sub1("Empat teratas Liga Kebangsaan atau juara Piala FA dapat tempat Liga Juara Asia. Tempat Liga Asia tidak dikira. Meninggalkan kelab ini menamatkan cabaran.</p></section>`;",
     "Empat teratas ${LG_NAME[1]} atau juara Piala FA dapat tempat Liga Juara Asia. Tempat Liga Asia tidak dikira. Meninggalkan kelab ini menamatkan cabaran.</p></section>`;")
sub1("dalam 7 musim, bermula dari Liga Kampung. Empat teratas Liga Kebangsaan atau juara Piala FA dapat tempat itu.",
     "dalam 7 musim, bermula dari '+LG_NAME[3]+'. Empat teratas '+LG_NAME[1]+' atau juara Piala FA dapat tempat itu.")
sub1("`Bermula dari Liga Kampung, musim ${seasonLabel(C.s0)}`", "`Bermula dari ${LG_NAME[3]}, musim ${seasonLabel(C.s0)}`")
sub1("'<h3>Kelab Liga Kampung</h3>'", "'<h3>Kelab '+LG_NAME[3]+'</h3>'")
# Anak Tempatan
sub1("function locCount(st){return Object.values(S.clubs).filter(c=>c.tier>0&&c.state===st).length}",
     "function locCount(st){if(/^Brunei/i.test(st||''))return 0;return Object.values(S.clubs).filter(c=>c.tier>0&&c.state===st).length}")
sub1("if(l===1){const[n,tt]=locSquad();", "if(l===locTop()){const[n,tt]=locSquad();")
P.write_text(t, encoding="utf-8"); print("ok")
