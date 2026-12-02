#!/usr/bin/env python3
"""Hotfix 2.13.1: VERSION, BUILD, Nota Versi. Jalankan selepas patch_30d dan patch_30e (atas 2.13)."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:70]); t = t.replace(old, new)
sub1("const VERSION='Versi 2.13';const BUILD='b2B04'", "const VERSION='Versi 2.13.1';const BUILD='b2B05'")
sub1("return ['Versi 2.13','Peranti: '", "return ['Versi 2.13.1','Peranti: '")
nav_old = '<a href=\\"#v213\\">Versi 2.13</a>'
sub1(nav_old, '<a href=\\"#v2131\\">Versi 2.13.1</a>\\n  ' + nav_old)
sec_old = '<section id=\\"v213\\">'
new_sec = (
 '<section id=\\"v2131\\">\\n  <h2>Versi 2.13.1</h2>\\n  <div class=\\"date\\">29 November 2026 \\u00b7 Pembaikan: pra-perjanjian tersangkut</div>\\n'
 '  <h3>Diperbaiki</h3>\\n  <ul>\\n'
 '    <li><b>Game tersekat selepas sambung kontrak:</b> bila kelab lain mahu menandatangani pemain kau dengan pra-perjanjian Bosman dan kau sudah sambung kontraknya, amaran \\"hampir teken pra-perjanjian\\" kadang-kadang kekal dan masa tak boleh diteruskan. Sekarang tawaran itu gugur sebaik kontrak disambung, dan kau dapat satu mesej inbox. Simpanan yang sudah tersangkut pulih sendiri bila kau buka dan tekan Teruskan.</li>\\n'
 '    <li><b>Baris \\"mahu menandatangani\\" yang basi:</b> profil pemain dan tab Pra-perjanjian tak lagi tunjuk tawaran yang sudah tidak sah.</li>\\n'
 '  </ul>\\n  <h3>Baharu</h3>\\n  <ul>\\n'
 '    <li><b>Biar dia pergi:</b> kalau pemain tak boleh disambung (gaji melebihi had atau dia minta terlalu tinggi), amaran itu kini ada butang Biar dia pergi. Dia sertai kelab itu percuma pada 1 Julai dan terus bermain untuk kau sehingga musim tamat. Ada pengesahan, dan tak boleh diundur.</li>\\n'
 '  </ul>\\n  <h3>Perkara yang patut tahu</h3>\\n  <ul>\\n'
 '    <li>Tiada perubahan pada enjin perlawanan atau format simpanan. Simpanan 2.13 dibuka seperti biasa.</li>\\n'
 '    <li>Pengguna zip dari itch.io: zip tak kemas kini sendiri. Muat turun zip 2.13.1 yang baharu dan pindahkan simpanan guna fail .pksave. Pengguna dalam pelayar dapat sepanduk kemas kini sendiri.</li>\\n'
 '  </ul>\\n</section>\\n')
sub1(sec_old, new_sec + sec_old)
P.write_text(t, encoding="utf-8"); print("patch_2131 OK")
