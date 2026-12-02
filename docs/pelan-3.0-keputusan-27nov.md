# Pelan Versi 3.0: keputusan akhir selepas sesi grill (27 Nov 2026, lepas tengah malam)

Gantikan bahagian "Masih terbuka" dalam `claude/pelan-3.0-dan-handover-26nov.md` (dalam Project, tidak disalin ke repo). Bina bermula selepas semakan jualan 7 hari (Khamis 3 Dis); Zonan minta mula Jalan ke Asia lebih awal pada 27 Nov (lihat Kemajuan). Kerja kod berada dalam cawangan `work-3.0` repo lama `Zonan540/pengurus-kampung`; status terkini dalam `docs/handover-3.0-dunia120-status-2dis.md`.

## Kemajuan (kemas kini 27 Nov 2026, petang)
- **Jalan ke Asia: siap dibina dan diuji, belum deploy.** Cawangan GitHub `work-3.0` (dari `live-26nov`), commit `b4c087e` dan `0b2eef2`. Patch `game/tools/patch_30a.py` atas sumber 2.13, ujian `tools/test_30a.py` (20 semakan, lulus), 48 ujian unit lulus, simulasi `tools/sim_asia.py`.
- Keputusan Zonan 27 Nov: **7 musim** (bukan 5), hanya tempat Liga Juara Asia dikira. Tempat Liga Asia boleh ditambah kalau terlalu keras selepas Zonan main sendiri.
- Disahkan Zonan (Q7, 27 Nov): tinggalkan kelab dengan apa cara pun (dipecat, letak jawatan, berpindah, kontrak tamat) = cabaran gagal; lencana hanya bila menang; kalah dapat kad kongsi dan rekod "gagal" sahaja. Peraturan ini sama untuk semua cabaran.
- Kesukaran: 28 dunia dengan kelab diurus automatik (tiada pindahan) capai Asia 0 kali dalam 5 musim; had bawah sahaja. Perlu kalibrasi dengan pemain mahir atau bot aktif.
- SCHEMA 21. `VERSION` masih "Versi 2.13"; nota versi, teks privasi, README dan label 3.0 dikemas kini bila 3.0 siap. Jangan deploy sehingga semua siap dan Zonan setuju.
- **Great Escape: siap dibina dan diuji, belum deploy.** Commit `0d51368` pada `work-3.0`. Patch `tools/patch_30b.py`, ujian `tools/test_30b.py` (semua lulus), simulasi `tools/sim_escape.py`. Ujian 50 musim lulus semula (tiada ralat, tiada NaN, simpanan 872 KB, muat semula elok). `test_30a` dan 48 ujian unit lulus. `test_migrasi` dan `test_mod` gagal kerana skrip rujuk commit git lama yang tak wujud dalam klon ini; ia tak berkaitan dengan perubahan 3.0 dan belum dibetulkan.
- Cara Great Escape berfungsi: pemain tak pilih kelab. Game jalankan 20 pusingan Liga Kebangsaan tanpa pengguna, kemudian pemain ambil alih kelab tercorot (18 perlawanan berbaki). Jurang mata ke kedudukan 17 mesti 8 hingga 12; kalau dunia tak masuk julat, 20 pusingan dijana semula senyap (sehingga 25 kali, kemudian yang terdekat). Bajet kecemasan RM1.0 juta sekali (tambah bajet pindahan dan baki). Lindungan pecat sehingga pusingan 30. Keyakinan lembaga mula 60. Menang kalau tamat musim kedudukan 17 ke atas; tiga terbawah turun (disahkan dalam kod, kedudukan 18 hingga 20).
- Hasil simulasi Great Escape (40 dunia, seed 200 hingga 239, jurang 8-12): kelab tanpa pindahan menang 12%; bot yang beli pemain terbaik dengan bajet (tanpa runding, jadi lebih mudah daripada manusia) menang 30% pada bajet RM0.6 juta dan 32% pada RM1.0 juta. Jurang 6-10 dengan bajet RM1.5 juta terlalu mudah (bot 52%). Tuas jurang agak lemah kerana kelab tercorot dengan jurang besar biasanya kelab yang tak bernasib baik; bajet lebih berkesan. Zonan patut main sendiri untuk sahkan rasa kesukaran.
- Tetingkap pilihan selepas cabaran tamat di hujung musim (semua cabaran): Teruskan bersama kelab, Letak jawatan, atau Bersara (menang) / Game over (kalah). Tutup tetingkap tanpa pilih = Teruskan. Tak keluar kalau cabaran gagal sebab pemain tinggalkan kelab.
- **Anak Tempatan: siap dibina dan diuji, belum deploy.** Commit `9647326` dan `ba208b7` pada `work-3.0`. Patch `tools/patch_30c.py`, ujian `tools/test_30c.py` (semua lulus). Regresi lulus: `test_30a`, `test_30b`, `test_seq`, `test_pwa`, `test_50`, 48 ujian unit. Kerjaya biasa seed 5 selepas satu musim: jadual liga dan kiraan pemain sama persis dengan build sebelum patch.
- Cara Anak Tempatan berfungsi: anak tempatan = warganegara Malaysia (`nat==='MAS'`) yang `p.bp` sama dengan negeri kelab (negeri, bukan daerah). Medan `p.bp` sudah wujud, jadi tiada data pemain atau aliran PRNG baharu (ini menggantikan cadangan lama dalam pelan 26 Nov). Hari pertama, semua pemain bukan tempatan (skuad utama dan pelapis, termasuk import dan rakyat Malaysia kelahiran negeri lain) ditukar di tempat (id sama, jadi barisan tak rosak) dengan pemain tempatan baharu, kedudukan dan tahap setara. Hanya pada laluan cabaran. Selepas itu `canBuy` (beli, ejen bebas, Bosman) dan `loanRequest` sekat pemain bukan tempatan dengan mesej "Bukan anak tempatan {negeri}"; pelapis akademi kelab pengguna dipaksa `bp=negeri` tanpa panggilan R().
- Kunci negeri: **diturunkan dari 5 ke 3 kelab liga** atas arahan Zonan (27 Nov, 19:28; commit `ba208b7`). Hanya negeri dengan sekurang-kurangnya 3 kelab liga dalam dunia itu boleh dipilih; kelab lain dipapar tapi dikunci dengan sebab "Negeri ini ada kurang 3 kelab liga". Sebab turun: bilangan kelab per negeri rawak, tak ikut saiz negeri sebenar (60 kelab diletak rawak; tak boleh diubah kerana benih kerjaya biasa mesti kekal). Ukuran 20 dunia: Selangor 5-8; Sarawak 3-6 (purata 4.9); Negeri Sembilan 3-7 (4.7); Terengganu 3-6 (4.2); Perlis tepat 3; Melaka 1-2; Pulau Pinang 1-2. Dengan had 5, Negeri Sembilan dan Terengganu terkunci dalam 12 daripada 20 dunia. Dengan had 3, hanya Melaka dan Pulau Pinang terkunci (kadang-kadang Johor, min 2). Bekalan: negeri 3 kelab ada kira-kira 70 pemain tempatan boleh dibeli; ujian Perlis (3 kelab) satu musim penuh lulus, skuad kekal 33/33 tempatan. Seed 5: 1 daripada 20 kelab Kampung terkunci. Peraturan (angka 3) ada dalam penerangan cabaran di skrin mula.
- Menang: juara Liga Kebangsaan (tier 1) dengan skuad 100% tempatan (skuad utama dan pelapis): lencana `chalnegeri` "Anak Tempatan", trofi, kad kongsi, tetingkap pilihan. Juara divisyen bawah: mesej inbox sahaja. Tiada tarikh akhir. Selepas menang, Teruskan angkat sekatan dan kerjaya sambung biasa; tetingkap pilihan beri amaran keputusan tidak boleh diundur.
- Butang "Lepaskan sekatan" di panel Utama (dengan pengesahan dan amaran tidak boleh diundur) tamatkan cabaran awal tanpa lencana; direkod "Ditamatkan" (kad kongsi tulis CABARAN DITAMATKAN). Tinggalkan kelab = gagal, kad dan rekod sahaja (Q7).
- Seterusnya: simpanan awan, multiplayer jika sempat, penutupan 3.0 (VERSION/BUILD/CACHE, Nota Versi, README, itch, privasi, regresi penuh). Selepas semuanya OK, commit ke GitHub (sudah dibuat untuk bahagian 1 hingga 3). Deploy hanya dengan kebenaran Zonan.
- Belum diukur: kesukaran sebenar Jalan ke Asia dan Great Escape untuk pemain manusia; Zonan patut main sendiri. Kesukaran Anak Tempatan juga belum diukur (kualiti pemain tempatan ganti dijana dari tahap lama, tapi bekalan pindahan terhad kepada satu negeri).

