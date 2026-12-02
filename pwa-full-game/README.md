# Pengurus Kampung Full Game (PWA + kunci lesen)

Sistem PWA berlesen Pengurus Kampung (game, fungsi lesen dan bayaran, admin, landing). Beta lama (Versi 1.x) ada dalam `../arkib/v1/`.

## Isi
| Folder | Isi |
| --- | --- |
| `game/` | Tapak game PWA. `src/index.src.html` = Pengurus Kampung 2.11.1 asal (SHA-256 `d13748f20a0ba229174c8630746abe7a9098dcbb04709792f1e6e37d94487642`, tak diubah). `tools/` = skrip bina, ujian, README pembeli. `netlify/` = fungsi lesen dan admin. `public/` = hasil bina yang di-deploy. |
| `admin/` | PWA admin berasingan (tapak Netlify lain) dan proksi `/api/admin`. Hasil bina `game/tools/build_admin.py`. |
| `itch/` | `BACA-DULU.txt` untuk zip itch.io. |
| `game/*.md` | Hasil Fasa 4 dan status akhir. Dokumen Fasa 0-3 ada dalam Claude Project "Pengurus Kampung" (`claude/pwa-full-game/`). |

## Bina dan uji (Pillow, Playwright, Node 22)
- `python3 game/tools/build.py` menjana `game/public/` (menegaskan SHA sumber).
- `python3 game/tools/build_admin.py` dan `test_admin_ui.py` menulis/membaca `/home/claude/pkadmin`; ubah laluan jika lokasi lain.
- Ujian: `node --experimental-strip-types --test game/test/lic.test.mts`; `python3 game/tools/test_pwa.py`, `test_gate.py`, `test_ga.py`, `test_readme.py`, `test_admin_ui.py`.

## Deploy
Netlify: game = projek "Pengurus Kampung Full Game", admin = `pk-admin-zonan`. Fungsi guna Netlify Blobs (store `licenses`).

## Rahsia (TIDAK ada dalam repo)
Pemboleh ubah persekitaran dalam Netlify, projek game sahaja: `ADMIN_TOKEN` (24 aksara ke atas), `ITCH_API_KEY`, `ITCH_GAME_ID`. Jangan commit token atau kunci API. Kunci lesen PK disimpan dalam Blobs, bukan dalam fail.
