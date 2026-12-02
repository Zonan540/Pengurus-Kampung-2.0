# Status akhir PWA Full Game (22 Nov 2026, selepas Fasa 4)

Dokumen ini menggantikan bahagian `rancangan-v2.md` yang berbeza. Rancangan asal kekal sebagai rekod.

## Beza daripada rancangan asal
- **Admin:** bukan halaman baca sahaja. Ada stok kunci siap jana (50 awal, "Jana 20 kunci lagi", amaran <5), ambil kunci dengan WhatsApp Nickname, tab Dihantar dan Semua, Matikan/Pulihkan/Reset peranti. Skrip `pk_admin.py` tinggal sebagai sandaran.
- **Admin ialah PWA berasingan:** `pk-admin-zonan.netlify.app` (tapak Netlify lain). Sebab: service worker game menguasai seluruh origin dan merampas `/admin/`. `/admin/` dibuang dari tapak game. API dipanggil melalui proksi ke `/api/admin` tapak game. Token admin disimpan sekali per peranti (pilihan "Ingat peranti ini").
- **Pilot 3-5 pembeli:** dibatalkan oleh Zonan. Dia sendiri sudah uji di peranti sebenar (phone). Android/Windows pembeli sebenar belum diuji secara berasingan.
- **Mesej pembeli** guna alamat game tetap dan pautan README: `/readme/`.
- **README** ialah halaman di tapak game (`/readme/`), bukan fail dalam zip. SW tak merampasnya.
- Header keselamatan ditambah (nosniff, Referrer-Policy, X-Frame-Options SAMEORIGIN, Permissions-Policy). CSP tidak dipasang kerana game guna skrip sebaris.

## Ujian yang lulus
- 17 unit (lesen, stok, admin), 27+ PWA (termasuk kemas kini disekat semasa perlawanan), 24 pintu kunci, 14 GA4, UI admin, 3 README.
- Probe live tanpa token: GET -> 404, tiada token -> 401, JSON rosak/besar/jenis salah -> 400, kunci PK palsu -> 403, tiada kebocoran jejak tindanan. Tiada token atau kunci API dalam fail awam. Rate limit 429 diuji sebelum ini.
- Save: kemas kini, rollback, import dengan sandaran, revoked dan unknown tak memadam save.

## Belum diuji
iPhone/Safari, Firefox, `content://`, pemasangan Windows sebenar, acara GA4 sampai ke Realtime/DebugView, kuota localStorage dengan banyak slot, kunci itch yang dikembalikan wang (refund), skrin tactic/transfer/calendar, `pk_admin.py` pada PC Zonan, semakan notis privasi oleh peguam.

## Sebelum hantar kepada pembeli
- Domain akhir: kalau tukar ke domain sendiri, ubah `GAME_URL` dalam `tools/admin.html` dan bina semula admin; manifest dan simpanan pembeli terikat pada origin, jadi tukar domain bermakna simpanan pembeli tak ikut. Putuskan domain SEBELUM pembeli pertama.
- Product description itch: suruh baca README dahulu (pautan `/readme/`).
- Tandakan `license_activated` dan `career_new` sebagai key events dalam GA4.
- Matikan GA pada peranti sendiri: `localStorage.setItem('pk-noga','1')`.
