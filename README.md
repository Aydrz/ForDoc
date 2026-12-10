# ForDoc - Formal & Academic Document Production Engine + Study/PRD Partner

**ForDoc** adalah agent skill open-source yang menggabungkan mesin produksi dokumen formal/akademik native `.docx` & `.pdf` dengan alur pendamping tugas kuliah, coding, serta penyusunan dan eksekusi PRD proyek aplikasi.

Dirancang **universal dan dapat dikonfigurasi** untuk mahasiswa, peneliti, maupun profesional dari kampus atau instansi mana pun, tanpa data pribadi, tanpa logo institusi tertentu, bebas data karangan (*zero fabrication*), dan dilengkapi verifikasi **5-Tier QA**.

## Fitur Utama
- **Produksi Dokumen Formal & Akademik Native (`.docx` / `.pdf`):** Mendukung Makalah, Proposal, Laporan Praktikum, Laporan Magang/PKL, Skripsi/Tugas Akhir, Essay, Studi Kasus, hingga dokumen formal instansi menggunakan fitur semantik Word asli (Heading, Section Break, `w:titlePg`, native TOC, caption otomatis, dan hanging indent).
- **Standar Pengetikan Bawaan yang Dapat Disesuaikan:** Preset bawaan mengikuti kaidah penulisan karya ilmiah Indonesia umum (`A4`, margin `4-4-3-3 cm`, Times New Roman `12 pt`, spasi `2` isi / `1,5` Daftar Isi, listing kode Courier New `11 pt` `1` spasi), dan selalu mengutamakan pedoman resmi kampus atau rubrik pengguna bila berbeda.
- **Alur PRD & Eksekusi Proyek Aplikasi Kuliah:** Menyusun `PRD.md` ringkas 7 bagian sebelum coding besar, mengeksekusi bertahap per milestone tanpa `TODO`/stub, dan memverifikasi setiap Acceptance Criteria secara nyata.
- **Anti-Fabrikasi Ketat (`SOURCE_LOCK`):** Melarang AI mengarang sitasi, DOI, jurnal, angka statistik, nama dosen/pembimbing, nomor surat, atau hasil uji. Data yang belum tersedia ditandai jelas dengan placeholder `[DIISI PENGGUNA: ...]`.
- **5-Tier QA Terstruktur:** Audit berlapis mencakup Structural (OOXML/`w:titlePg`/TOC), Format, Content, Source (sitasi <-> Daftar Pustaka), dan Visual (inspeksi hasil render).

## Struktur Repositori
```text
ForDoc/
├── README.md
├── LICENSE
├── .gitignore
└── skills/
    └── ForDoc/
        ├── SKILL.md
        └── references/
            ├── document-types-and-qa.md
            ├── domain-protocols.md
            └── prd-template.md
```

## Cara Instalasi

### Opsi 1: Via `skills` CLI (Direkomendasikan)
```bash
npx skills add Aydrz/ForDoc
```

### Opsi 2: Manual ke Workspace atau Global Skills
Salin folder `skills/ForDoc` ke direktori skill AI coding assistant pilihanmu:
- **Antigravity (Global):** `%USERPROFILE%\.gemini\config\skills\ForDoc`
- **Workspace Project (`.agents`):** `<root-proyek>\.agents\skills\ForDoc`
- **Claude Code / Cursor / Windsurf:** `<root-proyek>\.claude\skills\ForDoc` atau arahkan aturan workspace ke `skills/ForDoc/SKILL.md`.

## Contoh Penggunaan
Cukup sebut **`ForDoc`** atau konteks dokumen/tugasmu di chat:
- *"Gunakan ForDoc untuk menyusun makalah .docx tentang Arsitektur Microservices dengan margin 4-4-3-3 cm dan Daftar Isi native Word."*
- *"Pakai ForDoc, buatkan PRD 7 bagian untuk tugas aplikasi manajemen inventaris berbasis web, lalu kita eksekusi per milestone."*
- *"Audit file laporan.docx ini dengan 5-Tier QA ForDoc dan perbaiki penomoran halaman awal bab (tengah bawah) vs halaman lanjutan (kanan atas)."*

## Kustomisasi Pedoman Kampus / Instansi
ForDoc sengaja tidak membawa nama, daftar dosen, maupun logo institusi mana pun. Jika kamu memiliki pedoman penulisan resmi atau logo kampus/instansi sendiri:
1. Lampirkan file pedoman atau sebutkan aturan khusus (misal margin, ukuran logo sampul, gaya sitasi APA/IEEE, atau struktur bab) di awal prompt.
2. Pedoman resmi dari pengguna selalu menjadi prioritas tertinggi dan mengalahkan preset bawaan ForDoc.

## Lisensi
Dirilis di bawah **MIT License**. Lihat [LICENSE](LICENSE).
