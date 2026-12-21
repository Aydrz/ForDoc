# ForDoc v0.1 - Cetak Biru Struktur per Kategori (Kuliah & Kantor)

Panduan struktur dokumen bawaan untuk dua kategori utama ForDoc. Pedoman resmi kampus, dosen, atau instansi pengguna selalu menimpa cetak biru bawaan ini.

## A. Kategori Kuliah / Akademik (`preset: akademik-id` atau `internasional-apa-ieee`)

### 1. Tugas Kuliah (`doc_type: tugas`)
- **Cakupan:** Essay, Analisis, Resume, Review Artikel, Studi Kasus, Jawaban UTS/UAS.
- **Struktur:** Judul ringkas + tabel identitas (`kv_table`: Mata Kuliah, Nama, NIM/NPM, Kelas, Tanggal) -> isi terstruktur memakai subjudul `Heading2` -> Daftar Pustaka bila ada sitasi.
- **Aturan Kunci:** Jangan menambahkan Sampul, Kata Pengantar, Daftar Isi, atau pemecahan `BAB I-III` kecuali diminta tertulis oleh soal atau pengguna.

### 2. Makalah (`doc_type: makalah`)
- **Struktur:**
  1. **Sampul (`cover`):** Judul 14 pt Bold KAPITAL tanpa singkatan, tujuan penyusunan, logo proporsional (jika dilampirkan pengguna), identitas penyusun (`Oleh:`), blok Prodi/Fakultas/Institusi/Tahun 14 pt Bold 1 spasi. Tanpa nomor halaman.
  2. **Bagian Awal (`front_matter`, nomor Romawi kecil `i, ii, ...` bawah rata tengah):** Kata Pengantar (blok tempat/tanggal, `Penulis,`, jarak tanda tangan `~54 pt`, dan nama penulis **rata kanan**) -> Daftar Isi (native field `{ TOC \o "1-3" \h \z \u }`, spasi `1,5`).
  3. **Isi Utama (`chapters`, angka Arab mulai `1`, seluruh halaman bawah rata tengah `footer_center`):**
     - `BAB I PENDAHULUAN` (1.1 Latar Belakang, 1.2 Rumusan Masalah, 1.3 Tujuan Penulisan)
     - `BAB II PEMBAHASAN` (subbab 2.1, 2.2, dst., gaya esei ilmiah mengalir)
     - `BAB III PENUTUP` (3.1 Kesimpulan menjawab tujuan 1:1, 3.2 Saran)
  4. **Daftar Pustaka (`references`):** Urut alfabetis A-Z, hanging indent `1,27 cm`.

### 3. Laporan Akademik (`doc_type: laporan`)
- **Cakupan:** Laporan Praktikum, Laporan Magang/PKL, Proposal, Skripsi/Tugas Akhir.
- **Struktur Generik Laporan Magang / PKL (bila kampus belum memberi template khusus):**
  1. **Bagian Awal (`lowerRoman`):** Sampul (tanpa nomor) -> Lembar Pengesahan (`i`) -> Pernyataan Keaslian (`ii`) -> Kata Pengantar (`iii`) -> Daftar Isi (`iv`, `1,5` spasi) -> Daftar Gambar (`v`) -> Daftar Tabel (`vi`).
  2. **BAB I PENDAHULUAN:** Latar Belakang, Rumusan Masalah, Batasan Masalah, Tujuan dan Manfaat, Sistematika Penulisan.
  3. **BAB II GAMBARAN UMUM & ANALISIS:** Profil Instansi/Objek, Metode Pengumpulan Data, Analisis Sistem/Prosedur Berjalan, Identifikasi Masalah, Usulan Solusi.
  4. **BAB III PERANCANGAN & IMPLEMENTASI:** Arsitektur/Diagram, Skema Basis Data, Antarmuka, Hasil Implementasi & Pengujian.
  5. **BAB IV PENUTUP:** Kesimpulan (1:1 dengan Tujuan) dan Saran.
  6. **DAFTAR PUSTAKA & LAMPIRAN:** Seluruh dokumen fisik/bukti lapangan ditandai `[DIISI PENGGUNA: ...]` bila belum dilampirkan.
- **Struktur Laporan Praktikum:** Identitas -> Tujuan -> Dasar Teori -> Alat & Bahan -> Langkah Kerja -> Hasil & Listing Kode (`Courier New 11 pt`, `1` spasi) -> Analisis -> Kesimpulan -> Daftar Pustaka.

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
