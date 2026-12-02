#!/usr/bin/env python3
"""2.13 bahagian 3: VERSION, BUILD dan Nota Versi. Jalankan selepas patch_213a dan patch_213b."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:70]); t = t.replace(old, new)
sub1("const VERSION='Versi 2.12';const BUILD='b2B03'", "const VERSION='Versi 2.13';const BUILD='b2B04'")
sub1("return ['Versi 2.12','Peranti: '", "return ['Versi 2.13','Peranti: '")
nav_old = '<a href=\\"#v212\\">Versi 2.12</a>'
sub1(nav_old, '<a href=\\"#v213\\">Versi 2.13</a>\\n  ' + nav_old)
sec_old = '<section id=\\"v212\\">'
new_sec = (
 '<section id=\\"v213\\">\\n  <h2>Versi 2.13</h2>\\n  <div class=\\"date\\">23 November 2026 \\u00b7 Mod Pengurus</div>\\n'
 '  <h3>Baharu</h3>\\n  <ul>\\n'
 '    <li><b>Tab Pemain dalam Data Hub:</b> senarai skuad kau dengan main, minit, gol, bantuan, xG, purata rating dan kad. Boleh disusun ikut mana-mana lajur, untuk satu musim atau semua musim.</li>\\n'
 '    <li><b>Laporan tembakan:</b> bagi 10 perlawanan terakhir kau, buka laporan perlawanan dan tekan Laporan tembakan. Ada graf xG kumulatif kedua-dua pasukan mengikut minit dan senarai setiap tembakan dengan pemain, xG dan hasilnya.</li>\\n'
 '    <li><b>Dalam profil pemain:</b> statistik terperinci mengikut musim, dan jadual kemajuan atribut dari musim ke musim, termasuk atribut yang naik atau turun paling banyak.</li>\\n'
 '    <li><b>Suis Mod Pengurus</b> di halaman Save / Load. Ia hidup secara lalai dan boleh dimatikan bila-bila. Game tetap merekod data walaupun suis mati, jadi bila dihidupkan semula semuanya masih ada.</li>\\n'
 '  </ul>\\n  <h3>Perkara yang patut tahu</h3>\\n  <ul>\\n'
 '    <li>Simpanan 2.12 dibuka seperti biasa, tapi simpanan 2.13 tak boleh dibuka balik dalam 2.12. Eksport fail .pksave dahulu sebagai sandaran.</li>\\n'
 '    <li>Minit, xG, rating dan kad pemain direkod mulai 2.13. Musim sebelum itu tunjuk \\"-\\". Atribut pemain direkod dari masa kau memulakan kerjaya, menandatangani pemain atau mengemas kini ke 2.13, bukan ke belakang.</li>\\n'
 '    <li>Mod Pengurus tak hantar apa-apa data ke mana-mana. Tiada perubahan pada enjin perlawanan.</li>\\n'
 '  </ul>\\n</section>\\n')
sub1(sec_old, new_sec + sec_old)
P.write_text(t, encoding="utf-8"); print("OK c")
