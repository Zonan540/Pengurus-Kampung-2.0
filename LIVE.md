# LIVE.md: apa yang sedang live (kemas kini setiap kali deploy)

Kemas kini terakhir: 3 Dis 2026, 13:10 MYT. Repo rasmi: `Zonan540/Pengurus-Kampung-2.0` (mulai 2 Dis 2026). Repo lama `Zonan540/pengurus-kampung` tidak lagi digunakan untuk kerja baharu (lihat bahagian akhir).
Peraturan: sebelum deploy, baca fail ini. Selepas deploy, kemas kini jadual di bawah dalam komit yang sama atau sebaik selepasnya.

## Game (PWA + fungsi lesen, bayaran, admin API)
- Tapak Netlify: `pengurus-kampung-full-game`, id `55686e93-4cdc-449c-962e-c200abf1c4aa`
- Deploy semasa: `6b10d16a96fdf9619ccfc0e4` (3 Dis 2026, 10:18 MYT)
- Versi: Versi 2.13.2, build b2B06, cap PWA `18acddca7498` (semak `/version.json`)
- Sumber: cawangan `main` repo ini, komit `46c455c`.
- Yang berubah: kad ulasan selepas satu musim dan butang Tulis ulasan (`tools/patch_2132.py`). Fungsi server tidak diubah. Rollback: `6b10babd311682093f315441` (2.13.1).
- **Sebelum deploy game, pastikan sumber masih ada `netlify/lib/inbox.mts`.** Cap PWA tak mengesan perubahan fungsi server, jadi bandingkan juga `netlify/` dengan `main`.

## Dalam `main` tetapi BELUM di-deploy
- 3 Dis: tukar harga automatik RM15 (00:00 MYT, 1 Jan 2027) dan semakan jumlah bayaran dalam `netlify/lib/pay.mts`, dipindah dari `work-3.0`. Yang live sekarang masih caj RM9 tetap. Mesti di-deploy sebelum 31 Dis 2026. Cap PWA tak berubah. 61 ujian unit lulus.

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
- Deploy semasa (disemak di Netlify 2 Dis): `6b0bffb74b35c1bfc731f928`, 29 Nov 18:34 MYT. Ini LEBIH BARU daripada `6b0be78c…` dalam nota lama. Netlify catat satu halaman berubah: `privasi/index.html`. Sumber perubahan itu belum dipastikan ada dalam `claude/landing-sumber/`, jadi sebelum deploy landing, ambil dulu fail live daripada Netlify.
- Sumber terkini: `landing/sumber/` dalam repo ini (salinan `claude/landing-sumber/` Project). Baca `claude/handover-landing-timpa-deploy-29nov.md` sebelum deploy. Jangan deploy folder separuh.
- **Semakan 2 Dis (baca sahaja): `pwa-full-game/landing/` dalam repo LAPUK.** Ia ialah snapshot 26 Nov. Halaman `/privasi/` live ada seksyen Video (BM dan EN: video cara main dimainkan YouTube `youtube-nocookie.com`, tiada permintaan ke YouTube sebelum tekan main) yang tiada dalam repo. Repo juga tiada `youtube-nocookie` dalam `index.html` dan `home.js`, jadi bahagian video landing pun belum ada di sini.
- `claude/landing-sumber/` dalam Project tiada fail privasi; halaman polisi dijana oleh `build.py` yang tak ada dalam Project. JANGAN deploy landing daripada repo atau `build_rd.py` sahaja: seksyen Video pada privasi akan hilang.
- Sebelum deploy landing: Zonan muat turun zip source live (Netlify, Deploys, `6b0bffb7…`, Download files), Claude letak ke repo dan `claude/landing-sumber/`, baru bina dan deploy folder penuh.
- Dalam sumber tetapi BELUM di-deploy (3 Dis): bahagian testimoni (empat testimoni; persetujuan Amran belum disahkan) dan pembaikan video "Cara main" yang tak boleh main di live. `landing/sumber/` kini lengkap; bina dengan `sh landing/sumber/bina.sh <folder>`.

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
- Tapak Netlify: `pk-ujian-3-0`, id `e3ce9e42-fc70-45ef-b416-61946c3b3e13`, deploy `6b10e1f3d030be7008b1d64e` (3 Dis). Dibuka kepada umum; game masih perlukan kunci.
- Deploy semula (perlu izin, 15 kredit): pada `work-3.0`, `python3 tools/build.py && python3 tools/build_ujian.py`, deploy folder `dist/ujian`.
- Tapak ini masih guna had awan 2 MB sehingga deploy semula.

## Repo lama `Zonan540/pengurus-kampung`
`work-3.0` dan `admin-inbox` sudah dipindah ke repo ini (2 Dis 2026). Cawangan `v2.11` lama (versi 2.11 sebelum PWA) tidak dipindah; baki cawangan lama sudah disahkan terkandung dalam cawangan yang dipindah atau dalam `main`. Repo lama boleh di-archive oleh Zonan (Settings, Archive) selepas `LIVE.md` ini disahkan.
