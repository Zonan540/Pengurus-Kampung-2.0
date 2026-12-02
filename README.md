# Pengurus Kampung

Game pengurusan bola sepak berasaskan teks, kelab daerah Malaysia rekaan, oleh The Blue Podcast Malaysia. Dijual di https://pengurus-kampung.com. Repo ini ialah satu-satunya tempat kod, dokumen dan sejarah kerja.

**Baca `LIVE.md` dahulu.** Ia sumber rasmi untuk apa yang sedang live (deploy, cap PWA, cara deploy).

## Peta folder

| Folder / fail | Isi |
| --- | --- |
| `LIVE.md` | Apa yang live, id tapak Netlify, cara deploy, amaran. Kemas kini setiap deploy. |
| `pwa-full-game/game/` | Game PWA berlesen. `src/` sumber, `tools/` bina dan ujian, `netlify/` fungsi (lesen, bayaran Stripe, admin, statistik), `public/` hasil bina yang di-deploy. |
| `pwa-full-game/game/arkib/` | Patch lama 2.11.2 hingga 2.13.1, sejarah sahaja (lihat `BACA.md`). |
| `pwa-full-game/admin/` | PWA admin (tapak Netlify berasingan). |
| `pwa-full-game/landing-lama-JANGAN-DEPLOY/` | (cawangan `work-3.0`) Salinan folder deploy landing, **lapuk (snapshot 26 Nov)**. Pada `main` ia bernama `pwa-full-game/landing/`. Lihat `LIVE.md`. |
| `landing/sumber/` | Sumber landing terkini daripada Project (teks BM/EN, CSS, JS, skrip bina). |
| `pwa-full-game/itch/` | `BACA-DULU.txt` untuk zip itch.io (dibuang bersama 3.0). |
| `docs/` | Handover dan pelan semasa. |
| `arkib/v1/` | Versi 1.x lama (beta), tidak dibangunkan lagi. |

## Peraturan kerja
- Tiada deploy tanpa kebenaran jelas Zonan.
- `main` = apa yang terbukti dan live. Kerja belum terbukti (contoh 3.0) dalam cawangan `work-*`, digabung ke `main` hanya selepas deploy disahkan.
- Sebelum deploy game: bina, bandingkan cap PWA dengan `LIVE.md`. Kalau beza, berhenti.
- Komit dan push selepas setiap peringkat. Tiada rahsia dalam repo (token dan kunci API di Netlify sahaja).

## Bina dan ujian game
```
cd pwa-full-game/game
python3 tools/build.py          # mesti cetak: Versi 2.13.1 b2B05 pwa 6b4c34b16b36
node --experimental-strip-types --test test/lic.test.mts test/pay.test.mts test/stats.test.mts
```
Ujian pelayar (Playwright) ada dalam `tools/test_*.py`. Butiran lanjut: `pwa-full-game/README.md`.
