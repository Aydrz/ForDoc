# ForDoc v0.2 - Cetak Biru Struktur per Kategori (Kuliah & Kantor)

Panduan struktur dokumen bawaan untuk dua kategori utama ForDoc. Pedoman resmi kampus, dosen, atau instansi pengguna selalu menimpa cetak biru bawaan ini. Lihat kaidah bahasa ilmiah, PUEBI/EYD, kutipan, dan catatan kaki pada [indonesian-academic-writing-rules.md](indonesian-academic-writing-rules.md).

## A. Kategori Kuliah / Akademik (`preset: akademik-id`, `artikel-jurnal-id`, `pascasarjana-b5-id`, atau `internasional-apa-ieee`)

### 1. Tugas Kuliah (`doc_type: tugas`)
- **Cakupan:** Essay, Analisis, Resume, Review Artikel, Studi Kasus, Jawaban UTS/UAS.
- **Struktur:** Judul ringkas + tabel identitas (`kv_table`: Mata Kuliah, Nama, NIM/NPM, Kelas, Tanggal) -> isi terstruktur memakai subjudul `Heading2` -> Daftar Pustaka bila ada sitasi.
- **Aturan Kunci:** Jangan menambahkan Sampul, Kata Pengantar, Daftar Isi, atau pemecahan `BAB I-III` kecuali diminta tertulis oleh soal atau pengguna.

### 2. Makalah (`doc_type: makalah`)
- **Ciri Umum:** Judul berbentuk frasa 5-15 kata tanpa titik akhir; bahasa lugas dan objektif (bebas `"saya"`/`"kami"` di isi); porsi kutipan langsung `<= 30%`; saran pada Penutup menyebut sasaran dan tindakan secara eksplisit. Berdasarkan penalaran, makalah dibedakan menjadi **deduktif** (kajian teoretis), **induktif** (data empiris), dan **campuran**; berdasarkan panjang, **makalah pendek (`<= 20` hlm)** boleh tanpa bab formal sedangkan **makalah panjang (`> 20` hlm)** memakai struktur Bab lengkap.
- **Preset Pilihan:** `akademik-id` (A4, `4-4-3-3 cm`, TNR 12 pt, 2 spasi, `footer_center`, APA) atau `pascasarjana-b5-id` (B5, `2,5 cm`, TNR 11 pt, 1,5 spasi, catatan kaki restart per bab, nomor halaman kanan atas & disembunyikan pada halaman awal bab).
- **Struktur:**
  1. **Sampul (`cover`):** Judul 14 pt Bold KAPITAL tanpa singkatan (nama Latin miring), tujuan penyusunan, logo proporsional (jika dilampirkan pengguna), identitas penyusun (`Oleh:`, nama lengkap tanpa gelar kesarjanaan + NIM/NPM, nama dosen pengampu bila diminta), blok Prodi/Fakultas/Institusi/Tahun 14 pt Bold 1 spasi. Tanpa nomor halaman.
  2. **Bagian Awal (`front_matter`, nomor Romawi kecil `i, ii, ...` bawah rata tengah):** Kata Pengantar (maksimal 2 halaman; blok tempat/tanggal, `Penulis,`, jarak tanda tangan `~54 pt`, dan nama penulis **rata kanan** via `{"type": "signature"}`) -> Daftar Isi (`is_toc: true`, native field `{ TOC \o "1-3" \h \z \u }`) -> Daftar Tabel (`is_lot: true`) & Daftar Gambar (`is_lof: true`) bila terdapat lebih dari satu tabel/gambar.
  3. **Isi Utama (`chapters`, angka Arab mulai `1`):**
     - `BAB I PENDAHULUAN` (1.1 Latar Belakang tanpa alasan pribadi, 1.2 Rumusan Masalah / Topik Bahasan, 1.3 Tujuan Penulisan)
     - `BAB II PEMBAHASAN` (subbab 2.1, 2.2, dst., menjawab rumusan masalah 1:1 dalam gaya esei ilmiah mengalir dengan kalimat topik dan bukti pendukung)
     - `BAB III PENUTUP` (3.1 Simpulan menjawab tujuan 1:1 dalam bentuk esei, 3.2 Saran konkret menyebut sasaran & tindakan)
  4. **Daftar Pustaka / Daftar Kepustakaan (`references` atau `references_grouped`):** Wajib 1:1 dengan sitasi/catatan kaki, tanpa gelar akademik pada nama penulis, urut alfabetis A-Z (abaikan `al-`), hanging indent `1,0-1,27 cm`.
  5. **Lampiran (opsional):** Data tambahan pendukung, tetap diberi nomor halaman lanjutan.

