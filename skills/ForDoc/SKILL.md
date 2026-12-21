---
name: ForDoc
description: "Use when creating, formatting, auditing, or repairing formal, academic, or office documents (.docx or .pdf), including assignments (tugas), academic papers (makalah), lab/internship/thesis reports (laporan), official letters (surat resmi, nota dinas), handover minutes (BAST), work reports, proposals, or SOPs, or when fixing broken Word margins, spacing, headings, TOC, or page numbering."
metadata:
  version: "0.2.0"
  last_updated: "2026-12-21"
  status: active
  scope: formal-academic-office-documents
---

# ForDoc v0.2 - Formal, Academic & Office Document Engine

Mesin produksi, ekstraksi template, audit 5-Tier QA, dan perbaikan dokumen native `.docx` (dan `.pdf`) untuk kategori **Kuliah / Akademik** maupun **Kantor / Instansi / Bisnis**. Berjalan 100% lokal memakai skrip Python Standard Library (nol dependensi `pip` eksternal), bebas data karangan (`SOURCE_LOCK`), mendukung format inline (`*miring*`, `**tebal**`, `` `kode` ``, dan catatan kaki native `[^catatan]`), blok kutipan panjang (`blockquote`), blok abstrak & kata kunci (`abstract`), dan memakai preset modular.

**Batas Cakupan:** ForDoc fokus khusus pada dokumen formal/akademik/kantor. Untuk tugas pemrograman murni, perancangan ERD/jaringan/algoritma, atau debugging kode tanpa penyusunan dokumen, gunakan skill teknis yang sesuai terlebih dahulu, lalu kembali ke ForDoc saat menyusun laporannya.

## 1. Gerbang Tanya Kategori Wajib (Category Intake Gate)

**ATURAN KERAS:** Sebelum menulis draf atau menjalankan `build_docx.py`, periksa apakah permintaan pengguna SUDAH menyebut secara eksplisit **kategori (`Kuliah` vs `Kantor`)** DAN **jenis dokumen spesifiknya**.

Jika salah satu belum eksplisit, **BERHENTI dan tanya dulu dalam 1 pesan singkat** memakai struktur 2 kategori berikut (jangan melewati gerbang ini meski pengguna terburu-buru atau menyebut tenggat mepet):

```text
Sebelum menyusun dokumennya, jenis dokumen mana yang ingin dibuat?

A. Kategori Kuliah / Akademik:
   1. Tugas (Essay, Analisis, Resume, Review, Studi Kasus, UTS/UAS)
   2. Makalah (Sampul, Kata Pengantar, Daftar Isi 1,5, BAB I-III, Daftar Pustaka)
   3. Artikel Ilmiah / Jurnal (Judul 5-15 kata, Abstrak & Kata Kunci, Tanpa Bab, Daftar Pustaka)
   4. Laporan Akademik (Laporan Praktikum, Magang/PKL, Proposal, Skripsi, Tesis, Disertasi)

B. Kategori Kantor / Instansi / Bisnis:
   5. Surat & Naskah Dinas (Surat Resmi, Nota Dinas, Surat Tugas, Undangan, Surat Keterangan)
   6. Administrasi & Berita Acara (BAST, Berita Acara/Notulen Rapat, Memo Internal, SPPD)
   7. Laporan & Dokumen Kerja (Laporan Kegiatan/Progres, Proposal Proyek, SOP, KAK/TOR)

Sekalian infokan bila ada pedoman/template khusus, atau kita pakai preset bawaan ForDoc?
```

**Pengecualian:** Lewati gerbang ini HANYA jika pengguna sudah menyebut kategori dan jenisnya secara jelas sejak awal (misal: *"buatkan Makalah kuliah tentang..."* atau *"buatkan Nota Dinas kantor tentang..."*), lalu langsung lanjut ke pengumpulan data wajib yang kurang + Approval Gate singkat untuk dokumen panjang.

## 2. Integritas Sumber (`SOURCE_LOCK`) & Kontrak Provenance Ilmiah
- **Urutan Prioritas:** `Pedoman Resmi / Template Pengguna` > `Rubrik / Instruksi Klien atau Dosen` > `Instruksi Chat Pengguna` > `Berkas Sumber Pengguna` > `Sumber Terverifikasi` > `Preset Bawaan ForDoc`.
- **Anti-Fabrikasi Ketat:** Dilarang mengarang sitasi, nama penulis, tahun terbit, DOI, arXiv ID, tautan, angka statistik, nomor surat, identitas pejabat/dosen, tanggal kegiatan, atau hasil uji.
  - Data belum tersedia -> wajib tandai `[DIISI PENGGUNA: <nama kolom>]`.
  - Data contoh sementara -> wajib tandai `[DATA CONTOH]`.
  - Gambar/tangkapan layar belum ada -> wajib tandai `[SCREENSHOT REQUIRED: <isi yang diperlukan>]`.
