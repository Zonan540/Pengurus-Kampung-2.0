# Handover landing: badge MakaKami, carousel launch, deploy tertimpa (27 dan 29 Nov 2026)

> Nota repo baharu (2 Dis): sumber landing kini dalam `landing/sumber/` repo ini. Semakan 2 Dis: salinan folder deploy `pwa-full-game/landing/` lapuk dan privasi live ada seksyen Video; lihat `LIVE.md` sebelum deploy.

Untuk dikongsi dengan chat/sesi lain. Baca ini SEBELUM deploy apa-apa ke tapak `pengurus-kampung-landing`.

## Amaran penting: deploy landing boleh menimpa kerja sesi lain
- Tiap sesi Claude ada ruang kerja sendiri. `/home/claude/rd/` ialah sumber landing HANYA dalam sesi yang membinanya. Sesi lain tak nampak fail itu.
- 29 Nov 16:39 MYT sesi lain deploy `index.html` (entri changelog 2.13.1) daripada salinan landing LAMA. Ia menimpa slash harga RM15/RM9, badge MakaKami, bahagian video "cara main", pautan sosial dan reka bentuk v3.3.
- Dibaiki 29 Nov ~17:00: deploy `6b0be78cbd6040db0d9c66f0` (binaan penuh terkini + entri 2.13.1 dikekalkan). Netlify sahkan ia deploy semasa.
- Peraturan: JANGAN bina landing daripada ingatan atau salinan lama. Ambil sumber dalam `landing/sumber/`, bina, dan deploy folder penuh. Kalau cuma tambah entri changelog, ubah `index.src.html` (bahagian Berita), bukan tulis semula `index.html`.
- Semak pasca-deploy: `get-project` Netlify untuk id deploy semasa. WebFetch pada domain utama boleh tunjuk versi lama (cache); guna permalink `https://<deployId>--pengurus-kampung-landing.netlify.app`.

## Sumber (`landing/sumber/`)
- `build_rd.py`: menjana `index.html` daripada `index.src.html` (kini baca fail di sebelah skrip, bukan `/home/claude/rd/`). Tulis `index.html` dan `pitch.txt` ke folder semasa.
- `index.src.html`: teks BM/EN. Bahagian Berita dan changelog (entri baharu diletak paling atas; kini 2.13.1 29 Nov, 2.13 24 Nov, 2.12 23 Nov).
- `home.css`, `app.js` (jadi `home.js` dalam folder deploy).
- TIDAK dalam `sumber/` (binari): `img/*.webp`, `fonts/*.woff2`. Salinan 26 Nov dalam `pwa-full-game/landing/` ada kelima-lima fon dan enam tangkapan skrin, `pk-emblem-sm.webp`, `tbpm.webp` dan `icon.png`, tetapi TIDAK ada `img/pengurus.webp` (maskot hero), `img/cara-main-phone.webp` dan `img/cara-main-pc.webp` (poster video), yang diperlukan oleh binaan semasa. Folder deploy asal ada `_headers`, `style.css`, subhalaman `privasi/`, `bayaran-balik/`, `hubungi/`, `terima-kasih/`. Kalau ruang kerja baharu tiada fail ini, JANGAN deploy folder separuh. Minta Zonan sediakan zip folder deploy, atau gunakan Netlify Deploys > rollback/publish deploy `6b0be78c…` sebagai asas.

## Yang ada dalam binaan live (deploy 6b0be78c)
- Tema navy dan emas v3.3/v3.4, maskot hero, slogan "Bina Pasukan. Cipta Legenda.", video cara main (YouTube unlisted `Qm4VGM7BSSc` PC, `gYA5rMOnETw` telefon).
- Slash harga: RM15 dicoret, RM9, "Harga pelancaran. Tamat 31 Dis 2026." Skrip kepala tukar kelas `reg` pada 2027-01-01 00:00 MYT; server (`pay.mts`) tukar caj sendiri.
- Badge MakaKami (`https://makakami.com.my/badge/pengurus-kampung-2.svg?theme=dark`, pautan `https://makakami.com.my/app/pengurus-kampung-2`) di dua tempat: baris hero sebelah "GAME PENGURUSAN KELAB BOLA SEPAK" (tinggi 54px) dan footer sebaris dengan logo PK dan TBPM (tinggi 64px). Kelas `.mkb`, `.kr`.
- Pautan sosial: YouTube TBPMalaysia, TikTok @zonan540, Threads @akmallradzi.

## Carousel "website dah launch" (27 Nov)
8 slaid 1080x1350 plus `kapsyen.txt`, dihantar sebagai zip dalam chat. Slaid: Dah Launch, Beli terus, Tiga langkah, Demo percuma, Apa kau dapat, Harga promosi, Kini di MakaKami (badge sebenar daripada tangkapan skrin Zonan, 184x61 dibesarkan), CTA dengan QR `?utm_source=kad`. Ikut "jangan dituntut" dalam `claude/promosi/pelan-siar-promo-26nov.md` (Project): tiada Mod Cabaran, Asia, iPhone. Fail sumber (HTML) tak disimpan.

## 10 screenshot game sebenar (26 Nov)
Zip Windows (1536x864) dan Phone (412x915), 10 frame setiap satu, dihantar dalam chat. Pelajaran jana: tutup laporan perlawanan terdahulu (`button[data-act=sumclose]` dan `closeModal`) sebelum `startLive`; guna butang `button[data-act=pause]`, bukan `LIVE.paused`; laju `LIVE.speed` kira-kira 70 ms sesaat tick.

## Seterusnya
- Senarai semak 1 Jan 2027 (dalam `claude/handover-harga-slash-26nov.md`, Project).
- Jika sesi lain mahu ubah landing, minta ia baca dokumen ini dahulu.
