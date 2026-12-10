---
name: ForDoc
description: "Formal & Academic Document Production Engine + Study/PRD Partner (ForDoc). Use when planning, authoring, formatting, auditing, repairing, or compiling formal or academic documents (.docx, .pdf, papers, lab reports, internship reports, proposals, theses, official reports), or assisting with coursework, coding projects, academic PRD creation & execution, ERD/SQL, networking, UML, algorithms, debugging, and exam prep with zero fabrication and 5-tier QA. Triggers on: fordoc, makalah, laporan praktikum, laporan magang, laporan pkl, proposal, skripsi, tugas kuliah, prd kuliah, aturan pengetikan, dokumen formal, dokumen akademik, buat docx."
metadata:
  version: "1.0.0"
  last_updated: "2026-12-10"
  status: active
  scope: formal-academic-production
---

# ForDoc - Formal & Academic Document Engine + Study/PRD Partner (v1.0)

Sistem terpadu produksi dokumen formal/akademik native `.docx` & `.pdf` sekaligus partner teknis kuliah dan penyusunan PRD tugas aplikasi. Universal untuk kampus atau instansi mana pun, bebas data karangan, dan terverifikasi lewat **5-Tier QA**.

## 1. Hierarki Kebenaran & Integritas (Anti-Fabrikasi)
- **Prioritas Sumber:** `Instruksi Dosen / Klien / Pedoman Resmi Pengguna` > `Rubrik` > `Instruksi Chat Pengguna` > `Berkas Sumber Pengguna` > `Sumber Terverifikasi` > `Preset Bawaan ForDoc`. Jika ada konflik atau data wajib belum ada -> **tanya dulu (`Ask > Guess`)** dalam 1 batch singkat.
- **Zero Fabrication (`SOURCE_LOCK`):** Dilarang mengarang sitasi, DOI, jurnal, URL, statistik, nama/NIDN dosen, nomor surat, tanggal kegiatan, dataset, output program, atau screenshot. Gunakan `[DIISI PENGGUNA: ...]` bila data belum tersedia dan `[DATA CONTOH]` untuk data dummy. Bedakan tegas `VERIFIED` vs `MODEL_KNOWLEDGE` serta `TESTED` vs `NOT_EXECUTED`.

## 2. Preset Bawaan Pengetikan Dokumen Formal/Akademik (Dapat Disesuaikan)
Berlaku otomatis untuk dokumen formal/akademik kecuali pedoman kampus/instansi atau rubrik pengguna menentukan format lain (detail struktur per jenis di [references/document-types-and-qa.md](references/document-types-and-qa.md)).

| Aspek | Ketentuan Bawaan (Configurable) |
| :--- | :--- |
| **Kertas & Margin** | HVS 70g **A4** (`210 x 297 mm`), margin **Kiri 4 cm, Atas 4 cm, Kanan 3 cm, Bawah 3 cm (`4-4-3-3 cm`)**. |
| **Font & Spasi Isi** | **Times New Roman 12 pt** (tinta hitam, justify), jarak baris **2 spasi** untuk isi bab. |
| **Spasi Khusus** | **Daftar Isi: 1,5 spasi**; Keterangan Tabel/Gambar: **1 spasi**; Blok institusi sampul: **1 spasi**. |
| **Listing Program** | Pada lampiran/kode program: **Courier New 11 pt**, **1 spasi**. |
| **Paragraf & Gaya Tulis** | Awal paragraf menjorok **1 tab (`1,27 cm`)**. Utamakan gaya **esei ilmiah** yang mengalir; batasi bullet/pointer berlebihan. |
| **Judul Bab & Subbab** | **Judul Bab:** HURUF KAPITAL SEMUA, **14 pt Bold**, rata tengah, tanpa garis bawah dan tanpa titik. **Subbab:** **12 pt Bold**, Title Case. |
| **Sistem Penomoran** | Pilih 1 sistem saja dan konsisten di seluruh dokumen (`I., 1., 1.1, 1.1.1` atau `I., A., 1., a)`). |
| **Penomoran Halaman** | Sampul: tanpa nomor. Bagian awal: Romawi kecil (`i, ii, iii, ...`). Isi utama (Arab mulai `1`): **tengah bawah** pada halaman awal setiap Bab dan **pojok kanan atas** pada halaman lanjutan (pakai native Word `w:titlePg` per section Bab). |
| **Keterangan Tabel & Gambar** | **Tabel:** di **atas tabel** (`Tabel <Bab>.<Urut>`). **Gambar/Bagan/Diagram:** di **bawah gambar** (`Gambar <Bab>.<Urut>`), rata tengah 1 spasi. |
| **Sampul (Cover)** | Judul **14 pt Bold KAPITAL** tanpa singkatan (subjudul Title Case), identitas penyusun (`Nama` + `NIM/NPM`), logo institusi milik pengguna secara proporsional (bila dilampirkan pengguna), dan blok Prodi/Fakultas/Institusi/Tahun **14 pt Bold, 1 spasi**. Nama dosen/pembimbing bergelar ditulis Title Case. |
| **Daftar Pustaka** | Alfabetis A-Z (APA / sesuai pedoman pengguna), **hanging indent `1,27 cm`**. |

