# ForDoc v0.2 - Skema JSON `build_docx.py`, Markdown Converter, Aturan OOXML & Rubrik 5-Tier QA

## 1. Skema Input JSON untuk `python scripts/build_docx.py`

Semua skrip ForDoc bekerja dengan berkas JSON UTF-8 tanpa dependensi `pip` eksternal dan mendukung format teks inline (`*miring*`, `**tebal**`, `***tebal miring***`, `` `kode` ``, serta catatan kaki native OOXML `[^isi catatan kaki]`) pada paragraf, daftar, kutipan blok, dan sel tabel:

```json
{
  "category": "kuliah | kantor",
  "doc_type": "tugas | makalah | artikel | laporan | kantor",
  "preset": "akademik-id | artikel-jurnal-id | pascasarjana-b5-id | kantor-dinas-id | kantor-f4-dinas | internasional-apa-ieee",
  "footnote_restart": "continuous | eachSect",
  "references_title": "DAFTAR PUSTAKA | DAFTAR KEPUSTAKAAN | DAFTAR RUJUKAN",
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
    { "title": "DAFTAR ISI", "is_toc": true, "blocks": [] },
    { "title": "DAFTAR TABEL", "is_lot": true, "blocks": [] },
    { "title": "DAFTAR GAMBAR", "is_lof": true, "blocks": [] }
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
        { "type": "paragraph", "text": "Isi paragraf esei formal (Penulis, 2024).[^Nama Penulis, *Judul Buku* (Kota: Penerbit, 2024), hlm. 12.]" },
        { "type": "abstract", "heading": "ABSTRAK", "text": "Ringkasan satu paragraf spasi tunggal (50-250 kata).", "keywords": ["kata kunci 1", "kata kunci 2", "kata kunci 3"] },
        { "type": "blockquote", "text": "Kutipan langsung panjang >= 40 kata atau >= 6 baris ditulis 1 spasi menjorok kiri tanpa tanda kutip.", "source": "Nama Penulis, 2024, hlm. 45" },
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
  "references_grouped": [
    { "heading": "Buku dan Jurnal", "items": ["Penulis, A. (2024). *Judul Buku*. Kota: Penerbit."] },
    { "heading": "Sumber Internet", "items": ["Penulis, B. \"Judul Artikel.\" *Nama Situs*, diakses 2026."] }
  ],
  "signatures": [
    { "place_date": "Kota, Tanggal", "role": "Jabatan", "name": "Nama Pejabat", "id_label": "NIP. ..." }
  ]
}
```

**Catatan Pemakaian:**
- Gunakan `chapters` untuk dokumen ber-Bab (`Makalah`, `Laporan Akademik`).
- Gunakan `blocks` (beserta opsional `letterhead`, `doc_header_title`, `doc_number`, `meta_fields`, `recipient`, `abstract`, `blockquote`, `signatures`) untuk dokumen flat (`Tugas`, `Artikel Ilmiah`, `Surat`, `Nota Dinas`, `BAST`, `Laporan Kerja`, `SOP`).
- Ukuran kertas yang didukung preset: `A4` (`21,0 x 29,7 cm`), `B5` (`17,6 x 25,0 cm`), `F4` (`21,5 x 33,0 cm`), `Letter` (`21,59 x 27,94 cm`), dan `MONOGRAF` (`15,0 x 22,5 cm` untuk luaran buku tesis/disertasi).
- Pengaturan catatan kaki per bab: pasang `"footnote_restart": "eachSect"` di preset/spec agar `word/settings.xml` menulis `<w:footnotePr><w:numRestart w:val="eachSect"/></w:footnotePr>`.
- Halaman awal bab tanpa nomor halaman: pasang `"different_first_page": true` dan `"first_page_number_pos": "none"` (tetap dihitung, tidak ditampilkan, sesuai pedoman pascasarjana B5).

