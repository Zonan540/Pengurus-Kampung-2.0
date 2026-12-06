# LIVE.md: apa yang sedang live (kemas kini setiap kali deploy)

Kemas kini terakhir: 6 Dis 2026 (landing di-deploy). Repo rasmi: `Zonan540/Pengurus-Kampung-2.0` (mulai 2 Dis 2026). Repo lama `Zonan540/pengurus-kampung` tidak lagi digunakan untuk kerja baharu (lihat bahagian akhir).
Peraturan: sebelum deploy, baca fail ini. Selepas deploy, kemas kini jadual di bawah dalam komit yang sama atau sebaik selepasnya.

## Game (PWA + fungsi lesen, bayaran, admin API)
- Tapak Netlify: `pengurus-kampung-full-game`, id `55686e93-4cdc-449c-962e-c200abf1c4aa`
- Deploy semasa: `6b155d98dd6e40a0416bae05` (6 Dis 2026, ~21:15 MYT). Rollback TIDAK selamat (2.13.2 tolak simpanan 3.0): baiki ke depan. Deploy lama: `6b10d16a96fdf9619ccfc0e4` (2.13.2).
- Versi: Versi 3.0, build b3001, cap PWA `2bb6b111dde8` (disahkan pada permalink `/version.json`)
- Sumber: cawangan `main`, komit `70ea208` (work-3.0 digabung, fast-forward). Termasuk fungsi simpanan awan, main kawan dan tukar harga RM15 automatik 1 Jan 2027.
- Yang berubah: kad ulasan selepas satu musim dan butang Tulis ulasan (`tools/patch_2132.py`). Fungsi server tidak diubah. Rollback: `6b10babd311682093f315441` (2.13.1).
- **Sebelum deploy game, pastikan sumber masih ada `netlify/lib/inbox.mts`.** Cap PWA tak mengesan perubahan fungsi server, jadi bandingkan juga `netlify/` dengan `main`.

## Harga RM15
- Kod tukar harga automatik RM15 (00:00 MYT, 1 Jan 2027, `netlify/lib/pay.mts`) SUDAH di-deploy bersama game 3.0. Harga TIDAK berubah sebelum 1 Jan 2027: sekarang masih RM9. Landing masih paparkan harga lama; kemas kini landing menjelang tahun baru.

## Cara deploy game (disahkan 2 Dis)
1. `git worktree add /tmp/hf origin/main`
2. Dalam `/tmp/hf/pwa-full-game/game`: `python3 tools/build.py`. Semak cap PWA dalam output sama dengan jadual di atas, kecuali memang ada perubahan game.
3. Minta arahan daripada Netlify MCP `deploy-site`, jalankan `npx -y @netlify/mcp@latest --site-id ... --proxy-path ...` dalam folder tu.
4. Semak pada permalink `https://<deployId>--pengurus-kampung-full-game.netlify.app/version.json` (domain utama boleh tunjuk cache lama sehingga ~15 minit).
5. JANGAN letak symlink `node_modules` dalam folder deploy (zip gagal). Netlify pasang sendiri daripada `package.json`.

## JANGAN deploy game dari
- Cawangan `work-*` (termasuk `work-3.0` lama dalam repo lama, komit contoh `f4eb169`): ada kerja 3.0 (backend awan, dunia 120 kelab). Pada 2 Dis kesilapan ini berlaku sekali, dibetulkan dalam 5 minit.
- Repo lama `pengurus-kampung` dan semua cawangannya. Jangan deploy daripadanya.
- Kaedah semak: bina cawangan tu, bandingkan cap PWA dengan jadual. Kalau tak sama, berhenti.

## Landing (`pengurus-kampung.com`)
- Tapak Netlify: `pengurus-kampung-landing`, id `86f71d44-7644-488c-ab6e-45185296de61`
- Deploy semasa: `6b155e2e2283f960f108949c` (6 Dis 2026, malam). Rollback: `6b111a2da95b6f71f67fe448`.
- Yang berubah (6 Dis): dua video Cara main 3.0 (YouTube `jAY4elbhXQ4` PC, `_oVetQ7jfow` telefon), tarikh changelog 2026-12-06. Sebelum itu (3 Dis): testimoni empat pembeli ("Kata pemain", semua setuju), petikan pendek MRO bawah hero, baikan video "Cara main" yang tak boleh main.
- **Sumber lengkap: `landing/sumber/` pada `main` (komit `b7a32a1`).** Termasuk gambar, fon dan halaman polisi. Tak perlu muat turun zip daripada Netlify lagi.
- Ubah testimoni: senarai `TESTI` dalam `landing/sumber/build_rd.py` (petikan bawah hero = `TESTI[1]`). Ayat asal, ejaan sahaja, perlu persetujuan pemberi.
- Cara deploy: `sh landing/sumber/bina.sh <folder kosong>`, kemudian Netlify MCP `deploy-site` dan jalankan arahan `npx` dalam folder itu. Perlu izin Zonan (15 kredit).
- Sebelum deploy, semak deploy semasa di Netlify sama dengan di atas. Kalau lain, ada orang lain sudah deploy: berhenti dan ambil fail live dahulu.
- `pwa-full-game/landing/` dan `claude/landing-sumber/` dalam Project LAPUK. Jangan guna.

