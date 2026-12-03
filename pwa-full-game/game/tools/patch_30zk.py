#!/usr/bin/env python3
"""3.0 penutupan: Versi 3.0 (b3001), Nota Versi 3.0, bahagian "Cara buka" dan "Perkara yang patut tahu" dibetulkan (tiada zip/itch)."""
import json
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
assert "Versi 3.0';const BUILD" not in t, "sudah ditampal"
def sub(old, new, c=1):
    global t
    assert t.count(old) == c, (t.count(old), old[:70]); t = t.replace(old, new)
j = lambda s: json.dumps(s, ensure_ascii=True)[1:-1]   # teks nota duduk dalam rentetan JS

sub("const VERSION='Versi 2.13.2';const BUILD='b2B06';", "const VERSION='Versi 3.0';const BUILD='b3001';")
sub("return ['Versi 2.13.2','Peranti: '", "return ['Versi 3.0','Peranti: '")

def ul(*items): return "  <ul>\n" + "".join(f"    <li>{i}</li>\n" for i in items) + "  </ul>\n"
nota = ('<section id="v30">\n  <h2>Versi 3.0</h2>\n  <div class="date">Disember 2026 · Dunia baharu dan main dengan kawan</div>\n'
  "  <h3>Save lama anda berharga</h3>\n" + ul(
    "Kerjaya lama kekal dengan susunan liga asal (60 kelab). Dunia 120 kelab hanya untuk <b>kerjaya baharu</b>.",
    "Sebelum naik taraf menyentuh simpanan, game cuba membuat satu sandaran auto-save lama. Muat turun sandaran itu dari <b>Save / Load</b>.",
    "<b>Permainan baharu</b> di skrin tajuk kini memberi amaran dan peluang simpan ke slot dahulu.",
    "<b>Panduan simpan</b> ada di skrin tajuk dan di Save / Load.") +
  "  <h3>Baharu</h3>\n" + ul(
    "<b>Dunia 120 kelab:</b> enam divisyen, 20 kelab setiap satu: Super, Kebangsaan, Negeri, Daerah, Kampung dan Amatur. Liga Super terkunci pada permulaan. Tawaran daripada kelab Super bergantung pada reputasi anda.",
    "<b>Piala FA, Team of the Week dan pindahan AI</b> meliputi semua divisyen dalam dunia baharu.",
    "<b>Mod Cabaran:</b> Jalan ke Asia, Great Escape dan Anak Tempatan.",
    "<b>Simpanan Server:</b> salinan kerjaya di server, mati sehingga anda aktifkan. Satu slot bagi setiap key.",
    "<b>Main dengan kawan:</b> perlawanan persahabatan secara langsung dengan kod bilik enam aksara. Ada pilihan Seimbang atau Asal, tukar taktik dan pemain semasa perlawanan, main lagi dalam bilik yang sama, chat, dan kad keputusan untuk dikongsi.") +
  "  <h3>Diubah</h3>\n" + ul("\"Lembaga\" kini <b>Lembaga Pengarah</b>.") +
  "  <h3>Perkara yang patut tahu</h3>\n" + ul(
    "Selepas disimpan dalam 3.0, simpanan tidak boleh dibuka dalam versi lebih lama, termasuk zip 2.13.1.",
    "Main dengan kawan perlukan internet, dua key berlainan, kedua-dua game versi sama, dan skrin kekal menyala. Kerjaya anda tidak disentuh.",
    "Mesej chat disimpan sementara di server dan tidak disulitkan hujung ke hujung. Jangan tulis perkara sulit.",
    "iPhone dan iPad belum diuji penuh.") +
  "</section>\n")
sub(j('<a href="#v2132">Versi 2.13.2</a>'), j('<a href="#v30">Versi 3.0</a>\n  <a href="#v2132">Versi 2.13.2</a>'))
sub(j('<section id="v2132">'), j(nota + '<section id="v2132">'))

def ganti_seksyen(sid, new):
    global t
    a = t.index(j(f'<section id="{sid}"')); end = j('</section>'); b = t.index(end, a) + len(end)
    t = t[:a] + j(new) + t[b:]
ganti_seksyen("cara", '<section id="cara">\n  <h2>Cara buka</h2>\n' + ul(
    "Buka pautan game dalam Chrome (Android, Windows) atau Safari (iPhone, iPad), kemudian masukkan key. Key ditanya sekali pada setiap peranti.",
    "Boleh dipasang sebagai ikon. Selepas dibuka sekali dengan internet, kerjaya boleh dimain tanpa internet.",
    "Satu key boleh dipakai pada 3 peranti.") + "</section>")
def kad(h, p): return f'  <div class="tip">\n    <p><b>{h}.</b> {p}</p>\n  </div>\n'
ganti_seksyen("isu", '<section id="isu">\n  <h2>Perkara yang patut tahu</h2>\n' +
    kad("Simpanan disimpan dalam pelayar", "Guna pelayar yang sama, dan jangan padam data tapak. Salinan di server hanya ada jika anda aktifkan Simpanan Server.") +
    kad("Sandarkan simpanan", "Eksport fail .pksave dari halaman Save / Load selepas setiap musim dan sebelum tukar peranti.") +
    kad("Bila game guna internet", "Semakan key, kemas kini, statistik tanpa nama, serta Simpanan Server dan Main dengan kawan jika anda guna. Butiran dalam nota privasi.") +
    "</section>")
P.write_text(t, encoding="utf-8"); print("patch_30zk OK")
