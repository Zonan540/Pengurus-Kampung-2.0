# Fasa 4: GA4 + buang /admin/ lama (22 Nov 2026)

## Siap
- GA4 `G-ZQTG6J6DLL`, PWA sahaja (zip tiada skrip ini). Modul: `tools/pwa-ga.html` (disuntik dalam head bersama pintu kunci).
- 6 acara, semua bawa `game_version`, `platform` (android/ios/windows/mac/linux/other, kasar daripada UA), `display_mode` (app/browser):
  - `game_launch`: selepas pintu kunci lulus dan game bermula.
  - `license_activated`: selepas aktifkan berjaya. Param `key_src` = `wa` atau `itch`. Kunci tak dihantar.
  - `career_new`: kait pada `ACT.startgame`, hanya bila sebelum ini tiada kelab (bukan ambil kerja semula).
  - `season_complete`: kait pada `seasonEnd`, sekali setiap musim, param `season_no`.
  - `pwa_installed`: acara `appinstalled`.
  - `update_installed`: bendera `pk-upd` diset sebelum muat semula kemas kini; acara dihantar pada pelancaran seterusnya (beacon tak hilang kerana reload), bendera dibuang.
- Privasi: `send_page_view:false`, `allow_google_signals:false`, `allow_ad_personalization_signals:false`, `page_location` hanya `origin/`, tiada referrer. Tiada kunci, nama, nickname, token, atau simpanan. Kait ke game dalam try/catch; kod game tak diubah.
- Tidak dihantar dari `localhost`/`127.0.0.1`. Matikan GA pada peranti sendiri: `localStorage.setItem('pk-noga','1')` dalam konsol pelayar (untuk elak ujian Zonan mencemar data). Key events GA4 (tanda manual dalam GA): `license_activated`, `career_new`.
- `/admin/` lama dibuang dari tapak game (build.py tak salin lagi, header admin dibuang). Deploy 6b02db92: `/admin/` = 404 pada alamat deploy. Pintu admin tinggal satu: `pk-admin-zonan.netlify.app`.
- Pembetulan: templat mesej pembeli guna `GAME_URL` tetap (`https://pengurus-kampung-full-game.netlify.app/`), bukan `location.origin` (yang jadi alamat admin selepas pindah tapak).

## Ujian
- `tools/test_ga.py` 14 semakan lulus (urutan acara, sekali sahaja, tiada data peribadi, parameter dibenarkan sahaja, localhost senyap). test_pwa, test_gate, test_admin_ui masih 0 gagal.
- Live: deploy permalink ada GA + 404 untuk /admin/. Di domain utama, pelayar Zonan masih nampak versi lama kerana service worker lama (cache-first untuk /index.html); ia akan tawar banner "Kemas kini sedia" dan itu ujian kemas kini sebenar.

## Belum diuji
- Acara sebenar sampai ke GA4 (perlu tengok Realtime/DebugView selepas Zonan main di peranti dengan pk-noga tak diset).
- iPhone/Safari, Firefox.

## Seterusnya
Ujian keselamatan dan pemulihan save, README (nota privasi GA4), pilot 3-5 pembeli.