## Pakej dan harga
- Satu produk, satu kunci, tiada tier. Pembeli RM9 dapat 3.0 percuma.
- 3.0 mesti live sebelum 31 Dis 2026, supaya "RM15 sudah termasuk mod cabaran" benar bila harga naik pada 1 Jan 2027.
- Promosi tidak boleh menuntut Mod Cabaran, simpanan awan atau multiplayer selagi belum live.

## Mod Cabaran (dipilih semasa mula kerjaya baru, masuk pakej RM15)
Susunan bina: Jalan ke Asia, Great Escape, Anak Tempatan (ketiga-tiganya sudah dibina).

1. **Jalan ke Asia.** Mula dari Liga Kampung. Menang sebaik sahaja tempat Liga Juara Asia diperoleh pada akhir mana-mana musim dalam **7 musim**. Kalah kalau musim ke-7 habis tanpa tempat itu. Tak perlu main perlawanan Asia untuk menang. Juara Piala FA dikira layak.
2. **Great Escape.** Ambil alih kelab tercorot (automatik, pemain tak pilih) selepas **20 pusingan** (tinggal 18 perlawanan, maksimum 54 mata). Selamat = tamat di kedudukan 17 ke atas (disahkan dalam kod: kedudukan 18 hingga 20 turun). Tetingkap pindahan tutup pada pusingan 25, jadi masih terbuka lima pusingan; tetingkap kecemasan tak perlu. Bajet kecemasan sekali sahaja dari lembaga, mesej inbox hari pertama. Jurang ke zon selamat 8 hingga 12 mata dan bajet kecemasan RM1.0 juta, ditala dengan simulasi (sasaran 15 hingga 30% selamat; lihat Kemajuan untuk keputusan simulasi). Tuas: jurang mata dan saiz bajet, bukan kekuatan skuad. Lindungan pecat sehingga pusingan 30.
3. **Anak Tempatan.** Semua pemain dari negeri kelab (negeri sama, bukan daerah). Hanya negeri dengan sekurang-kurangnya 3 kelab liga boleh dipilih; negeri lain dikunci (kiraan ikut dunia, biasanya Melaka dan Pulau Pinang). Tiada tamat; lencana kalau juara Liga Kebangsaan dengan skuad 100% tempatan. Lihat Kemajuan untuk butiran sekatan dan tamat cabaran.
- Tamat cabaran (menang atau kalah) beri kad kongsi dan tetingkap pilihan (Teruskan, Letak jawatan, Bersara atau Game over). Lencana hanya bila menang. Dipecat dalam cabaran = cabaran kalah, cari kelab lain macam kerjaya biasa.
- Pelajaran enjin: tala dengan simulasi kitaran penuh, bukan purata liga sahaja (rujuk `claude/2.4/hasil-2.4.md` dalam Project, kelab naik taraf turun balik 58% sebelum `ENG.pb`, 39% selepas).

