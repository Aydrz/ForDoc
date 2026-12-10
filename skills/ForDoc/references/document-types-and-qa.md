# ForDoc Reference - Struktur Jenis Dokumen & Rubrik 5-Tier QA

## 1. Template Generik Laporan Magang / PKL (Configurable)
Gunakan urutan ini hanya sebagai kerangka awal apabila institusi pengguna belum memberikan template khusus:
1. **Bagian Awal:** Sampul Luar & Dalam (tanpa nomor) -> Lembar Pengesahan (`i`) -> Pernyataan Keaslian (`ii`) -> Kata Pengantar (`iii`) -> Daftar Isi (`iv`, 1,5 spasi) -> Daftar Gambar (`v`) -> Daftar Tabel (`vi`).
2. **BAB I PENDAHULUAN:** Latar Belakang, Rumusan/Alasan Pemilihan Topik, Ruang Lingkup, Tujuan dan Manfaat, Sistematika Penulisan.
3. **BAB II GAMBARAN UMUM & ANALISIS:** Profil Lokasi/Instansi, Metode Pengumpulan Data, Analisis Sistem/Prosedur Berjalan, Identifikasi Masalah, Solusi yang Diusulkan.
4. **BAB III PERANCANGAN & IMPLEMENTASI:** Arsitektur/Model Sistem (DFD/UML), Perancangan Basis Data (ERD/Relasi/Kamus Data), Perancangan Antarmuka, Hasil Implementasi & Laporan/Output Sistem.
5. **BAB IV PENUTUP:** Kesimpulan (menjawab tujuan 1:1) dan Saran.
6. **DAFTAR PUSTAKA & LAMPIRAN:** Surat pengantar/balasan, log aktivitas, kartu bimbingan, atau lampiran teknis lain (semua dokumen fisik diisi/dilampirkan pengguna).

## 2. Daftar Periksa Teknis OOXML (`.docx`)
- **Heading Semantik:** Gunakan style `Heading 1`, `Heading 2`, `Heading 3` agar Daftar Isi otomatis terbaca di Microsoft Word / LibreOffice Writer.
- **Section Break & `w:titlePg`:** Setiap pergantian Bab menggunakan Section Break (`nextPage`) dengan `<w:titlePg/>` agar halaman awal Bab menempatkan nomor halaman di tengah bawah, sedangkan halaman lanjutan di pojok kanan atas.
- **Native TOC & Caption:** Sisipkan field TOC `{ TOC \o "1-3" \h \z \u }` dan nomor halaman native `PAGE`; dilarang mengetik titik-titik Daftar Isi secara manual.
- **Tanpa Enter Kosong Berulang:** Atur jarak antar paragraf/bab lewat `space_before` / `space_after` dan page/section break, bukan menekan Enter berkali-kali.

## 3. Rubrik 5-Tier QA (Wajib Sebelum Penyerahan)
1. **Tier 1 - Structural:** XML valid, Heading semantik utuh, section break & `w:titlePg` benar, TOC native valid.
2. **Tier 2 - Format:** Ukuran kertas, margin (`4-4-3-3 cm` atau sesuai pedoman), font, spasi isi vs spasi khusus, indent `1,27 cm`, posisi caption Tabel (atas) & Gambar (bawah).
3. **Tier 3 - Content:** Seluruh bab/subbab permintaan soal terpenuhi, koherensi Masalah -> Tujuan -> Pembahasan -> Kesimpulan terjaga, nol placeholder yang terlewat tanpa label jelas.
4. **Tier 4 - Source:** Setiap sitasi di teks muncul di Daftar Pustaka dan sebaliknya, nol referensi/angka karangan (`SOURCE_LOCK`).
5. **Tier 5 - Visual:** Konversi ke PDF/PNG dan periksa visual halaman demi halaman untuk memastikan tidak ada tabel terpotong, judul yatim (*orphan heading*), atau gambar pecah. Bila tool render tidak tersedia, tulis eksplisit `VISUAL_QA = NOT_AVAILABLE`.
