# Pelan Versi 4.0: dunia 120 kelab, enam tahap (27 Nov 2026, malam)

Hasil grill dengan Zonan. Belum ada kod. Urutan kerja: 3.0 (live sebelum 31 Dis) → 3.1 (padang 3D) → 4.0 (dokumen ini). Tiada tarikh umum.

> Nota 2 Dis: sebahagian besar dunia 120 kelab sudah dibina dalam `work-3.0` (lihat `docs/handover-3.0-dunia120-status-2dis.md`), jadi dokumen ini kini rekod keputusan asal.

## Keputusan (semua disahkan Zonan)
- **Versi 4.0.** Simpanan lama kekal dalam dunia lama 60 kelab, tak dipindah. Hanya kerjaya baharu guna dunia baharu.
- **Enam tahap, setiap satu 20 kelab, jumlah 120**: Liga Amatur, Liga Kampung, Liga Daerah, Liga Negeri, Liga Kebangsaan, Liga Super (dari bawah ke atas). Liga Super juga 20 kelab (bukan 12 macam liga sebenar). Format musim sekarang (38 perlawanan) kekal kerana semua tahap 20 kelab.
- **60 kelab sedia ada kekal** nama dan tahap sama nama (Kampung, Negeri, Kebangsaan). **60 kelab baharu** dicipta untuk Liga Amatur (20), Liga Daerah (20), Liga Super (20).
- **Tempat mula**: Liga Amatur hingga Liga Kebangsaan boleh dipilih (100 kelab). Kelab Liga Super tak boleh dipilih terus.
- **Tawaran kontrak Liga Super**: skor reputasi pengurus (naik dengan kedudukan liga, gelaran, kenaikan divisyen, Piala FA, Asia; turun bila dipecat atau gagal). Tawaran hanya pada akhir musim dan hanya bila pengurus di Liga Kebangsaan dengan reputasi melepasi ambang; maksimum dua tawaran semusim; terima bermakna tinggalkan kelab lama.
- **Naik ke Liga Super**: dua laluan: kelab sendiri naik melalui naik turun biasa (2 naik, 2 turun antara Kebangsaan dan Super, bilangan sebenar semua tahap disemak dalam kod), atau terima tawaran kelab Super.
- **20 kelab Liga Super**: 12 inspirasi daripada kelab semasa (contoh Zonan: Terengganu → Penyu FC, Negeri Sembilan → Buffalo Souljah United, Brunei DPMM → Borneo Di Raja Rovers, Kuching City → Rejang Athletic, JDT → Jengking FC) ditambah 8 dihidupkan semula dengan nama baharu: Perlis, Perak, Pahang, MPPJ, NS Chempaka, TNB Kelantan, Felda United, dan PKNS (Zonan setuju PKNS; sejarah kelab belum aku semak).
- **Peraturan reka kelab**: semua nama baharu, tak sama dan tak terlalu dekat dengan nama sebenar; stadium dan lencana rekaan; warna jersi dekat semangat asal tapi tak sama persis. Kelab bubar dan kelab bekas Super ikut peraturan sama.
- **Piala FA**: semua 120 kelab masuk (bracket 128, dengan pusingan awal). **Asia**: empat teratas Liga Super dan juara Piala FA.
- **Duit dan pemain asing**: Liga Super paling kaya dan kuat. Pemain asing hanya di Liga Super dan Liga Kebangsaan dengan had; empat tahap bawah pemain Malaysia sahaja. **Kuota import (Zonan): 3 pemain Asia dan 3 bukan Asia.** Nombor gaji, belanjawan dan ganjaran ditetapkan melalui simulasi ekonomi.
- **Kelab Brunei** (Borneo Di Raja Rovers): kelab Liga Super tak boleh dipilih; pemainnya tak semestinya semua warganegara Brunei; tak dikira dalam cabaran Anak Tempatan kerana tiada negeri Malaysia.
- **Tiga Mod Cabaran** disetel semula guna simulasi, bukan tekaan. Jalan ke Asia mula dari Liga Kampung, bilangan musim ditentukan simulasi; slot Asia datang daripada Liga Super.

## Belum diputuskan atau perlu dibuat sebelum bina
- Skop kuota import: Liga Super sahaja atau Liga Super dan Liga Kebangsaan (Zonan jawab "ya" kepada asing di dua-dua tahap dengan had, kuota 3+3 belum dijelaskan skopnya).
- Sahkan senarai tepat 12 kelab Liga Super semasa daripada sumber rasmi MFL. Sumber berita (The Star, RTM, Berita Harian, 10 Julai 2026) kata 12 kelab, satu slot akhir ditunggu; jadual Wikipedia menyenaraikan 14 dan tak selari.
- Draf jadual 20 kelab Liga Super (nama, negeri, stadium rekaan, warna jersi) dan 40 kelab Amatur dan Daerah untuk dilulus Zonan sebelum kod disentuh.
- Ambang reputasi, simulasi ekonomi enam tahap, penyetelan semula tiga cabaran, bilangan sebenar naik turun semua tahap.
- Cabaran Anak Tempatan: kira kelab negeri merentas 120 kelab (had 3 kelab per negeri disemak semula).
- Kod: liga, ganjaran dan belanjawan ditulis untuk tiga tahap (`LG_NAME`, `RESERVE`, `PARACHUTE`, `PROMO` dan lain-lain), perlu dilebarkan kepada enam. Piala FA bermula R64 sekarang. Asia sekarang ambil empat teratas Liga Kebangsaan dan juara Piala FA (`asiaQualify`).
- Ukur saiz simpanan dan masa simulasi dunia 120 kelab (hampir dua kali ganda pemain).