## Simpanan awan (pembeli minta)
- Mati lalai. Pemain tekan "Aktifkan simpanan awan" sekali, dengan nota ringkas tentang data dihantar. Teks privasi sekarang kata simpanan kekal dalam peranti, jadi teks privasi, README dan BACA-DULU mesti dikemas kini.
- Satu slot per kunci, kongsi sampai 3 peranti. Simpan pada akhir musim dan melalui butang manual. Checkpoint, bukan sync langsung; satu peranti aktif pada satu masa.
- Dua peranti tak sama atau kerjaya baru di peranti lain: game tunjuk kedua-dua (nama kelab, musim, tarikh), pemain pilih satu, yang satu lagi disimpan sebagai sandaran. Tak timpa senyap.
- Kunci dibatalkan (refund): akses awan mati serta-merta, data awan dipadam selepas 30 hari, simpanan peranti kekal dan boleh eksport `.pksave`.
- Kredit Netlify: bukan penghalang. Zonan ada 1600 kredit. Kiraan kasar Claude (bukan angka Netlify): satu simpanan 300 KB lebih kurang 0.006 kredit bandwidth. Kos Blobs sendiri belum disahkan.
- Fakta kadar: bandwidth 20 kredit per GB, web requests 2 kredit per 10 ribu, compute 10 kredit per GB-jam (netlify.com/pricing).
- SCHEMA naik. 3.0 tak boleh dibuka dalam 2.13; nota versi minta pemain eksport `.pksave` dulu.