- **Kontrak Sitasi Tingkat Klaim (Claim-Level Provenance):**
  - Bedakan **daftar kandidat sumber** dari **bukti terverifikasi**: jangan menyitir metode, temuan, atau angka statistik suatu paper hanya dari potongan hasil pencarian atau abstrak tanpa membaca teks/halaman sumbernya.
  - **Kutipan Langsung Utuh:** Kutip kalimat lengkap yang berdiri sendiri, jangan menjahit dua potongan terpisah menjadi satu kutipan, jangan menyamar parafrase sebagai kutipan langsung, dan cantumkan halaman (`hlm. N` / `p. N`) tepat setelah kutipan bila diketahui.
  - **Deduplikasi & Tautan Kanonis:** Bersihkan duplikat Daftar Pustaka berdasarkan DOI, arXiv ID, atau judul ternormalisasi sebelum kompilasi; utamakan tautan permanen terverifikasi (`https://doi.org/<doi>`, `https://www.alphaxiv.org/pdf/<id>`, `https://openalex.org/<id>`, `https://pubmed.ncbi.nlm.nih.gov/<pmid>/`).
  - **Hasil dari Eksekusi Nyata & Rujukan Float Eksplisit:** Setiap angka hasil uji pada tabel laporan harus berasal dari log/dataset nyata (atau bertanda `[DATA CONTOH]`), dan selalu rujuk tabel/gambar secara eksplisit dengan nomor (`Tabel 2.1`, `Gambar 2.1`) bukan sekadar *"tabel di bawah ini"* karena posisi float dapat bergeser lintas halaman.

| Alasan Keliru (Jangan Diikuti) | Fakta Wajib |
| :--- | :--- |
| "Pengguna minta cepat besok jam 8, langsung tulis saja tanpa tanya kategori." | Salah menebak `Laporan Kantor` vs `Laporan Kuliah` merusak seluruh struktur, kop, margin, dan nomor halaman. Tanya 1 batch hanya butuh 10 detik. |
| "Pengguna minta 3 jurnal terbaru, tulis saja yang mirip dari ingatan." | Sitasi karangan adalah cacat fatal. Verifikasi sumber nyata lewat pencarian/berkas pengguna, atau pasang `[DIISI PENGGUNA: Referensi terverifikasi]`. |
| "Dokumen formal/akademik tidak perlu `humanizer`, `antislop-copywriting`, atau `stop-slop`, yang penting struktur OOXML rapi." | Naskah formal yang penuh klise AI (*"di era digital..."*, *"bukan sekadar X, melainkan Y"*, triad mekanis, inflasi klaim, kata pengisi) langsung terbaca buatan mesin. Wajib jalankan `humanizer` (Bahasa Indonesia) + `antislop-copywriting` + `stop-slop` sebelum `build_docx.py`. |
| "Saya buat `.docx` pakai `python-docx` dari awal saja." | `python-docx` belum tentu terpasang dan rawan salah `w:titlePg`/TOC. Gunakan skrip bawaan `python scripts/build_docx.py` dan `python scripts/audit_docx.py`. |

## 2.5. Gerbang Wajib Bahasa Manusiawi (`humanizer` Indonesia + `antislop-copywriting` + `stop-slop`)

**ATURAN KERAS:** Sebelum menyusun berkas final `.docx` atau `.pdf`, setiap naskah prosa (akademik maupun kantor) **WAJIB** melewati tiga lapis penyuntingan dengan memuat skill berikut:

1. **Skill `humanizer` (Adaptasi Bahasa Indonesia Alami & Formal):**
   - Buang seluruh pola khas AI tanpa menghapus atau mengubah satu pun fakta, angka, kutipan, tanggal, maupun istilah teknis: kontras panggung (*"bukan sekadar X, melainkan Y"*), pembuka klise (*"di era modern/digital saat ini..."*), penutup dramatis satu kalimat, triad paksaan (selalu tiga poin/contoh sejajar), pemakaian em-dash atau en-dash, serta label tebal mekanis di setiap awal kalimat.
   - Tulis ulang dalam bahasa Indonesia formal yang wajar, lugas, sesuai PUEBI/KBBI, dengan variasi panjang kalimat yang natural seperti tulisan manusia.
