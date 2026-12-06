# arkib/

Rekod sejarah. Bukan sebahagian binaan dan tak perlu untuk deploy.

- `patch_2112.py` hingga `patch_213c.py`: skrip sekali guna yang mengubah `src/index.src.html` untuk 2.11.2, 2.12, 2.13 dan 2.13.1. Hasilnya sudah ada dalam sumber (disahkan oleh SRC_SHA dalam `tools/build.py`). Laluan dalam skrip merujuk `tools/`, jadi jangan jalankan semula dari sini.
- `hasil-fasa4.md`, `status-akhir.md`: nota PWA Fasa 4 (22 Nov 2026).

Skrip `patch_30*.py` kekal dalam `tools/` kerana kerja 3.0 masih aktif.
- `test_mod.py`, `test_migrasi.py`, `test_preview.py`, `build_preview.py`: ujian lapuk (2.13 / pratonton 3.0 / rujuk commit lama). Diarkib 6 Dis 2026 semasa audit 3.0; tiada yang halang pelancaran.