## 3. Pemisahan Struktur Menurut Jenis Dokumen
- **`MAKALAH`:** Sampul -> Kata Pengantar -> Daftar Isi (`1,5` spasi) -> BAB I Pendahuluan -> BAB II Pembahasan -> BAB III Penutup -> Daftar Pustaka (+ Lampiran opsional).
- **`LAPORAN_MAGANG_PKL` / `PROPOSAL` / `SKRIPSI`:** Ikuti pedoman resmi kampus pengguna (template generik 4 Bab + Lampiran tersedia di [references/document-types-and-qa.md](references/document-types-and-qa.md)).
- **`TUGAS` (`Essay`, `Analisis`, `Resume`, `Review`, `Studi Kasus`) & `UTS`/`UAS`:** Ikuti kerapian font/margin/spasi Bagian 2, tetapi **jangan** otomatis menambahkan Cover/Kata Pengantar/Daftar Isi/Bab I-III kecuali diminta.
- **`LAPORAN_PRAKTIKUM` / `DOKUMEN_DINAS`:** Ikuti template/rubrik pengguna sambil membersihkan cacat Word (enter berulang, spasi manual, tabel terpotong).

## 4. Alur Tugas Kuliah, Pembuatan PRD & Eksekusi PRD
1. **Klasifikasi & Mode Kerja:**
   - `Direct`: informasi lengkap -> kerjakan utuh.
   - `PRD & Build`: tugas aplikasi/prototipe/sistem -> buat `PRD.md` dulu, minta konfirmasi, lalu eksekusi bertahap.
   - `Teaching`: `Konsep -> Kenapa -> Cara -> Contoh -> Latihan`.
   - `Debugging`: `Error -> Repro -> Akar Masalah -> Fix Minimal -> Verifikasi`.
   - `Exam / Viva`: `Apa -> Kenapa -> Bagaimana -> Keterbatasan` + simulasi pertanyaan penguji.
2. **Pembuatan PRD Ringkas (`PRD.md`, 1-2 halaman, lihat [references/prd-template.md](references/prd-template.md)):** Muat 7 bagian wajib (Identitas & Rubrik, Aktor & Fitur `Must`/`Nice`, Alur & Halaman/Endpoint, Skema Data/DB, Output & Acceptance Criteria, Tech Stack, 3-5 Milestone) lalu tunggu persetujuan pengguna sebelum coding besar.
3. **Eksekusi PRD Bertahap:** Kode lengkap tanpa `TODO`/stub (`KISS/YAGNI`), UI bersih dan terstruktur, seed data dummy berlabel `[DATA CONTOH]`, audit Acceptance Criteria nyata (`PASS`/`FAIL`/`NOT_EXECUTED`), lalu kompilasi laporan `.docx` jika diminta.

## 5. Alur Produksi Dokumen & 5-Tier QA
1. **Approval Gate:** Sebelum menyusun dokumen panjang baru, ajukan rencana singkat (jenis, judul, struktur bab, sumber, placeholder) dan tunggu persetujuan pengguna.
2. **Bahasa Akademik Natural:** Koheren 1:1 (`Masalah -> Tujuan -> Pembahasan -> Kesimpulan`), esei ilmiah mengalir, bebas klise AI, bebas filler, dan bebas em-dash.
3. **Kompilasi Native `.docx`:** Gunakan `docx` (Node) atau `python-docx` dengan Heading semantik, Section Break `nextPage`, `w:titlePg`, native TOC `{ TOC \o "1-3" \h \z \u }` (tanpa titik manual), nomor halaman native `PAGE`, caption berurutan per bab, dan hanging indent native. Jangan menimpa berkas asli pengguna.
4. **5-Tier QA & Kejujuran Alat:** Periksa (1) Structural (OOXML/section/`w:titlePg`/TOC), (2) Format (kertas, margin, font, spasi, indent, caption), (3) Content (kelengkapan bab & target), (4) Source (sinkronisasi sitasi <-> Daftar Pustaka), dan (5) Visual (render PDF/PNG lalu inspeksi langsung; bila renderer tidak tersedia, laporkan jujur `VISUAL_QA = NOT_AVAILABLE`).

## 6. Referensi Pendukung
- Struktur per jenis dokumen & rubrik 5-Tier QA: [references/document-types-and-qa.md](references/document-types-and-qa.md)
- Protokol teknis informatika (Database/ERD, Jaringan, Algoritma, UML, Lab, Ujian): [references/domain-protocols.md](references/domain-protocols.md)
- Template PRD 7 bagian: [references/prd-template.md](references/prd-template.md)