2. **Skill `antislop-copywriting` (bersama inti `antislop` bila terpasang):**
   - Bersihkan judul, subbab, abstrak/ringkasan, dan penutup dari kosakata kosong AI (*"komprehensif"*, *"holistik"*, *"transformatif"*, *"sinergi"*, *"tonggak penting"*, *"lanskap"* abstrak) serta inflasi klaim tanpa bukti nyata.
   - Jangan menambah fakta/klaim baru saat menyunting (`SOURCE_LOCK`), dan jangan mensterilkan teks secara berlebihan hingga kehilangan kejelasan maksud penulis.
3. **Skill `stop-slop` (`https://github.com/hardikpandya/stop-slop`, wajib auto-update `sync_dir`):**
   - Pastikan setiap kalimat memiliki aktor jelas dengan suara aktif yang spesifik, hapus frasa pengantar basa-basi (*throat-clearing*), kata keterangan/penguat kosong, konstruksi kontras biner, maupun kalimat penutup bergaya kutipan (*quotables*).
   - Nilai naskah akhir memakai rubrik 5 dimensi `stop-slop` (*Directness, Rhythm, Trust, Authenticity, Density*): bila skor di bawah `35/50`, wajib revisi sebelum membangun `.docx`.
   - Skill `stop-slop` wajib didaftarkan ke manifes auto-update (`skill-sources.json` dengan `update_mode: sync_dir` ke `https://github.com/hardikpandya/stop-slop.git`) agar aturannya selalu mutakhir.

*(Jika salah satu skill belum terpasang di lingkungan pengguna, terapkan seluruh prinsip inti di atas secara manual dan laporkan secara jujur.)*

## 2.6. Bundel 6 Skill MIT & Kontrak Placeholder Tunggal

Pemasangan `npx skills add Aydrz/ForDoc` menyertakan **6 skill berlisensi MIT** yang ramping, bebas tumpang tindih, dan seluruhnya auto-update:

| Tahap | Skill Bundel | Fungsi Spesifik |
| :--- | :--- | :--- |
| **1. Gerbang, Struktur, & OOXML** | `ForDoc` | Intake `Kuliah` vs `Kantor`, 6 preset (`A4`/`B5`/`F4`/`Letter`/`MONOGRAF`), `SOURCE_LOCK`, kompilasi `.docx` native (`build_docx.py`) & audit 5-Tier QA (`audit_docx.py`). |
| **2. Cek Sumber Hidup & EYD V** | `naskah-id` (`scripts/openalex.py`, `scripts/periksa.py`) | Verifikasi DOI/referensi langsung ke OpenAlex & Crossref (`openalex.py cek\|daftar\|rujukan\|istilah`), cek EYD V/KBBI/pola AI lokal, dan diff pelestarian angka/sitasi (`periksa.py --banding asli.md draf.md`). |
| **3. Gerbang Prosa Anti-AI** | `humanizer`, `antislop`, `antislop-copywriting`, `stop-slop` | Hapus klise AI, buzzword, kontras panggung, em/en-dash, dan lolos rubrik `>= 35/50` (wajib untuk Kuliah maupun Kantor). |

- **Jalur Riset Ilmiah Gratis (Tanpa Akun Berbayar):** Untuk makalah, artikel jurnal, proposal, dan skripsi/tesis, utamakan sumber terbuka tanpa akun berbayar: jalankan `naskah-id/scripts/openalex.py` (`OpenAlex` + `Crossref` untuk pencarian, verifikasi DOI/daftar pustaka, dan format APA/IEEE/BibTeX), lalu padukan dengan plugin riset bawaan IDE bila terpasang (seperti plugin resmi **Scientific Literature** untuk `arXiv`, `Europe PMC`, `PubMed`, `paper-finder` unduh PDF full-text, dan `citation-checker`). Layanan berbayar/berkuota ketat (misal Consensus) bersifat opsional dan tidak diperlukan.
- **Kontrak Placeholder Tunggal:** Saat mengompilasi `.docx` lewat `ForDoc`, ubah seluruh penanda `[PERLU DATA: ...]` dan `[PERLU RUJUKAN: ...]` dari `naskah-id` menjadi `[DIISI PENGGUNA: ...]`. `audit_docx.py` tetap menangkap seluruh variasi tersebut sebagai placeholder belum tuntas agar tidak lolos ke berkas final.
- **Auto-Update Ganda:** Seluruh 5 skill pendamping (4 repo MIT) disinkronkan otomatis setiap minggu lewat `.github/workflows/sync-companion-skills.yml`, dan di lokal Karsa lewat `skill-sources.json` (`update_mode: sync_dir`) + `Update-Karsa.ps1`.

