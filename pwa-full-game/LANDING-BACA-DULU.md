# Landing pengurus-kampung.com: BACA SEBELUM DEPLOY (29 Nov 2026)

Folder `landing-lama-JANGAN-DEPLOY/` ialah salinan LAMA (sebelum reka bentuk v3.3/v3.4). **Jangan deploy daripadanya.** Pada 29 Nov 16:39 deploy daripada salinan ini menimpa badge MakaKami, slash harga RM15/RM9, video cara main, maskot dan reka bentuk terkini. Ia disimpan sebagai sandaran sahaja: subhalaman (`privasi/`, `bayaran-balik/`, `hubungi/`, `terima-kasih/`), `_headers`, `style.css`, serta kod pengira lawatan dalam `home.js`.

## Di mana sumber landing sebenar
Sumber terkini ada dalam **Project "Pengurus Kampung" (claude.ai)**, folder `claude/landing-sumber/`:
- `build_rd.py`, `index.src.html`, `home.css`, `app.js` (jadi `home.js` dalam folder deploy).
- Panduan penuh: `claude/handover-landing-timpa-deploy-29nov.md`.
Gambar (`img/*.webp`) dan fon (`fonts/*.woff2`) TIDAK ada dalam Project mahupun repo ini, jadi folder deploy penuh tak boleh dibina semula tanpa zip folder deploy daripada Zonan. Jangan deploy folder separuh.

## Jurang yang dijumpai (29 Nov 2026)
Landing live (deploy `6b0be78c…`) tak ada **pengira lawatan sendiri** (`pkVisit`, POST ke `/api/stat` dengan `t:'visit'`). `home.js` live hanya panggil `/api/checkout`. Kod pengira ada dalam `landing-lama-JANGAN-DEPLOY/home.js` (blok pertama sebelum `// KONFIG`). Akibatnya jadual lawatan/klik Beli dalam tab Statistik PK Admin tak terima data baharu. GA4 masih jalan. Pembaikan: tambah blok itu ke `app.js` sumber, bina, dan deploy folder penuh. Belum dibuat.

## Peraturan
1. Jangan bina landing daripada ingatan atau salinan repo ini.
2. Kalau tambah changelog sahaja, ubah bahagian Berita dalam `index.src.html`, bina, deploy folder penuh.
3. Minta izin Zonan sebelum deploy apa-apa.
