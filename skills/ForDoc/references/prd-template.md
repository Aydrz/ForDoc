# Template PRD Ringkas 7 Bagian (ForDoc)

Gunakan template padat (1-2 halaman) ini untuk tugas kuliah atau proyek aplikasi sebelum mulai menulis kode besar:

## 1. Identitas & Syarat Wajib Soal/Rubrik
- **Nama Proyek / Aplikasi:** `[DIISI PENGGUNA]`
- **Mata Kuliah / Konteks:** `[DIISI PENGGUNA]`
- **Jenis:** `[Individu / Kelompok / UTS / UAS / Magang / Skripsi]`
- **Syarat Wajib Rubrik:** `[Misal: minimal 5 laporan cetak/PDF, autentikasi peran, database relasional]`

## 2. Aktor & Daftar Fitur (`Must` vs `Nice`)
- **Aktor:** `[Admin / Operator / Pengguna]`
- **Fitur Wajib (`Must`):**
  - `[Fitur inti 1 sesuai rubrik]`
  - `[Fitur inti 2 sesuai rubrik]`
- **Fitur Opsional (`Nice`):** `[Hanya dikerjakan jika fitur Must sudah 100% lulus uji]`

## 3. Alur Utama & Peta Halaman / Endpoint
- `[Login -> Dashboard -> Modul CRUD -> Filter/Pencarian -> Ekspor Laporan]`

## 4. Skema Data & Relasi Database
- Daftar tabel utama, Primary Key (`PK`), Foreign Key (`FK`), dan relasi (`1:N` / `N:M`).

## 5. Laporan / Output & Acceptance Criteria
- `[ ]` Seluruh CRUD berjalan normal beserta validasi input.
- `[ ]` Seluruh laporan/ekspor yang disyaratkan rubrik berfungsi tanpa error.
- `[ ]` Build, typecheck/lint, dan uji fungsional lulus `Exit Code 0`.

## 6. Tech Stack & Lingkungan Lokal
- Bahasa, framework, database, runtime lokal, dan struktur folder ringkas.

## 7. Urutan Milestone Eksekusi
- **M1:** Setup proyek, skema database, dan seed `[DATA CONTOH]`.
- **M2:** Fitur inti & autentikasi.
- **M3:** Modul laporan/output & polesan UI.
- **M4:** Pengujian Acceptance Criteria & paket dokumentasi penyerahan.