## 3. Preset Modular & Struktur per Kategori

Pilih preset sesuai kategori (detail lengkap struktur tiap jenis di [references/category-blueprints.md](references/category-blueprints.md)):

| Kategori | Jenis Dokumen | Preset Bawaan | Ciri Struktur Kunci |
| :--- | :--- | :--- | :--- |
| **Kuliah** | `Tugas` (`tugas`) | `presets/akademik-id.json` | A4, `4-4-3-3 cm`, TNR `12 pt`, spasi `2`, **tanpa** Cover/Daftar Isi/Bab otomatis kecuali diminta. |
| **Kuliah** | `Makalah` (`makalah`) | `presets/akademik-id.json` | Cover (tanpa nomor), Bagian Awal (`lowerRoman` + TOC native `1,5` spasi), BAB I-III (semua nomor halaman **bawah rata tengah** `footer_center`; tanda tangan Kata Pengantar **rata kanan**), Daftar Pustaka hanging `1,27 cm`. |
| **Kuliah** | `Artikel Ilmiah` (`artikel`) | `presets/artikel-jurnal-id.json` | A4, `3-3-3-3 cm`, TNR `12 pt`, spasi `1,5`, tanpa Cover/Bab; Judul (5-15 kata), Penulis tanpa gelar, Abstrak 1 spasi + 3-5 Kata Kunci, Pendahuluan-Metode-Hasil-Simpulan, Daftar Pustaka. |
| **Kuliah** | `Laporan` (`laporan`) | `presets/akademik-id.json` | Ikuti pedoman kampus pengguna atau kerangka 4-6 Bab + Lampiran (Praktikum/PKL/Proposal/Skripsi/Tesis/Disertasi; dukung Daftar Tabel `is_lot` & Daftar Gambar `is_lof`), Courier New `11 pt` spasi `1` untuk kode. |
| **Kuliah (Pascasarjana B5)** | Makalah / Proposal / Tesis / Disertasi Catatan Kaki | `presets/pascasarjana-b5-id.json` | B5 (`17,6 x 25 cm`), margin `2,5 cm`, TNR `11 pt`, spasi `1,5`, catatan kaki restart per bab (`eachSect`), halaman awal bab tanpa nomor (`titlePg`), Daftar Kepustakaan terklasifikasi (`references_grouped`), dukung transliterasi & kertas `MONOGRAF` (`15 x 22,5 cm`). |
| **Kuliah (Global)** | Paper APA / IEEE | `presets/internasional-apa-ieee.json` | Margin `2,54 cm` semua sisi, TNR `12 pt`, spasi `2`, APA/IEEE (mendukung kertas `A4`, `B5`, `F4`, `Letter`, `MONOGRAF`). |
| **Kantor (A4)** | `Surat`, `Nota Dinas`, `BAST`, `Laporan Kerja`, `SOP`, `Proposal` | `presets/kantor-dinas-id.json` | A4, margin `2,5-2,5-3-2,5 cm`, Arial `11 pt`, spasi `1,15`, kop surat + garis ganda, blok Nomor/Lampiran/Perihal, blok TTD 1/2 kolom. |
| **Kantor (F4/Folio)** | Naskah Dinas Pemda / BAST F4 | `presets/kantor-f4-dinas.json` | F4 (`21,5 x 33 cm`), margin `2,5-2,5-3-2,5 cm`, Arial `11 pt`, spasi `1,15`, kop surat & blok TTD resmi. |

Jika pengguna melampirkan berkas template `.docx` resmi, ekstrak menjadi preset otomatis memakai `inspect_docx.py`. Jika folder `presets/` memiliki preset lokal tambahan milik pengguna (misal `local-*.json`), utamakan preset lokal tersebut bila relevan.

## 4. Alur Produksi & Skrip Deterministik (Wajib Dijalankan)

Semua skrip ada di `scripts/` dan berjalan dengan Python Standard Library saja (tanpa `pip install`). Selalu panggil lewat interpreter eksplisit (`python`):

1. **Ekstrak Template Pengguna (Opsional, bila ada contoh `.docx`):**
   ```bash
   python scripts/inspect_docx.py contoh-resmi.docx --export-preset presets/custom.json --category kuliah
   ```