## Multiplayer exhibition (dibina terakhir)
- Teaser "akan datang", tanpa tarikh dan tanpa angka versi. Tiada tangkapan skrin sehingga ia betul-betul jalan.
- Dua peranti, kod bilik 6 aksara, hidup 10 minit, sekali guna, tanpa 0/O/1/I. Persahabatan sahaja; tiada ranking, papan markah atau hadiah.
- Skuad: setiap pemain bawa skuad kerjaya atau pilih kelab lain dengan skuad asal game. Tiada handicap. Skrin pra-perlawanan tunjuk kekuatan kedua-dua pihak. Perlawanan tak kesan simpanan (tiada kecederaan, tiada keletihan).
- Taktik hanya sebelum perlawanan dan separuh masa. Enjin jalan pada setiap peranti dengan benih sama. Satu peranti putus: tunggu 60 saat di separuh masa, kemudian taktik terakhir ambil alih. Putus sebelum sepak mula: perlawanan batal tanpa kesan.
- Kedua-dua perlu kunci aktif dan versi sama. Idea tetamu dari demo sebagai corong jualan: selepas multiplayer stabil.
- Akhir perlawanan: tetingkap simpan kad PNG 1080x1350: skor, nama kelab dan tier, penjaring dengan minit, penguasaan, tembakan, tepat sasaran, xG, logo TBPM kecil.
- Perlu disahkan masa multiplayer mula: kedua-dua peranti hasilkan perlawanan sama dengan benih dan input sama (benar untuk ujian 2.13).
- Garis potong **24 Dis**: belum lulus ujian dua peranti, ia ditunda ke 3.1.

## Jadual cadangan
- 3 hingga 9 Dis: Jalan ke Asia (sudah siap dibina awal pada 27 Nov)
- 10 hingga 14 Dis: Great Escape (sudah siap dibina pada 27 Nov)
- 15 hingga 20 Dis: Anak Tempatan (sudah siap dibina pada 27 Nov)
- 21 hingga 26 Dis: simpanan awan, nota versi, teks privasi, README, BACA-DULU, ujian
- 27 hingga 30 Dis: buffer, deploy, semakan
- Multiplayer masuk ruang yang tinggal selepas 14 Dis, tiada ruang sendiri. Mod Cabaran dan simpanan awan tak boleh dikorbankan.

## Rujukan (dalam Project "Pengurus Kampung", tidak disalin ke repo)
- `claude/pelan-3.0-dan-handover-26nov.md` (pelan asal dan status sesi 26 Nov)
- `claude/handover-harga-slash-26nov.md` (harga RM9 sampai 31 Dis, RM15 automatik 1 Jan 2027)