### 3. Artikel Ilmiah / Jurnal (`doc_type: artikel`, `preset: artikel-jurnal-id`)
- **Cakupan:** **Artikel Hasil Penelitian** (melaporkan hasil bersih, bukan perhitungan mentah) dan **Artikel Non-Penelitian / Konseptual** (menelaah konsep/prosedur/prinsip).
- **Aturan Kunci:** Tanpa halaman sampul terpisah dan tanpa pemecahan `BAB I-III` (gunakan subjudul bagian langsung tanpa nomor bab). Nama penulis ditulis **tanpa gelar akademik**, afiliasi dan surel di bawah nama atau catatan kaki halaman pertama.
- **Struktur Artikel Penelitian:** Judul (5-15 kata, informatif, tanpa titik) -> Identitas Penulis & Afiliasi -> **Abstrak** (`{"type": "abstract"}`: 1 paragraf, spasi `1,0`, 50-250 kata memuat masalah, tujuan, metode, hasil bersih + **Kata Kunci `3-5` istilah**; sertakan `ABSTRACT` + `Keywords` bila dwibahasa) -> Pendahuluan (kajian pustaka ringkas + rasional + tujuan) -> Metode -> Hasil dan Pembahasan (integrasikan temuan dengan teori/riset terdahulu) -> Simpulan (esei, bukan daftar numerik) dan Saran -> Daftar Pustaka.
- **Struktur Artikel Non-Penelitian:** Judul -> Penulis -> Abstrak & Kata Kunci -> Pendahuluan (menggiring pembaca ke topik + rumusan pokok bahasan) -> Bagian Inti (ditata menurut struktur *konseptual*, *prosedural*, atau *teoretik/prinsip*) -> Penutup -> Daftar Pustaka.