## 2. Daftar Periksa Teknis OOXML
- **Heading Semantik:** Seluruh judul bab dan subbab memakai `Heading1`..`Heading3` tanpa titik di akhir (PUEBI) agar terbaca otomatis oleh Word Navigation Pane dan Daftar Isi.
- **Section Break & Nomor Halaman:** Setiap Bab pada preset akademik memakai Section Break (`nextPage`). Default preset akademik (`akademik-id` & `artikel-jurnal-id`) menempatkan seluruh nomor halaman (kecuali Sampul) di **bawah rata tengah (`footer_center`)** dengan `different_first_page: false`; aktifkan `<w:titlePg/>` hanya jika pedoman kampus atau rubrik khusus meminta halaman awal Bab berbeda dari halaman lanjutan.
- **Tanda Tangan Kata Pengantar:** Blok tempat/tanggal, `Penulis,`, jarak tanda tangan `~54 pt` (3 baris kosong), dan nama penulis pada Kata Pengantar wajib **rata kanan (`align="right"`)**; gunakan blok `{"type": "signature", ...}` langsung di dalam `front_matter`.
- **Kutipan Blok, Abstrak, & Catatan Kaki Native:** Kutipan langsung panjang (`>= 40` kata / `>= 6` baris) memakai `{"type": "blockquote"}` (`BlockQuote`, 1 spasi, indent kiri `1,27 cm`, tanpa tanda kutip); Abstrak memakai `{"type": "abstract"}` (1 spasi + Kata Kunci); sintaks inline `[^isi catatan]` menghasilkan `<w:footnoteReference>` dan `word/footnotes.xml` (`10 pt`, spasi tunggal) secara native di Word/LibreOffice.
- **Native TOC / LOT / LOF & Auto-Update:** Field `{ TOC \o "1-3" \h \z \u }`, `{ TOC \h \z \c "Tabel" }` (`is_lot`), dan `{ TOC \h \z \c "Gambar" }` (`is_lof`) disertai `<w:updateFields w:val="true"/>` di `word/settings.xml`. Dilarang mengetik titik-titik Daftar Isi manual.
- **Caption & Anti-Terpotong:** Caption Tabel diletakkan di atas tabel (`keepNext`), caption Gambar diletakkan di bawah gambar, keduanya tanpa titik akhir. Baris header tabel memakai `<w:tblHeader/>` dan setiap baris memakai `<w:cantSplit/>`.
- **Nol Enter Kosong Berulang:** Jarak diatur via `space_before`/`space_after` dan section/page break, bukan paragraf kosong berturut-turut.

## 3. Rubrik 5-Tier QA (`python scripts/audit_docx.py`)
1. **Tier 1 - Structural:** Arsip ZIP valid, seluruh bagian XML bebas `ParseError`, Heading semantik ada, penomoran halaman cocok terhadap preset (`footer_center`, `<w:titlePg/>`, atau `first_page_number_pos: none`), `footnotePr/numRestart` cocok saat `footnote_restart: eachSect`, field `TOC`/`LOT`/`LOF` & `PAGE` native valid, nol daftar isi titik manual, nol enter kosong berulang, dan penomoran subbab konsisten (tidak mencampur `A.` dengan `1.1`).
2. **Tier 2 - Format:** Ukuran kertas (`A4`/`B5`/`F4`/`Letter`/`MONOGRAF`), margin cocok terhadap preset (`+/- 35 twips`), font & ukuran dominan cocok, spasi selaras, posisi caption Tabel (atas) dan Gambar (bawah) tepat serta nomor urut caption tidak loncat/duplikat, peringatan PUEBI bila judul/caption diakhiri titik, serta peringatan rujukan relatif (*"tabel di bawah ini"*) tanpa nomor eksplisit `Tabel X`/`Gambar X`.
3. **Tier 3 - Content & Hygiene:** Jumlah kata cukup, inventaris placeholder `[DIISI PENGGUNA: ...]`/`[DATA CONTOH]` jelas, nol em-dash (`U+2014`) dan nol en-dash (`U+2013`), bebas klise AI, peringatan frasa tak spesifik (*"dan lain-lain"*, *"dan sebagainya"*, *"yang sebesar-besarnya"*), peringatan spasi keliru sebelum tanda baca PUEBI (` ,`, ` .`), peringatan kata ganti subjektif (`saya`/`aku`/`kami`) di tubuh karya ilmiah, serta peringatan penanda catatan kaki usang (`op. cit.` / `loc. cit.`).
4. **Tier 4 - Source Integrity:** Setiap sitasi APA `(Penulis, Tahun)`, IEEE `[1]`, maupun catatan kaki native (`word/footnotes.xml`) terverifikasi utuh terhadap Daftar Pustaka / Daftar Kepustakaan / Daftar Rujukan (termasuk `references_grouped` dan pengulangan penulis `---------.`), peringatan format sitasi naratif keliru (`Menurut (Penulis, Tahun)`), urutan alfabetis A-Z per kelompok mengabaikan partikel Arab `al-`, blokir entri duplikat (DOI/arXiv/judul sama) serta DOI/arXiv placeholder (`10.xxxx/`), peringatan entri Daftar Pustaka belum dikutip di teks, serta peringatan bila gelar akademik masih tercantum pada nama pengarang di Daftar Pustaka maupun catatan kaki.
5. **Tier 5 - Visual:** Bila LibreOffice (`soffice`) tersedia dan `--render-dir` diberikan, konversi ke PDF untuk inspeksi tata letak; bila tidak tersedia, lapor jujur `VISUAL_QA = NOT_AVAILABLE`.
