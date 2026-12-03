#!/usr/bin/env python3
"""3.0: arahan kerja dalam game "Panduan simpan" (skrin tajuk dan Save / Load), boleh dibuka bila-bila masa, tanpa internet."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:70]); t = t.replace(old, new)

JS = r"""// ===== Panduan simpan (3.0) =====
function mPanduan(){const sec=(h,items,ol)=>`<h3>${h}</h3><${ol?'ol':'ul'} style="margin:0;padding-left:20px;line-height:1.6">${items.map(i=>`<li>${i}</li>`).join('')}</${ol?'ol':'ul'}>`;
  openModal(`<header><h2>Panduan: jaga save anda</h2><button class="btn sm" data-act="close">Tutup</button></header>
  ${sec('A. Hidupkan Simpanan Awan (sekali sahaja)',['Buka <b>Save / Load</b>.','Di bahagian <b>Simpanan Awan</b>, baca notis dan tekan <b>Aktifkan</b>.','Tekan <b>Simpan ke awan sekarang</b>.','Pastikan keluar mesej <b>Berjaya disimpan ke awan.</b>'],1)}
  ${sec('B. Bila game simpan sendiri ke awan',['Pada penghujung musim.','Bila anda tukar app, kecilkan atau tutup game, jika ada perubahan.','<b>Bukan</b> selepas setiap langkah, dan perlu internet.','Kalau simpanan automatik gagal, mungkin tiada mesej. Semak <b>Kali terakhir disamakan</b>, atau tekan butang itu sendiri.'])}
  ${sec('C. Sebelum mula game baharu (dari skrin tajuk)',['Tekan <b>Permainan baharu</b>.','Tekan <b>Simpan ke slot dahulu</b>.','Pilih Slot 1, 2 atau 3. Baca dahulu sebelum tekan <b>Overwrite</b>.'],1)}
  ${sec('D. Sebelum mula game baharu (semasa dalam game)',['Buka <b>Save / Load</b>.','Pada slot kosong, tekan <b>Save di sini</b>. Kalau slot sudah terisi, tekan <b>Save ganti</b> dan <b>Sahkan ganti</b>.','Tekan <b>Muat turun fail .pksave</b> dan simpan fail itu di tempat selamat, contohnya Google Drive.','Barulah tekan <b>Mulakan permainan baharu</b>.'],1)}
  ${sec('E. Ingat',['Awan ada <b>satu slot sahaja</b> bagi setiap key.','Jika kerjaya di peranti dan di awan tak sama, game suruh anda pilih. <b>Guna yang di peranti ini</b> akan mengganti isi awan.','Awan simpan 3 versi sebelumnya sahaja. Kerjaya lama akhirnya hilang dari awan, jadi simpan fail .pksave.','Slot 1 hingga 3 ada dalam peranti. Ia hilang jika data pelayar dipadam.'])}
  ${sec('F. Dapatkan semula save',['<b>Dari slot:</b> tekan <b>Load</b>.','<b>Dari awan (contohnya telefon baharu):</b> masukkan key yang sama, tekan <b>Aktifkan</b>, kemudian <b>Ambil dari awan</b> dan <b>Sahkan ambil</b>.','<b>Dari fail:</b> di <b>Import simpanan</b>, pilih fail .pksave.','<b>Tersilap ambil dari awan:</b> tekan <b>Pulihkan simpanan sebelum ambil dari awan</b>.'])}`)}
function panduanBtn(){return '<button class="btn sm" data-act="panduan">Panduan simpan</button>'}
"""
sub1("function bk30Panel(){", JS + "function bk30Panel(){")
sub1("<h2>Save & Load</h2>", "<h2>Save & Load</h2>${panduanBtn()}")
sub1("data-act=\"newfromtitle\">Permainan baharu</button></div>", "data-act=\"newfromtitle\">Permainan baharu</button>${panduanBtn()}</div>")
sub1("  jagapilih:()=>mJagaSlot(),", "  panduan:()=>mPanduan(),jagapilih:()=>mJagaSlot(),")
P.write_text(t, encoding="utf-8")
