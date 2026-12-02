# Status 3.0 dunia 120 kelab (2 Dis 2026, kemas kini tengah hari)

Cabang `work-3.0` (repo lama `Zonan540/pengurus-kampung`; semua dipush, tiada deploy). Commit terkini: aeee281 (pembina pratonton). Kerja ini BELUM dipindah ke repo baharu.

## Siap
- Piala FA 120 kelab (8 pusingan, Super masuk R3), TOTW semua liga, transfer AI semua tahap.
- Tiga cabaran disusun semula (Jalan ke Asia mula Liga Negeri 7 musim; Great Escape selamat = tangga 18 ke atas; Anak Tempatan endgame = bertahan 2 musim berturut-turut di Liga Super dengan skuad 100% tempatan).
- Skrin pilih kelab: enam tab (Super dikunci), carian, penapis negeri.
- Tawaran kontrak Super: syarat reputasi kelab Super 28 (clubP-52). Maks 2 tawaran akhir musim, terima = tinggalkan kelab lama.
- 60 kelab baharu (draf `claude/draf-60-kelab-baharu-2dis.md` dalam Project, dilulus). Super tanpa gelaran.
- "Lembaga" kini "Lembaga Pengarah" (95 ganti, patch_30p).
- Ekonomi ditala (patch_30q): Super kurang kaya (~21-22 juta pada musim 10, dulu ~32 juta), kelab lemah dibantu (0-1 daripada 20 baki negatif, dulu 2-4). Kos operasi Super +30%, Kebangsaan +10%.
- Teks statik dunia 6 tahap dibersihkan (patch_30r): pencapaian, masthead, Matlamat dinamik, "60 kelab", objektif lembaga ikut tahap. Mesej kuota import ikut had Super 3+3 (patch_30s).
- Regresi penuh 2 Dis: semua ujian logik lulus; ujian admin/demo/migrasi/mod gagal kerana keperluan persekitaran (token, argumen, commit lama), bukan kod baharu. `SRC_SHA` dikemas kini.
- test_50: musim 50 tamat tanpa ralat/NaN, simpanan ~1.66 juta aksara (pantau had localStorage).

## Pratonton dalaman (Ahad 6 Dis)
- `python3 tools/build_preview.py` menghasilkan `dist/pratonton/pengurus-kampung-3.0-pratonton.html` (satu fail, tiada pintu kunci/GA/statistik). Ujian: `tools/test_preview.py` (0 gagal).
- Keputusan Zonan: cuba di PC sendiri, tiada deploy; label "Versi 3.0 Pratonton (dalaman)"; kad "dalam pembangunan" (Simpanan Awan, Multipemain); storan berasingan (awalan PRE.); papan alat PRATONTON (lompat musim, tawaran Liga Super); untuk Zonan seorang sahaja. Senarai semak satu halaman dihantar.
- Lompat musim ialah autopilot dan mengunci keyakinan lembaga, jadi tak boleh dipakai untuk menilai boleh menang atau tidak. ~8 saat satu musim dalam pelayar tanpa kepala.

## Promosi 3.0 (2 Dis)
- Karusel 7 slaid (1080x1350), kapsyen TikTok, catatan Threads berantai, draf seksyen laman "Apa baru dalam 3.0" dengan penjejak mundur ke 1 Jan 2027. Pembeli baharu sasaran, urgensi RM9 ke RM15, "3.0 percuma bila siap", tiada tarikh keluar dijanjikan. Disclaimer (diinspirasikan daripada kelab liga sebenar dan kelab yang dibubarkan) pada slaid Liga Super dan kapsyen. Draf laman belum deploy.

## Belum siap
- Playtest manusia: Jalan ke Asia dan Anak Tempatan. Regresi akhir 27-30 Dis, lalu minta izin deploy.
- Ditangguh: simpanan awan langkah 2-4, multiplayer, 3D. Tiada deploy tanpa kebenaran.
