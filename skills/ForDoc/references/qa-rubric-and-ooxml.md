# ForDoc v0.1 - Skema JSON `build_docx.py`, Markdown Converter, Aturan OOXML & Rubrik 5-Tier QA

## 1. Skema Input JSON untuk `python scripts/build_docx.py`

Semua skrip ForDoc bekerja dengan berkas JSON UTF-8 tanpa dependensi `pip` eksternal dan mendukung format teks inline (`*miring*`, `**tebal**`, `***tebal miring***`, dan `` `kode` ``) pada paragraf, daftar, sel tabel, dan Daftar Pustaka:

```json
{
  "category": "kuliah | kantor",
  "doc_type": "tugas | makalah | laporan | kantor",
  "preset": "akademik-id | kantor-dinas-id | kantor-f4-dinas | internasional-apa-ieee",
  "title": "Judul Metadata Dokumen",
  "author": "Nama Penyusun",
  "cover": {
    "title": "JUDUL DOKUMEN",
    "subtitle": "Subjudul Opsional",
    "purpose": "Keterangan Penyusunan",
    "logo_path": "opsional/logo.png",
    "logo_cm": 5.0,
    "author_lines": ["NAMA PENYUSUN", "NIM 000000"],
    "institution_lines": ["PROGRAM STUDI", "FAKULTAS", "INSTITUSI", "2026"]
  },
  "front_matter": [
    {
      "title": "KATA PENGANTAR",
      "blocks": [
        { "type": "paragraph", "text": "..." },
        { "type": "signature", "place_date": "Kota, Tanggal", "role": "Penulis,", "name": "Nama Penyusun" }
      ]
    },
    { "title": "DAFTAR ISI", "is_toc": true, "blocks": [] }
  ],
  "letterhead": {
    "org_top": "INSTANSI INDUK",
    "org_main": "UNIT KERJA / PERUSAHAAN",
    "address": "Alamat Resmi",
    "contact": "surel@contoh.id",
    "logo_path": "opsional/logo.png",
    "logo_cm": 2.0
  },
  "doc_header_title": "JUDUL DOKUMEN FLAT (TUGAS / SURAT / BAST)",
  "doc_number": "Nomor: [DIISI PENGGUNA: Nomor Dokumen]",
  "meta_fields": [["Kunci", "Nilai"]],
  "recipient": { "place_date": "Kota, Tanggal", "lines": ["Kepada Yth. ..."] },
  "chapters": [
    {
      "title": "BAB I PENDAHULUAN",
      "blocks": [
        { "type": "heading", "level": 2, "text": "1.1 Latar Belakang" },
        { "type": "paragraph", "text": "Isi paragraf esei formal (Penulis, 2024)." },
        { "type": "bullets", "items": ["Poin A", "Poin B"] },
        { "type": "numbered", "items": ["Langkah 1", "Langkah 2"] },
        { "type": "table", "caption": "Tabel 1.1 Judul Tabel", "headers": ["Kolom 1", "Kolom 2"], "rows": [["Isi 1", "Isi 2"]] },
        { "type": "figure", "caption": "Gambar 1.1 Judul Gambar", "image_path": "opsional.png", "width_cm": 11.0, "placeholder_note": "[SCREENSHOT REQUIRED: Deskripsi]" },
        { "type": "code", "caption": "Listing 1.1 Contoh Kode", "code": "print('ok')" },
        { "type": "kv_table", "rows": [["Hari/Tanggal", "[DIISI PENGGUNA]"]] }
      ]
    }
  ],
  "blocks": [],
  "references": ["Penulis, A. (2024). Judul Sumber Terverifikasi. Penerbit."],
  "signatures": [
    { "place_date": "Kota, Tanggal", "role": "Jabatan", "name": "Nama Pejabat", "id_label": "NIP. ..." }
  ]
}
```

**Catatan Pemakaian:**
- Gunakan `chapters` untuk dokumen ber-Bab (`Makalah`, `Laporan Akademik`).
- Gunakan `blocks` (beserta opsional `letterhead`, `doc_header_title`, `meta_fields`, `recipient`, `signatures`) untuk dokumen flat (`Tugas`, `Surat`, `Nota Dinas`, `BAST`, `Laporan Kerja`, `SOP`).

## 2. Daftar Periksa Teknis OOXML
- **Heading Semantik:** Seluruh judul bab dan subbab memakai `Heading1`..`Heading3` agar terbaca otomatis oleh Word Navigation Pane dan Daftar Isi.
- **Section Break & Nomor Halaman:** Setiap Bab pada preset akademik memakai Section Break (`nextPage`). Default preset akademik (`akademik-id`) menempatkan seluruh nomor halaman (kecuali Sampul) di **bawah rata tengah (`footer_center`)** dengan `different_first_page: false`; aktifkan `<w:titlePg/>` hanya jika pedoman kampus atau rubrik khusus meminta halaman awal Bab berbeda dari halaman lanjutan.
- **Tanda Tangan Kata Pengantar:** Blok tempat/tanggal, `Penulis,`, jarak tanda tangan `~54 pt` (3 baris kosong), dan nama penulis pada Kata Pengantar wajib **rata kanan (`align="right"`)**; gunakan blok `{"type": "signature", ...}` langsung di dalam `front_matter`.
- **Native TOC & Auto-Update:** Field `{ TOC \o "1-3" \h \z \u }` disertai `<w:updateFields w:val="true"/>` di `word/settings.xml`. Dilarang mengetik titik-titik Daftar Isi manual.
- **Caption & Anti-Terpotong:** Caption Tabel diletakkan di atas tabel (`keepNext`), caption Gambar diletakkan di bawah gambar. Baris header tabel memakai `<w:tblHeader/>` dan setiap baris memakai `<w:cantSplit/>`.
- **Nol Enter Kosong Berulang:** Jarak diatur via `space_before`/`space_after` dan section/page break, bukan paragraf kosong berturut-turut.

## 3. Rubrik 5-Tier QA (`python scripts/audit_docx.py`)
1. **Tier 1 - Structural:** Arsip ZIP valid, seluruh bagian XML bebas `ParseError`, Heading semantik ada, penomoran halaman cocok terhadap preset (`footer_center` tanpa nomor header atau `<w:titlePg/>` bila diminta preset), field `TOC` & `PAGE` native valid, nol daftar isi titik manual, nol enter kosong berulang, dan penomoran subbab konsisten (tidak mencampur `A.` dengan `1.1`).
2. **Tier 2 - Format:** Ukuran kertas (`A4`/`F4`/`Letter`), margin cocok terhadap preset (`+/- 35 twips`), font & ukuran dominan cocok, spasi selaras, posisi caption Tabel (atas) dan Gambar (bawah) tepat serta nomor urut caption tidak loncat/duplikat.
3. **Tier 3 - Content & Hygiene:** Jumlah kata cukup, inventaris placeholder `[DIISI PENGGUNA: ...]`/`[DATA CONTOH]` jelas, nol em-dash (`U+2014`) dan nol en-dash (`U+2013`), bebas klise AI.
4. **Tier 4 - Source Integrity:** Setiap sitasi APA `(Penulis, Tahun)` maupun IEEE `[1]` di isi teks terverifikasi muncul pada Daftar Pustaka, plus cek urutan alfabetis A-Z untuk gaya APA.
5. **Tier 5 - Visual:** Bila LibreOffice (`soffice`) tersedia dan `--render-dir` diberikan, konversi ke PDF untuk inspeksi tata letak; bila tidak tersedia, lapor jujur `VISUAL_QA = NOT_AVAILABLE`.
