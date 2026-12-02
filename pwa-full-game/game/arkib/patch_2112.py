#!/usr/bin/env python3
"""Patch sumber 2.11.1 -> 2.11.2 (sekali sahaja). Tukar VERSION, BUILD, entri Nota Versi, dan skrin 'tak dapat dimuat'
supaya tak menutup pintu kunci. Enjin dan game tak disentuh. Jalankan: python3 tools/patch_2112.py"""
import hashlib
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = R / "src/index.src.html"
OLD_SHA = "d13748f20a0ba229174c8630746abe7a9098dcbb04709792f1e6e37d94487642"
t = P.read_text(encoding="utf-8")
assert hashlib.sha256(t.encode()).hexdigest() == OLD_SHA, "sumber bukan 2.11.1 asal (mungkin sudah dipatch)"

def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:70]); t = t.replace(old, new)

sub1("const VERSION='Versi 2.11.1';const BUILD='b2B01'", "const VERSION='Versi 2.11.2';const BUILD='b2B02'")
sub1("return ['Versi 2.11.1','Peranti: '", "return ['Versi 2.11.2','Peranti: '")
sub1("setTimeout(function(){if(!window.__pkBootDone)show()},15000);", "setTimeout(function(){if(!window.__pkBootDone&&!window.__pkGateWait)show()},15000);")
# Nota Versi: teks dalam PK_NOTA ialah literal JS (\n dan \" ditulis sebagai urutan escape)
nav_old = '<a href=\\"#v2111\\">Versi 2.11.1</a>'
sub1(nav_old, '<a href=\\"#v2112\\">Versi 2.11.2</a>\\n  ' + nav_old)
sec_old = '<section id=\\"v2111\\">'
new_sec = (
 '<section id=\\"v2112\\">\\n  <h2>Versi 2.11.2</h2>\\n  <div class=\\"date\\">23 November 2026 \\u00b7 Kunci dalam zip</div>\\n'
 '  <h3>Baharu</h3>\\n  <ul>\\n'
 '    <li><b>Zip minta kunci:</b> kali pertama buka, masukkan Download Key itch atau kunci PK. Perlu internet sekali sahaja untuk sahkan kunci. Lepas itu game boleh dimain tanpa internet.</li>\\n'
 '    <li><b>Tiga peranti:</b> satu kunci boleh dipakai pada 3 peranti (sebelum ini 2), kerana versi pelayar dan versi zip dikira peranti berasingan.</li>\\n'
 '    <li><b>Jangan buka zip terus dari app RAR:</b> kalau game dibuka dari alamat sementara app RAR, ia beritahu kau ekstrak zip dahulu.</li>\\n'
 '  </ul>\\n  <h3>Perkara yang patut tahu</h3>\\n  <ul>\\n'
 '    <li>Tiada perubahan pada enjin atau permainan. Simpanan 2.11.1 dibuka seperti biasa.</li>\\n'
 '    <li>Pembeli lama: guna Download Key itch kau, ada di halaman download game ini di itch.io.</li>\\n'
 '  </ul>\\n</section>\\n')
sub1(sec_old, new_sec + sec_old)
P.write_text(t, encoding="utf-8")
print("siap. SHA baharu:", hashlib.sha256(t.encode()).hexdigest())
