#!/usr/bin/env python3
"""2.12 bahagian 4: VERSION, BUILD dan Nota Versi. Jalankan sekali selepas patch_212a dan patch_212b."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:70]); t = t.replace(old, new)
sub1("const VERSION='Versi 2.11.2';const BUILD='b2B02'", "const VERSION='Versi 2.12';const BUILD='b2B03'")
sub1("return ['Versi 2.11.2','Peranti: '", "return ['Versi 2.12','Peranti: '")
nav_old = '<a href=\\"#v2112\\">Versi 2.11.2</a>'
sub1(nav_old, '<a href=\\"#v212\\">Versi 2.12</a>\\n  ' + nav_old)
sec_old = '<section id=\\"v2112\\">'
new_sec = (
 '<section id=\\"v212\\">\\n  <h2>Versi 2.12</h2>\\n  <div class=\\"date\\">23 November 2026 \\u00b7 Hujung musim dan bilik persalinan</div>\\n'
 '  <h3>Baharu</h3>\\n  <ul>\\n'
 '    <li><b>Urutan hujung musim:</b> bila musim tamat, game tunjuk beberapa skrin berturutan: keputusan liga, perjalanan piala, naik atau turun divisyen, anugerah musim dan rumusan kelab kau. Skrin terakhir ada butang Kad ringkasan musim untuk dikongsi. Kau boleh buka semula melalui butang Ringkasan musim di Utama.</li>\\n'
 '    <li><b>Huru-hara bilik persalinan:</b> bila gaji seorang bintang dinaikkan (sambung kontrak atau pemain baharu), pemain setanding yang gajinya jauh lebih rendah jadi cemburu. Kurang masa bermain dan pemimpin yang tak puas hati juga boleh mencetus ketegangan. Ada empat tahap: Reda, Tegang, Memuncak, Krisis. Pemain yang bising bermain di bawah paras sebenar, dan pada tahap Krisis lembaga dan penyokong mula hilang sabar. Bincang dengan pemain di halaman Moral skuad, atau buat mesyuarat skuad.</li>\\n'
 '    <li><b>Statistik tanpa nama:</b> game hantar ringkasan musim (negeri kelab, menang, seri, kalah, gol, minit, naik, turun, juara, piala) dan satu penanda aktif sehari. Tiada nama, kunci atau ID peranti, dan IP tak disimpan. Tiada suis untuk matikan. Butiran penuh ada dalam nota privasi di README.</li>\\n'
 '  </ul>\\n  <h3>Perkara yang patut tahu</h3>\\n  <ul>\\n'
 '    <li>Simpanan 2.11.2 dibuka seperti biasa. Tiada perubahan pada enjin perlawanan, cuma pemain bising dalam huru-hara bermain sedikit lebih lemah.</li>\\n'
 '    <li>Suasana bilik persalinan ditetapkan semula bila musim baharu bermula.</li>\\n'
 '  </ul>\\n</section>\\n')
sub1(sec_old, new_sec + sec_old)
P.write_text(t, encoding="utf-8"); print("OK")
