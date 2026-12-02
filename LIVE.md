# LIVE.md: apa yang sedang live (kemas kini setiap kali deploy)

Kemas kini terakhir: 2 Dis 2026, 19:20 MYT.
Peraturan: sebelum deploy, baca fail ini. Selepas deploy, kemas kini jadual di bawah dalam komit yang sama atau sebaik selepasnya.

## Game (PWA + fungsi lesen, bayaran, admin API)
- Tapak Netlify: `pengurus-kampung-full-game`, id `55686e93-4cdc-449c-962e-c200abf1c4aa`
- Deploy semasa: `6b0fa51f292eb864c791dac8` (2 Dis 2026, ~12:58 MYT)
- Versi: Versi 2.13.1, build b2B05, cap PWA `6b4c34b16b36` (semak `/version.json`)
- Sumber: cawangan `hotfix-2.13.1`, komit terkini cawangan itu. Satu cawangan, tiada tambahan.
- Yang berubah pada 2 Dis: `/readme/` sahaja (README mesra pemula, tiada itch.io). Cap PWA kekal sama dengan sebelum itu.
- Rollback sebelum README baharu: deploy sebelumnya ada cap PWA sama; ambil dari Netlify, Deploys.

## Cara deploy game (disahkan 2 Dis)
1. `git worktree add /tmp/hf origin/hotfix-2.13.1`
2. Dalam `pwa-full-game/game`: `python3 tools/build.py`. Semak cap PWA dalam output sama dengan jadual di atas, kecuali memang ada perubahan game.
3. Minta arahan daripada Netlify MCP `deploy-site`, jalankan `npx -y @netlify/mcp@latest --site-id ... --proxy-path ...` dalam folder tu.
4. Semak pada permalink `https://<deployId>--pengurus-kampung-full-game.netlify.app/version.json` (domain utama boleh tunjuk cache lama sehingga ~15 minit).
5. JANGAN letak symlink `node_modules` dalam folder deploy (zip gagal). Netlify pasang sendiri daripada `package.json`.

## JANGAN deploy game dari
- `work-3.0` atau komit mana-mana barisannya (contoh `f4eb169`): ada kerja 3.0 (backend awan, dunia 120 kelab). Pada 2 Dis kesilapan ini berlaku sekali, dibetulkan dalam 5 minit.
- Cawangan lama yang masih ada dalam GitHub dan perlu dipadam: lihat bahagian Pembersihan di bawah. Jangan deploy daripadanya.
- Kaedah semak: bina cawangan tu, bandingkan cap PWA dengan jadual. Kalau tak sama, berhenti.

## Landing (`pengurus-kampung.com`)
- Tapak Netlify: `pengurus-kampung-landing`, id `86f71d44-7644-488c-ab6e-45185296de61`
- Deploy semasa (disemak di Netlify 2 Dis): `6b0bffb74b35c1bfc731f928`, 29 Nov 18:34 MYT. Ini LEBIH BARU daripada `6b0be78c…` dalam nota lama. Netlify catat satu halaman berubah: `privasi/index.html`. Sumber perubahan itu belum dipastikan ada dalam `claude/landing-sumber/`, jadi sebelum deploy landing, ambil dulu fail live daripada Netlify.
- Sumber: Project docs `claude/landing-sumber/`. Baca `claude/handover-landing-timpa-deploy-29nov.md` sebelum deploy. Jangan deploy folder separuh.
- **Semakan 2 Dis (baca sahaja): salinan landing dalam repo LAPUK.** `pwa-full-game/landing/` ialah snapshot 26 Nov. Halaman `/privasi/` live ada seksyen Video (BM dan EN: video cara main dimainkan YouTube `youtube-nocookie.com`, tiada permintaan ke YouTube sebelum tekan main) yang tiada dalam repo. Repo juga tiada `youtube-nocookie` dalam `index.html` dan `home.js`, jadi bahagian video landing pun belum ada di sini.
- `claude/landing-sumber/` dalam Project tiada fail privasi; halaman polisi dijana oleh `build.py` yang tak ada dalam Project. JANGAN deploy landing daripada repo atau `build_rd.py` sahaja: seksyen Video pada privasi akan hilang.
- Sebelum deploy landing: Zonan muat turun zip source live (Netlify, Deploys, `6b0bffb7…`, Download files), Claude letak ke repo dan `claude/landing-sumber/`, baru bina dan deploy folder penuh.

## Admin (PK Admin)
- Tapak Netlify: `pk-admin-zonan`, id `e760f8c9-07a8-47dc-8ec8-ff45d542c711`
- Deploy semasa (disemak 2 Dis): `6b0bf521756246da887e8ed6`, 29 Nov 17:49 MYT. Satu halaman berubah: `index.html`.
- Sumber: `pwa-full-game/game/tools/admin.html` dibina oleh `tools/build_admin.py`. Cawangan admin dengan kerja terkini: `admin-inbox`.

## Tapak Netlify lain (bukan Pengurus Kampung utama)
- `pk-sales-1qzpv9wg` (id `14b2af1a-8d5b-42a0-acc7-ae0db29f8b00`): tapak jualan lama, deploy `6b0642af…`. Tak disentuh.
- `tool-cari-kerja` (id `34c7eb7f-9878-47ab-92a6-53ea06dce7e4`): alat cari kerja, projek berasingan.

## Belum live (3.0)
- Cawangan `work-3.0`: dunia 120 kelab, Lembaga Pengarah, mod cabaran, backend simpanan awan, pratonton dalaman. Tiada deploy 3.0. Deploy hanya dengan kebenaran Zonan, selepas regresi 27 hingga 30 Dis.
- Sisa dijadualkan buang bersama 3.0: teks itch.io dalam `tools/pwa-gate.html` dan zip itch.

## Pembersihan cawangan GitHub (2 Dis 2026)
Cawangan yang dikekalkan: `main`, `hotfix-2.13.1` (live), `work-3.0`, `admin-inbox`, `v2.11`.
Cawangan di bawah sudah disahkan terkandung dalam cawangan yang dikekalkan (atau kandungannya sudah ada di `hotfix-2.13.1`). Padam dari PC Zonan kerana sesi Claude tak dibenarkan padam cawangan jauh:
`git push origin --delete fasa-2-asas fasa-3-data fasa-4-ekonomi fasa-5-asia fasa-6-pindah fasa-7-main fasa-8-beta v2.6 v2.7 v2.7.1 v2.8 v2.9 v2.10 admin-dikongsi landing-stripe live-26nov pwa-full-game work-2.11.2 work-2.12 work-2.13 admin-kunci-aktif work-admin-kad`
Untuk `admin-kunci-aktif` (tip `15032a3`) dan `work-admin-kad` (tip `046e2aa`): kandungan ciri sudah ada dalam `hotfix-2.13.1` tapi komit tak sama. Kalau ragu, simpan tag dulu: `git tag arkib/admin-kunci-aktif 15032a3 && git push origin arkib/admin-kunci-aktif`.