2. **Sunting Prosa Wajib (`humanizer` Indonesia + `antislop-copywriting` + `stop-slop`):**
   - Muat skill `humanizer`, `antislop-copywriting`, dan `stop-slop` (pastikan `stop-slop` terpasang & ter-update), lalu poles seluruh draf naskah agar bebas pola/klise AI, aktif, spesifik, bebas em/en-dash, dan lolos skor `>= 35/50` dalam bahasa Indonesia formal sebelum masuk ke tahap kompilasi `.docx`.
3. **Susun Naskah & Bangun `.docx` Native** (patuhi kaidah bahasa ilmiah PUEBI/EYD di [references/indonesian-academic-writing-rules.md](references/indonesian-academic-writing-rules.md); mendukung inline `*miring*`, `**tebal**`, `` `kode` ``, `[^catatan kaki]` native OOXML, blok `blockquote`, `abstract`, dan `signature`; skema lengkap di [references/qa-rubric-and-ooxml.md](references/qa-rubric-and-ooxml.md)):
   - Jalur JSON langsung (paling presisi untuk Cover/Kop/TTD):
     ```bash
     python scripts/build_docx.py --spec spec.json --output hasil.docx --preset akademik-id
     ```
   - Jalur Markdown cepat (otomatis ke JSON + `.docx`):
     ```bash
     python scripts/md_to_spec.py naskah.md --output spec.json --build-docx hasil.docx --preset akademik-id
     ```
4. **Jalankan Audit 5-Tier QA Otomatis (Wajib `Exit Code 0`):**
   ```bash
   python scripts/audit_docx.py hasil.docx --preset akademik-id --doc-type makalah
   ```
   - Cek Tier 1 (Structural OOXML, nomor halaman sesuai preset `footer_center` / `w:titlePg` / `first_page_number_pos: none`, `footnotePr/numRestart`, native TOC/LOT/LOF/PAGE, nol enter kosong berulang, konsistensi penomoran subbab), Tier 2 (Format kertas `A4`/`B5`/`F4`/`Letter`/`MONOGRAF`, margin/font/spasi, posisi & urutan nomor caption Tabel/Gambar, nol titik akhir PUEBI, rujukan float eksplisit), Tier 3 (Konten, placeholder, nol em/en-dash, bebas klise AI, bebas frasa kabur, bebas spasi keliru sebelum tanda baca, bebas subjektivitas `saya`/`kami` di isi ilmiah, bebas `op.cit./loc.cit.`), Tier 4 (Sitasi APA, sitasi naratif, IEEE, & catatan kaki native `word/footnotes.xml` <-> Daftar Pustaka / Kepustakaan terklasifikasi, pengulangan penulis `---------.`, urutan alfabetis mengabaikan `al-`, blokir duplikat & DOI/arXiv placeholder, bebas gelar akademik di Daftar Pustaka & catatan kaki), Tier 5 (Visual: bila `soffice` absen, lapor jujur `VISUAL_QA = NOT_AVAILABLE`).
   - Jika `audit_docx.py` mengembalikan `Exit Code 1`, perbaiki penyebabnya dan jalankan ulang sampai lulus `Exit Code 0`.
5. **Perbaikan Dokumen Word Lama (Non-Destruktif):**
   ```bash
   python scripts/repair_docx.py sumber.docx --output sumber-rapi.docx --preset akademik-id
   python scripts/audit_docx.py sumber-rapi.docx --preset akademik-id
   ```

## 5. Referensi Pendukung & Kredit Companion Skill
- Kaidah penulisan karya ilmiah Indonesia (PUEBI/EYD, kutipan & terjemahan, katalog catatan kaki lengkap, Daftar Kepustakaan, dan transliterasi Arab-Latin SKB 1987): [references/indonesian-academic-writing-rules.md](references/indonesian-academic-writing-rules.md)
- Cetak biru struktur per kategori (Kuliah & Kantor): [references/category-blueprints.md](references/category-blueprints.md)
- Skema JSON `build_docx.py`, Markdown converter, aturan OOXML, dan rubrik 5-Tier QA: [references/qa-rubric-and-ooxml.md](references/qa-rubric-and-ooxml.md)
- **Kredit 5 Companion Skill Bundled (100% MIT License):**
  - `humanizer` oleh Siqi Chen (`https://github.com/blader/humanizer`)
  - `antislop` & `antislop-copywriting` oleh Miqdad Badjuber (`https://github.com/miqdadbadjuber/anti-slop`)
  - `stop-slop` oleh Hardik Pandya (`https://github.com/hardikpandya/stop-slop`)
  - `naskah-id` (inti MIT, mengecualikan korpus CC BY-SA) oleh nothinx (`https://github.com/nothinx/naskah-id`)