### 4. Laporan Akademik (`doc_type: laporan`)
- **Cakupan:** Laporan Praktikum, Laporan Magang/PKL, Proposal Penelitian, Skripsi, Tesis, Disertasi, dan Luaran Monograf (`paper: MONOGRAF`, `15,0 x 22,5 cm`).
- **Empat Varian Metodologi Penelitian:** Kuantitatif (hipotesis & pengujian statistik), Kualitatif (kehadiran peneliti, informan, keabsahan data), Pustaka/*Library Research* (sumber primer/sekunder & analisis teks), dan R&D (model pengembangan, validasi ahli, uji coba produk).
- **Struktur Generik Proposal / Skripsi / Tesis / Disertasi (bila kampus belum memberi template khusus):**
  1. **Bagian Awal (`lowerRoman`):** Sampul Luar/Dalam (tanpa nomor) -> Halaman Persetujuan Pembimbing/Promotor -> Halaman Pengesahan Penguji -> Pernyataan Keaslian bermaterai -> Pedoman Transliterasi (bila memuat istilah Arab) -> Abstrak (ID, EN, dan opsional AR; `<= 250 kata`, spasi `1,0`, 3-5 kata kunci) -> Kata Pengantar -> Daftar Isi (`is_toc: true`) -> Daftar Tabel (`is_lot: true`) -> Daftar Gambar (`is_lof: true`) -> Daftar Lampiran.
  2. **BAB I PENDAHULUAN:** Latar Belakang (kesenjangan harapan-kenyataan & perdebatan akademik), Identifikasi/Batasan Masalah, Rumusan Masalah, Tujuan dan Manfaat (teoretis & praktis), Roadmap / Kerangka Pemikiran (untuk riset lanjut), Sistematika Penulisan.
  3. **BAB II TINJAUAN PUSTAKA / GAMBARAN UMUM:** Penelitian Terdahulu (**mendialogkan antarargumen** untuk menegaskan kebaruan, bukan merangkum item satu per satu) dan Kerangka Teoretik (**alat analisis**, bukan sekadar definisi konseptual).
  4. **BAB III METODE / PERANCANGAN:** Pendekatan & jenis penelitian (operasional, bukan sekadar definisi buku teks), lokasi/sampel/subjek, variabel & instrumen, teknik pengumpulan & analisis data (atau arsitektur sistem), serta jadwal/outline (khusus Proposal).
  5. **BAB IV HASIL DAN PEMBAHASAN:** Temuan disusun selaras rumusan masalah dan dianalisis memakai kerangka teoretis.
  6. **BAB V PENUTUP:** Simpulan (1:1 dengan Tujuan), Implikasi Teoretik & Keterbatasan Studi (khusus Tesis/Disertasi), dan Saran/Rekomendasi.
  7. **BAGIAN AKHIR:** Glosarium (opsional), Daftar Pustaka / Daftar Kepustakaan (bisa diklasifikasikan via `references_grouped`), Lampiran (bernomor urut sesuai bahasan), dan Daftar Riwayat Hidup (bila diminta). Seluruh bukti/instrumen yang belum tersedia ditandai `[DIISI PENGGUNA: ...]`.
- **Struktur Laporan Praktikum:** Identitas -> Tujuan -> Dasar Teori -> Alat & Bahan -> Langkah Kerja -> Hasil & Listing Kode (`Courier New 11 pt`, `1` spasi) -> Analisis -> Simpulan -> Daftar Pustaka -> Lampiran.

---

## B. Kategori Kantor / Instansi / Bisnis (`preset: kantor-dinas-id` atau `kantor-f4-dinas`)

Semua dokumen kantor memakai tata letak rapi tanpa memaksakan Sampul akademik atau pemecahan `BAB I-III`, kecuali pada `Proposal Proyek` atau `Laporan Kegiatan` yang panjang.

### 4. Surat Resmi, Nota Dinas, Surat Tugas, Undangan, Surat Keterangan (`doc_type: kantor`)
- **Komponen Wajib:**
  1. **Kop Surat (`letterhead`):** Instansi/perusahaan, unit kerja, alamat & kontak, garis bawah ganda (`double`).
  2. **Kepala Surat:** Tempat & tanggal (kanan atas) atau judul tengah (untuk Nota Dinas / Surat Tugas / Surat Keterangan) + Nomor surat (`[DIISI PENGGUNA: Nomor Surat]`), Lampiran, Perihal/Hal (`meta_fields`).
  3. **Tujuan (`recipient`):** `Kepada Yth. ...` / `Yth. ...` di tempat.
  4. **Isi Surat:** Pembuka singkat -> pokok maksud/jadwal/penugasan (pakai `kv_table` bila memuat Hari/Tanggal/Waktu/Tempat) -> penutup formal.
  5. **Blok Tanda Tangan (`signatures`, 1 kolom kanan bawah):** Jabatan, ruang tanda tangan, Nama Lengkap bergelar (Bold + Garis Bawah), NIP/ID bila ada.

### 5. Berita Acara Serah Terima (BAST), Notulen Rapat, Memo Internal, SPPD (`doc_type: kantor`)
- **Komponen BAST:** Kop Surat -> Judul `BERITA ACARA SERAH TERIMA` + Nomor -> Identitas Pihak Pertama & Pihak Kedua (`kv_table`) -> Tabel rincian barang/pekerjaan (`table` dengan caption di atas tabel) -> Klausul penutup -> `signatures` **2 kolom sejajar** (Pihak Pertama kiri, Pihak Kedua kanan).
- **Komponen Notulen Rapat:** Judul + metadata rapat (`Tanggal`, `Waktu`, `Tempat`, `Pemimpin Rapat`, `Peserta`) -> Agenda & Ringkasan Pembahasan -> Tabel Tindak Lanjut (`Action Item`, `PIC`, `Tenggat`) -> Pengesahan pencatat/pimpinan.

### 6. Laporan Kerja / Progres, Proposal Proyek, SOP, KAK/TOR (`doc_type: kantor`)
- **Laporan Kerja / Progres:** Kop atau judul ringkas -> Ringkasan Eksekutif -> Capaian & Tabel Progres/KPI -> Kendala & Mitigasi -> Rencana Tindak Lanjut -> Blok Pengesahan.
- **SOP / Panduan Kerja:** Header kontrol dokumen (`Nomor SOP`, `Revisi`, `Tanggal Berlaku`, `Pemilik Proses`) -> Tujuan -> Ruang Lingkup -> Definisi -> Tabel Prosedur Langkah demi Langkah (`No`, `Tahap`, `Pelaksana`, `Output`, `Estimasi`) -> Pengesahan.
- **KAK / TOR / Proposal Proyek:** Latar Belakang -> Maksud & Tujuan -> Ruang Lingkup & Keluaran (*Deliverables*) -> Jadwal Pelaksanaan (`table`) -> Estimasi Anggaran/Sumber Daya (`[DIISI PENGGUNA]` bila belum ada) -> Penutup & Pengesahan.