## Admin (PK Admin)
- Tapak Netlify: `pk-admin-zonan`, id `e760f8c9-07a8-47dc-8ec8-ff45d542c711`
- Deploy semasa (disemak 2 Dis): `6b0bf521756246da887e8ed6`, 29 Nov 17:49 MYT. Satu halaman berubah: `index.html`.
- Sumber: `pwa-full-game/game/tools/admin.html` dibina oleh `tools/build_admin.py`. Kerja `admin-inbox` (tab Inbox, live sejak 29 Nov) sudah digabung ke `main` pada 3 Dis.

## Tapak Netlify lain (bukan Pengurus Kampung utama)
- `pk-sales-1qzpv9wg` (id `14b2af1a-8d5b-42a0-acc7-ae0db29f8b00`): tapak jualan lama, deploy `6b0642af…`. Tak disentuh.
- `tool-cari-kerja` (id `34c7eb7f-9878-47ab-92a6-53ea06dce7e4`): alat cari kerja, projek berasingan.

## Cabang dalam repo ini (disemak 3 Dis 2026)
| Cabang | Guna | Deploy game live dari sini? |
|---|---|---|
| `main` | Apa yang live, ditambah baikan kecil menunggu deploy (lihat di atas). | Ya, selepas izin Zonan. |
| `work-3.0` | Satu-satunya cabang kerja 3.0. Gabung `main` ke dalamnya selepas `main` berubah. | Tidak, sehingga regresi 3.0 selesai dan Zonan beri izin. |
| `admin-inbox` | Sudah digabung ke `main` (3 Dis). Tiada kerja baharu. Boleh dipadam bila Zonan setuju. | Tidak. |

## Belum live (3.0)
- Cawangan `work-3.0`: dunia 120 kelab, Lembaga Pengarah, tiga mod cabaran, simpanan awan (klien dan server, had 4 MB), pratonton dalaman. Tiada deploy ke tapak live. Deploy hanya dengan kebenaran Zonan, selepas regresi 27 hingga 30 Dis.
- Diuji 3 Dis (`b79fb78`): 74 ujian unit; ujian pelayar utama; `tools/test_migrasi30.py` (save live 2.13.2 ke 3.0). Zonan lulus 5 senario simpanan awan di peranti sebenar (had 2 MB ketika itu).
- Cap PWA binaan `work-3.0` semasa `ccd7fd03861d`, BUKAN cap live `18acddca7498`. Kalau cap bukan live muncul semasa deploy game dari `main`, berhenti.
- Pada `work-3.0`, `pwa-full-game/landing/` dinamakan semula `landing-lama-JANGAN-DEPLOY/` (lihat `pwa-full-game/LANDING-BACA-DULU.md`). Sumber landing sebenar: `landing/sumber/` pada `main`.
- Sisa dijadualkan buang bersama 3.0: teks itch.io dalam `tools/pwa-gate.html` dan zip itch.

## Tapak ujian 3.0 (bukan live)
- Tapak Netlify: `pk-ujian-3-0`, id `e3ce9e42-fc70-45ef-b416-61946c3b3e13`, deploy `6b151f499c85b516c0be4be2` (6 Dis 2026, ~17:00 MYT; komit `635ee6d`, cap PWA `b1d3d06061ae`; deploy sebelum ini `6b11ec14…` komit `ccf2f72`). Dibuka kepada umum; game masih perlukan kunci.
- Deploy semula (perlu izin, 15 kredit): pada `work-3.0`, `python3 tools/build.py && python3 tools/build_ujian.py`, deploy folder `dist/ujian`.
- Had simpanan server di tapak ini ikut kod semasa (4 MB).

## Repo lama `Zonan540/pengurus-kampung`
`work-3.0` dan `admin-inbox` sudah dipindah ke repo ini (2 Dis 2026). Cawangan `v2.11` lama (versi 2.11 sebelum PWA) tidak dipindah; baki cawangan lama sudah disahkan terkandung dalam cawangan yang dipindah atau dalam `main`. Repo lama boleh di-archive oleh Zonan (Settings, Archive) selepas `LIVE.md` ini disahkan.
