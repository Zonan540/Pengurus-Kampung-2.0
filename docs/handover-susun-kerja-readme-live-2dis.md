# Handover: README baharu live, audit dan susun repo (2 Dis 2026, ~15:00 MYT)

> Nota repo baharu (2 Dis, malam): kandungan di bawah ditulis untuk repo lama `Zonan540/pengurus-kampung`. Mulai 2 Dis semua kerja dalam `Zonan540/Pengurus-Kampung-2.0`; rujuk `LIVE.md` di akar untuk keadaan semasa. Salinan ini disimpan sebagai rekod.

Baca ini dahulu di chat baharu. Sambungan kepada `docs/handover-3.0-dunia120-status-2dis.md` (status 3.0). Dalam repo, `LIVE.md` di akar ialah sumber rasmi "apa yang live"; baca ia sebelum deploy apa-apa.

## Peraturan Zonan (kekal)
- Tiada deploy tanpa kebenaran jelas. Commit dan push ke GitHub selepas setiap peringkat. BM Malaysia, "aku"/"kau", pendirian jelas, laporan ringkas, tiada em dash dalam teks README. Grill dahulu bila keputusan milik dia.
- Promo (slaid, kapsyen, seksyen landing) ialah di luar sistem repo. Tak perlu disimpan dalam repo atau Project.
- itch.io: teks itch dalam game (skrin kunci `tools/pwa-gate.html`, zip) dibuang BERSAMA 3.0, bukan sekarang.
- Kredit Netlify masih lebih 1,000. Satu deploy produksi ~15 kredit.

## Apa dibuat hari ini
1. **README baharu mesra pemula** (`tools/readme.html`): tiga langkah mula (kunci dari WhatsApp dan e-mel), pasang ikon, 5 langkah "Kerjaya pertama kau", kotak merah "Buat sandaran selepas setiap musim" + tiga tangkapan skrin sebenar, soalan lazim, privasi ringkas + butiran dalam `<details>` (`id="privasi"` dikekalkan). Tiada itch.io. Ujian: `tools/test_readme.py` (17 lulus).
2. **Deploy README ke game live.** KESILAPAN dibaiki: deploy pertama tersilap guna kod `work-3.0` (cap PWA `3a97ef9f9e15`), padahal live asal dibina dari `hotfix-2.13.1` (cap `6b4c34b16b36`). Dibetulkan dengan deploy semula dari `hotfix-2.13.1` + README baharu. Deploy semasa game: `6b0fa51f292eb864c791dac8`, cap PWA `6b4c34b16b36`, hanya `/readme/` berbeza.
3. **Cawangan `hotfix-2.13.1` = apa yang live.** Komit `e1c3dd7` (README) dan seterusnya (LIVE.md). Bina cawangan ini mesti hasilkan cap `6b4c34b16b36`.
4. **`LIVE.md`** (sama pada `work-3.0` dan `hotfix-2.13.1`): deploy semasa game, landing dan admin, cara deploy, cawangan yang tak boleh dideploy, senarai padam cawangan.
5. **Audit dan susun:** README akar ditulis semula (peta folder); `readme-baru.html` pendua dibuang; `tools/patch_2112`, `212a/b/c`, `2131`, `213a/b/c` dan dua dokumen Fasa 4 dipindah ke `pwa-full-game/game/arkib/` (ada `BACA.md`). `patch_30*` dan `sim_*` kekal dalam `tools/`.

## Netlify (disemak 2 Dis, baca sahaja)
- Game `pengurus-kampung-full-game` `55686e93-4cdc-449c-962e-c200abf1c4aa`, deploy `6b0fa51f…`.
- Landing `pengurus-kampung-landing` `86f71d44-7644-488c-ab6e-45185296de61`, deploy `6b0bffb74b35c1bfc731f928` (29 Nov 18:34 MYT, `privasi/index.html` berubah). Nota lama sebut `6b0be78c…`; yang betul ialah `6b0bffb7…`.
- Admin `pk-admin-zonan` `e760f8c9-07a8-47dc-8ec8-ff45d542c711`, deploy `6b0bf521756246da887e8ed6` (29 Nov 17:49 MYT).
- Lain: `pk-sales-1qzpv9wg` (tapak jualan lama), `tool-cari-kerja` (projek berasingan).

## Keadaan git (repo lama, pada masa itu)
- `work-3.0` (kerja 3.0, belum live) bersih, semua dipush. `hotfix-2.13.1` (live) bersih.
- Cawangan dikekalkan: `main`, `hotfix-2.13.1`, `work-3.0`, `admin-inbox`, `v2.11`.
- **Belum dipadam (tugas Zonan di PC):** 22 cawangan lama. Sesi Claude disekat proksi (padam cawangan dan tag, melalui git dan API GitHub, semuanya 403). Semua disahkan terkandung dalam cawangan kekal, kecuali `admin-kunci-aktif` (tip `15032a3`) dan `work-admin-kad` (tip `046e2aa`) yang dinilai kandungannya sudah ada dalam `hotfix-2.13.1` tapi komit berbeza; simpan tag dulu kalau ragu.

## Pengajaran teknikal (elak ulang)
- Sebelum deploy game: bina cawangan yang dimaksudkan, bandingkan cap PWA dengan `LIVE.md`. Kalau beza, berhenti.
- Jangan letak symlink `node_modules` dalam folder deploy (zip gagal).
- Selepas `git push`, `origin/<cawangan>` tempatan boleh lapuk; segarkan dengan `git fetch origin '+refs/heads/X:refs/remotes/origin/X'` sebelum buat worktree.
- Salinan repo dalam sesi sudah di-`--unshallow` hari ini, tapi sesi baharu mungkin cetek (`git fetch --unshallow`).
- WebFetch domain utama boleh tunjuk cache lama sehingga ~15 minit; semak pada permalink `https://<deployId>--<tapak>.netlify.app`.
- Deploy: Netlify MCP `deploy-site` beri arahan `npx -y @netlify/mcp@latest --site-id ... --proxy-path ...`, jalankan dalam `pwa-full-game/game` (dari worktree bersih). Token proksi sekali guna.

## Terbuka / langkah seterusnya
1. Zonan padam 22 cawangan lama (arahan dalam `LIVE.md` repo lama).
2. **Landing:** Netlify catat `privasi/index.html` berubah pada deploy `6b0bffb7`. Disemak lewat 2 Dis: sebabnya seksyen Video (YouTube `youtube-nocookie.com`) pada halaman privasi live; salinan dalam repo lapuk. Lihat `LIVE.md`.
3. Satu `LIVE.md` sahaja (pilihan): selesai dengan repo baharu (`LIVE.md` di akar `main`).
4. Tag deploy (`live-2.13.1`): perlu dipush dari PC Zonan.
5. 3.0: Zonan cuba pratonton dalaman di PC (Ahad 6 Dis), playtest manusia Jalan ke Asia dan Anak Tempatan, regresi akhir 27-30 Dis, kemudian minta izin deploy. Bersama 3.0: buang teks itch.io dalam `pwa-gate.html` dan zip itch; tukar QR kad ke pengurus-kampung.com.
