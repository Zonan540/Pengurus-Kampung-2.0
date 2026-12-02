# Sumber landing (pengurus-kampung.com)

Fail di sini ialah sumber landing terkini (binaan live 29 Nov, v3.4). Salinan daripada Project "Pengurus Kampung" (`claude/landing-sumber/`), ditulis semula ke repo 2 Dis 2026.

- `index.src.html`: teks BM/EN. Tambah entri changelog di bahagian Berita (paling atas).
- `build_rd.py`: `python3 build_rd.py` dalam folder kerja menjana `index.html` dan `pitch.txt`. Baca `index.src.html` di sebelah skrip.
- `home.css`, `app.js` (jadi `home.js` dalam folder deploy).

TIDAK ada di sini: gambar (`img/`), fon (`fonts/`), `style.css`, `_headers` dan subhalaman polisi (`privasi/`, `bayaran-balik/`, `hubungi/`, `terima-kasih/`). Salinan 26 Nov dalam `pwa-full-game/landing/` lapuk dan tiada `img/pengurus.webp`, `img/cara-main-phone.webp`, `img/cara-main-pc.webp`.

**Jangan deploy folder separuh.** Baca `LIVE.md` bahagian Landing dan `docs/handover-landing-timpa-deploy-29nov.md` dahulu. Ambil zip source live daripada Netlify sebagai asas.
