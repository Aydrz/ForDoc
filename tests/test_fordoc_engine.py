"""Automated unit & integration test suite for ForDoc v0.1 OOXML Engine.

Covers all 4 core categories (Tugas, Makalah, Laporan, Dokumen Kantor),
inline rich text (**bold**, *italic*, `code`), F4 dinas preset,
inspect_docx.py template extractor, md_to_spec.py converter, upgraded 5-Tier QA
(IEEE citations, caption sequence, mixed subheading numbering, APA sort),
and all 4 bundled examples using Python stdlib unittest only.

Run:
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import struct
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
import zlib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "ForDoc" / "scripts"
EXAMPLES_DIR = REPO_ROOT / "examples"
sys.path.insert(0, str(SCRIPTS_DIR))

from audit_docx import audit_docx  # noqa: E402
from build_docx import build_docx  # noqa: E402
from inspect_docx import export_preset_from_inspection, inspect_docx  # noqa: E402
from md_to_spec import markdown_to_spec  # noqa: E402
from ooxml_core import W_NS  # noqa: E402
from repair_docx import repair_docx  # noqa: E402

W = f"{{{W_NS}}}"


def _make_tiny_png(path: Path, width: int = 8, height: int = 8) -> Path:
    """Create a valid minimal RGB PNG using stdlib zlib + struct only."""
    raw = b"".join(b"\x00" + b"\x1e\x6b\xf1" * width for _ in range(height))

    def chunk(ctype: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png_bytes)
    return path


class TestForDocEngine(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_01_makalah_akademik_full_ooxml_and_5tier_pass(self) -> None:
        """Makalah uses akademik-id: Cover, lowerRoman front matter + native TOC, uniform footer_center chapters, Table/Figure captions, Bibliography."""
        logo = _make_tiny_png(self.tmp / "logo.png")
        fig_img = _make_tiny_png(self.tmp / "diagram.png", 32, 16)
        spec = {
            "category": "kuliah",
            "doc_type": "makalah",
            "title": "Analisis Keamanan Jaringan",
            "author": "Tim Penulis",
            "cover": {
                "title": "Analisis Keamanan Jaringan Berbasis Zero Trust & Enkripsi <TLS 1.3>",
                "subtitle": "Studi Literatur Terstruktur",
                "purpose": "Disusun untuk Memenuhi Tugas Mata Kuliah Keamanan Jaringan",
                "logo_path": str(logo),
                "logo_cm": 5.0,
                "author_lines": ["NAMA PENYUSUN", "NIM 0000000001"],
                "institution_lines": ["PROGRAM STUDI INFORMATIKA", "FAKULTAS TEKNIK", "UNIVERSITAS CONTOH", "2026"],
            },
            "front_matter": [
                {
                    "title": "KATA PENGANTAR",
                    "blocks": [
                        {"type": "paragraph", "text": "Puji syukur penulis sampaikan atas tersusunnya makalah keamanan jaringan ini secara lengkap dan terstruktur."}
                    ],
                },
                {"title": "DAFTAR ISI", "is_toc": True, "blocks": []},
            ],
            "chapters": [
                {
                    "title": "BAB I PENDAHULUAN",
                    "blocks": [
                        {"type": "heading", "level": 2, "text": "1.1 Latar Belakang"},
                        {"type": "paragraph", "text": "Arsitektur jaringan tradisional mengandalkan perimeter statis yang rentan terhadap pergerakan lateral (Rose, 2020). Pendekatan *Zero Trust* memverifikasi setiap permintaan secara eksplisit."},
                        {"type": "heading", "level": 2, "text": "1.2 Rumusan Masalah"},
                        {"type": "numbered", "items": ["Bagaimana prinsip inti arsitektur *Zero Trust*?", "Bagaimana perbandingan kontrol akses konvensional dan *Zero Trust*?"]},
                    ],
                },
                {
                    "title": "BAB II PEMBAHASAN",
                    "blocks": [
                        {"type": "heading", "level": 2, "text": "2.1 Perbandingan Kontrol Akses"},
                        {
                            "type": "table",
                            "caption": "Tabel 2.1 Perbandingan Perimeter Klasik dan Zero Trust",
                            "headers": ["Aspek", "Perimeter Klasik", "Zero Trust"],
                            "rows": [
                                ["Kepercayaan", "Implisit di dalam LAN", "**Verifikasi tiap sesi**"],
                                ["Segmentasi", "Makro (VLAN)", "*Micro-segmentation* per layanan"],
                            ],
                        },
                        {
                            "type": "figure",
                            "caption": "Gambar 2.1 Arsitektur Policy Enforcement Point",
                            "image_path": str(fig_img),
                            "width_cm": 10.0,
                        },
                        {
                            "type": "code",
                            "caption": "Listing 2.1 Validasi Header Token",
                            "code": "def verify_token(hdr: str) -> bool:\n    return hdr.startswith('Bearer ') and len(hdr) > 20",
                        },
                    ],
                },
                {
                    "title": "BAB III PENUTUP",
                    "blocks": [
                        {"type": "heading", "level": 2, "text": "3.1 Kesimpulan"},
                        {"type": "paragraph", "text": "Penerapan *Zero Trust* menurunkan permukaan serangan melalui verifikasi berkelanjutan dan hak akses minimal (Rose, 2020)."},
                    ],
                },
            ],
            "references": [
                "Rose, S., Borchert, O., Mitchell, S., & Connelly, S. (2020). *Zero Trust Architecture* (NIST SP 800-207). National Institute of Standards and Technology."
            ],
        }
        out = self.tmp / "makalah.docx"
        build_docx(spec, "akademik-id", out)
        self.assertTrue(out.is_file())

        report = audit_docx(out, preset_ref="akademik-id", doc_type="makalah")
        self.assertTrue(report["summary"]["passed"], f"Audit failed: {json.dumps(report, indent=2)}")
        t1 = report["tiers"]["tier1_structural"]["metrics"]
        self.assertEqual(t1["titlePg_sections"], 0)
        self.assertTrue(t1["has_native_toc"])
        self.assertTrue(t1["has_native_page"])
        self.assertEqual(t1["max_consecutive_empty_paragraphs"], 0)
        self.assertEqual(report["tiers"]["tier4_source"]["metrics"]["unmatched_citations"], [])

        with zipfile.ZipFile(out, "r") as zf:
            names = set(zf.namelist())
            self.assertIn("word/media/image1.png", names)
            self.assertIn("word/media/image2.png", names)
            doc_xml = zf.read("word/document.xml").decode("utf-8")
            self.assertIn("lowerRoman", doc_xml)
            self.assertIn("&lt;TLS 1.3&gt;", doc_xml)

    def test_02_tugas_kuliah_without_forced_cover_or_chapters(self) -> None:
        """Tugas kuliah must stay clean flat format without unsolicited Cover/TOC/BAB I-III."""
        spec = {
            "category": "kuliah",
            "doc_type": "tugas",
            "title": "Tugas Analisis Normalisasi Basis Data",
            "doc_header_title": "TUGAS ANALISIS NORMALISASI BASIS DATA",
            "meta_fields": [
                ["Mata Kuliah", "Sistem Basis Data"],
                ["Nama", "[DIISI PENGGUNA: Nama Mahasiswa]"],
                ["NIM", "[DIISI PENGGUNA: NIM]"],
            ],
            "blocks": [
                {"type": "heading", "level": 2, "text": "1. Analisis Bentuk Tidak Normal (UNF)"},
                {"type": "paragraph", "text": "Tabel transaksi awal mengandung atribut berulang pada kolom daftar barang sehingga menimbulkan anomali pembaruan."},
                {"type": "heading", "level": 2, "text": "2. Hasil Dekomposisi 3NF"},
                {"type": "paragraph", "text": "Pemisahan menjadi tabel Transaksi, DetailTransaksi, dan Barang menghilangkan ketergantungan transitif secara penuh."},
            ],
        }
        out = self.tmp / "tugas.docx"
        build_docx(spec, "akademik-id", out)
        report = audit_docx(out, preset_ref="akademik-id", doc_type="tugas")
        self.assertTrue(report["summary"]["passed"], json.dumps(report, indent=2))
        self.assertEqual(report["tiers"]["tier1_structural"]["metrics"]["sections_count"], 1)
        self.assertFalse(report["tiers"]["tier1_structural"]["metrics"]["has_native_toc"])

    def test_03_dokumen_kantor_bast_and_f4_preset(self) -> None:
        """Dokumen Kantor uses kantor-f4-dinas: F4 paper, letterhead double border, metadata table, 2-column signatures."""
        spec = {
            "category": "kantor",
            "doc_type": "kantor",
            "title": "Berita Acara Serah Terima Perangkat Jaringan",
            "letterhead": {
                "org_top": "PEMERINTAH KOTA CONTOH",
                "org_main": "DINAS KOMUNIKASI DAN INFORMATIKA",
                "address": "Jl. Merdeka No. 10, Kota Contoh",
                "contact": "surel@instansi.contoh.go.id",
            },
            "doc_header_title": "BERITA ACARA SERAH TERIMA PERANGKAT",
            "doc_number": "Nomor: [DIISI PENGGUNA: Nomor BAST]",
            "meta_fields": [
                ["Hari / Tanggal", "[DIISI PENGGUNA: Tanggal Serah Terima]"],
                ["Lokasi", "Ruang Pusat Data"],
            ],
            "blocks": [
                {"type": "paragraph", "text": "Pada hari ini telah dilakukan serah terima perangkat jaringan dalam kondisi **baik** dan berfungsi normal sesuai daftar berikut:"},
                {
                    "type": "table",
                    "caption": "Tabel 1 Daftar Perangkat yang Diserahterimakan",
                    "headers": ["No", "Nama Perangkat", "Jumlah", "Kondisi"],
                    "rows": [
                        ["1", "Switch Manageable 24 Port", "2 Unit", "Baik"],
                        ["2", "Access Point Dual Band", "4 Unit", "Baik"],
                    ],
                },
                {"type": "paragraph", "text": "Demikian Berita Acara Serah Terima ini dibuat dengan sebenarnya untuk dipergunakan sebagaimana mestinya."},
            ],
            "signatures": [
                {"place_date": "Kota Contoh, [DIISI PENGGUNA: Tanggal]", "role": "PIHAK PERTAMA (Yang Menyerahkan)", "name": "[DIISI PENGGUNA: Nama Pihak 1]", "id_label": "NIP. [DIISI PENGGUNA]"},
                {"place_date": " ", "role": "PIHAK KEDUA (Yang Menerima)", "name": "[DIISI PENGGUNA: Nama Pihak 2]", "id_label": "NIP. [DIISI PENGGUNA]"},
            ],
        }
        out = self.tmp / "bast-f4.docx"
        build_docx(spec, "kantor-f4-dinas", out)
        report = audit_docx(out, preset_ref="kantor-f4-dinas", doc_type="kantor")
        self.assertTrue(report["summary"]["passed"], json.dumps(report, indent=2))
        self.assertEqual(report["tiers"]["tier2_format"]["metrics"]["dominant_font"], "Arial")
        self.assertEqual(report["tiers"]["tier5_visual"]["status"], "NOT_AVAILABLE")

    def test_04_audit_catches_defects_and_repair_fixes_safely(self) -> None:
        """Audit catches bad margins, wrong font, em-dashes, empty-paragraph spam, and orphan citations; repair fixes safely without overwriting input."""
        bad_spec = {
            "category": "kuliah",
            "doc_type": "tugas",
            "blocks": [
                {"type": "paragraph", "text": "Kalimat dengan em\u2014dash dan sitasi yatim (Anonim, 2025) yang belum masuk daftar pustaka."},
                {"type": "paragraph", "text": ""},
                {"type": "paragraph", "text": ""},
                {"type": "paragraph", "text": "Paragraf setelah dua enter kosong manual yang seharusnya dibersihkan oleh skrip repair."},
            ],
        }
        bad_path = self.tmp / "bad.docx"
        build_docx(bad_spec, "kantor-dinas-id", bad_path)

        bad_report = audit_docx(bad_path, preset_ref="akademik-id", doc_type="tugas")
        self.assertFalse(bad_report["summary"]["passed"])
        self.assertEqual(bad_report["tiers"]["tier1_structural"]["status"], "FAIL")
        self.assertEqual(bad_report["tiers"]["tier2_format"]["status"], "FAIL")
        self.assertEqual(bad_report["tiers"]["tier3_content"]["status"], "FAIL")
        self.assertEqual(bad_report["tiers"]["tier4_source"]["status"], "FAIL")

        with self.assertRaises(ValueError):
            repair_docx(bad_path, bad_path, preset_ref="akademik-id")

        repaired_path = self.tmp / "fixed.docx"
        stats = repair_docx(bad_path, repaired_path, preset_ref="akademik-id", clean_dashes=True)
        self.assertGreaterEqual(stats["empty_paragraphs_removed"], 2)
        self.assertEqual(stats["dashes_cleaned"], 1)

        fixed_report = audit_docx(repaired_path, preset_ref="akademik-id", doc_type="tugas")
        self.assertEqual(fixed_report["tiers"]["tier1_structural"]["status"], "PASS")
        self.assertEqual(fixed_report["tiers"]["tier2_format"]["status"], "PASS")
        self.assertEqual(fixed_report["tiers"]["tier3_content"]["status"], "PASS")
        self.assertEqual(fixed_report["tiers"]["tier4_source"]["status"], "FAIL")

    def test_05_cli_entrypoints_exit_zero(self) -> None:
        """End-to-end CLI invocation of build_docx.py, audit_docx.py, and repair_docx.py."""
        spec_file = self.tmp / "cli_spec.json"
        spec_file.write_text(
            json.dumps(
                {
                    "category": "kuliah",
                    "doc_type": "laporan",
                    "chapters": [
                        {
                            "title": "BAB I PENDAHULUAN",
                            "blocks": [
                                {"type": "paragraph", "text": "Laporan ini menyajikan hasil evaluasi kinerja jaringan lokal kampus secara objektif dan terukur."}
                            ],
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )
        docx_out = self.tmp / "cli_out.docx"
        repaired_out = self.tmp / "cli_rep.docx"

        p1 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "build_docx.py"), "--spec", str(spec_file), "--output", str(docx_out), "--preset", "akademik-id"],
            capture_output=True, text=True,
        )
        self.assertEqual(p1.returncode, 0, p1.stderr + p1.stdout)

        p2 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "audit_docx.py"), str(docx_out), "--preset", "akademik-id", "--doc-type", "laporan", "--json"],
            capture_output=True, text=True,
        )
        self.assertEqual(p2.returncode, 0, p2.stderr + p2.stdout)
        parsed = json.loads(p2.stdout)
        self.assertTrue(parsed["summary"]["passed"])

        p3 = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "repair_docx.py"), str(docx_out), "--output", str(repaired_out), "--preset", "akademik-id"],
            capture_output=True, text=True,
        )
        self.assertEqual(p3.returncode, 0, p3.stderr + p3.stdout)
        self.assertTrue(repaired_out.is_file())

    def test_06_inline_rich_text_bold_italic_code(self) -> None:
        """Inline **bold**, *italic*, ***bold-italic***, and `code` become native OOXML runs with zero stray markers."""
        spec = {
            "category": "kuliah",
            "doc_type": "tugas",
            "blocks": [
                {
                    "type": "paragraph",
                    "text": "Istilah *cloud computing* dan **keamanan siber** serta ***penting sekali*** memakai perintah `audit_docx.py` untuk verifikasi.",
                }
            ],
            "references": [
                "Tanenbaum, A. S. (2021). *Computer Networks* (6th ed.). Pearson."
            ],
        }
        out = self.tmp / "inline.docx"
        build_docx(spec, "akademik-id", out)

        with zipfile.ZipFile(out, "r") as zf:
            root = ET.fromstring(zf.read("word/document.xml"))

        found_italic = False
        found_bold = False
        found_bi = False
        found_code = False
        all_t = []
        for r in root.iter(f"{W}r"):
            txt = "".join(t.text or "" for t in r.findall(f"{W}t"))
            all_t.append(txt)
            rpr = r.find(f"{W}rPr")
            if rpr is None:
                continue
            has_b = rpr.find(f"{W}b") is not None
            has_i = rpr.find(f"{W}i") is not None
            rf = rpr.find(f"{W}rFonts")
            fam = rf.attrib.get(f"{W}ascii", "") if rf is not None else ""
            if txt == "cloud computing" and has_i and not has_b:
                found_italic = True
            if txt == "keamanan siber" and has_b and not has_i:
                found_bold = True
            if txt == "penting sekali" and has_b and has_i:
                found_bi = True
            if txt == "audit_docx.py" and fam == "Courier New":
                found_code = True

        joined = "".join(all_t)
        self.assertNotIn("*", joined)
        self.assertNotIn("`", joined)
        self.assertTrue(found_italic)
        self.assertTrue(found_bold)
        self.assertTrue(found_bi)
        self.assertTrue(found_code)

    def test_07_inspect_docx_extracts_presets_roundtrip(self) -> None:
        """inspect_docx.py extracts F4 office & A4 academic geometry accurately and round-trips to valid preset JSON."""
        f4_docx = self.tmp / "src_f4.docx"
        build_docx(
            json.loads((EXAMPLES_DIR / "03-nota-dinas-kantor.json").read_text(encoding="utf-8")),
            "kantor-f4-dinas",
            f4_docx,
        )
        info = inspect_docx(f4_docx)
        self.assertEqual(info["paper"], "F4")
        self.assertAlmostEqual(info["margins_cm"]["left"], 3.0, delta=0.05)
        self.assertEqual(info["dominant_font"], "Arial")
        self.assertAlmostEqual(info["dominant_size_pt"], 11.0, delta=0.1)

        exported_path = self.tmp / "extracted-f4.json"
        preset_obj = export_preset_from_inspection(info, preset_id="extracted-f4", category="kantor")
        exported_path.write_text(json.dumps(preset_obj, indent=2), encoding="utf-8")

        rebuilt = self.tmp / "rebuilt_f4.docx"
        build_docx(
            json.loads((EXAMPLES_DIR / "03-nota-dinas-kantor.json").read_text(encoding="utf-8")),
            exported_path,
            rebuilt,
        )
        rep = audit_docx(rebuilt, preset_ref=exported_path, doc_type="kantor")
        self.assertTrue(rep["summary"]["passed"], json.dumps(rep, indent=2))

    def test_08_md_to_spec_and_one_shot_build(self) -> None:
        """md_to_spec.py converts Markdown with frontmatter, tables, code, figures, and references directly into a passing .docx."""
        md_sample = """---
category: kuliah
doc_type: makalah
preset: akademik-id
title: Evaluasi Kinerja Basis Data
author: Penyusun Contoh
---

# BAB I PENDAHULUAN

## 1.1 Latar Belakang

Indeksasi B-Tree mempercepat pencarian baris pada *relational database* secara signifikan (Silberschatz et al., 2020).

Tabel 1.1 Perbandingan Waktu Kueri
| Skenario | Tanpa Indeks | Dengan Indeks |
| --- | --- | --- |
| Pencarian 100k baris | 420 ms | 4 ms |

![Gambar 1.1 Arsitektur Indeks B-Tree](placeholder:Diagram struktur B-Tree tiga tingkat)

Listing 1.1 Pembuatan Indeks SQL
```sql
CREATE INDEX idx_transaksi_tgl ON transaksi (tanggal);
```

# BAB II PENUTUP

## 2.1 Kesimpulan

Penggunaan indeks yang tepat menurunkan latensi pembacaan tanpa mengubah struktur tabel utama (Silberschatz et al., 2020).

# DAFTAR PUSTAKA

- Silberschatz, A., Korth, H. F., & Sudarshan, S. (2020). *Database System Concepts* (7th ed.). McGraw-Hill.
"""
        md_file = self.tmp / "draft.md"
        md_file.write_text(md_sample, encoding="utf-8")
        spec_out = self.tmp / "draft.json"
        docx_out = self.tmp / "draft.docx"

        p = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "md_to_spec.py"), str(md_file), "--output", str(spec_out), "--build-docx", str(docx_out)],
            capture_output=True, text=True,
        )
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        rep = audit_docx(docx_out, preset_ref="akademik-id", doc_type="makalah")
        self.assertTrue(rep["summary"]["passed"], json.dumps(rep, indent=2))
        self.assertTrue(rep["tiers"]["tier1_structural"]["metrics"]["has_native_toc"])
        self.assertEqual(rep["tiers"]["tier4_source"]["metrics"]["unmatched_citations"], [])

    def test_09_audit_ieee_citations_caption_seq_and_mixed_subheadings(self) -> None:
        """audit_docx validates IEEE [1] citations, catches missing [3], catches skipped captions, and catches mixed A. vs 1.1 subheadings."""
        # Valid IEEE document -> PASS
        ieee_ok = {
            "category": "kuliah",
            "doc_type": "tugas",
            "blocks": [
                {"type": "heading", "level": 2, "text": "1.1 Ringkasan"},
                {"type": "paragraph", "text": "Pendekatan enkripsi modern dibahas dalam [1] dan pengujian performa dalam [2]."},
            ],
            "preserve_reference_order": True,
            "references": [
                "[1] A. Penulis, *Kriptografi Terapan*, 2022.",
                "[2] B. Penulis, *Evaluasi TLS 1.3*, 2024.",
            ],
        }
        p_ok = self.tmp / "ieee_ok.docx"
        build_docx(ieee_ok, "internasional-apa-ieee", p_ok)
        rep_ok = audit_docx(p_ok, preset_ref="internasional-apa-ieee", doc_type="tugas")
        self.assertTrue(rep_ok["summary"]["passed"], json.dumps(rep_ok, indent=2))
        self.assertEqual(rep_ok["tiers"]["tier4_source"]["metrics"]["ieee_citations_found"], 2)

        # Broken document: mixed subheadings (1.1 + A.), skipped caption (Tabel 1.1 -> Tabel 1.3), missing IEEE [3]
        broken = {
            "category": "kuliah",
            "doc_type": "tugas",
            "blocks": [
                {"type": "heading", "level": 2, "text": "1.1 Subbab Desimal"},
                {"type": "heading", "level": 2, "text": "A. Subbab Huruf Campuran"},
                {"type": "paragraph", "text": "Merujuk sumber yang tidak ada [3] untuk menguji deteksi IEEE."},
                {"type": "table", "caption": "Tabel 1.1 Pertama", "headers": ["K"], "rows": [["V"]]},
                {"type": "table", "caption": "Tabel 1.3 Loncat Nomor", "headers": ["K"], "rows": [["V"]]},
            ],
            "preserve_reference_order": True,
            "references": ["[1] Sumber Pertama, 2023."],
        }
        p_bad = self.tmp / "broken_rules.docx"
        build_docx(broken, "akademik-id", p_bad)
        rep_bad = audit_docx(p_bad, preset_ref="akademik-id", doc_type="tugas")
        self.assertFalse(rep_bad["summary"]["passed"])
        self.assertTrue(rep_bad["tiers"]["tier1_structural"]["metrics"]["mixed_subheading_numbering"])
        self.assertEqual(rep_bad["tiers"]["tier2_format"]["status"], "FAIL")
        self.assertIn("[3]", rep_bad["tiers"]["tier4_source"]["metrics"]["unmatched_citations"])

    def test_10_all_bundled_examples_build_and_audit_pass(self) -> None:
        """All 6 bundled example JSON files in examples/ must build cleanly and pass 5-Tier QA."""
        expected_examples = [
            "01-tugas-kuliah.json",
            "02-makalah-akademik.json",
            "03-nota-dinas-kantor.json",
            "04-bast-kantor.json",
            "05-artikel-jurnal-id.json",
            "06-makalah-pascasarjana-b5-footnote.json",
        ]
        for fname in expected_examples:
            ex_path = EXAMPLES_DIR / fname
            self.assertTrue(ex_path.is_file(), f"Missing example: {ex_path}")
            spec = json.loads(ex_path.read_text(encoding="utf-8"))
            out = self.tmp / f"{ex_path.stem}.docx"
            build_docx(spec, spec.get("preset"), out)
            rep = audit_docx(out, preset_ref=spec.get("preset"), doc_type=spec.get("doc_type"))
            self.assertTrue(rep["summary"]["passed"], f"{fname} failed QA: {json.dumps(rep, indent=2)}")

    def test_11_pagination_modes_signature_align_and_lampiran_bib_boundary(self) -> None:
        """Verify footer_center enforcement, optional titlePg preset, right-aligned academic signature, and LAMPIRAN boundary after bibliography."""
        # 1. Right-aligned academic Kata Pengantar signature + LAMPIRAN after DAFTAR PUSTAKA (no false bibliography parse)
        spec_fc = {
            "category": "kuliah",
            "doc_type": "laporan",
            "title": "Laporan Pengujian Tata Letak",
            "front_matter": [
                {
                    "title": "KATA PENGANTAR",
                    "blocks": [
                        {"type": "paragraph", "text": "Laporan ini disusun untuk menguji tata letak tanda tangan rata kanan dan nomor halaman bawah tengah."},
                        {
                            "type": "signature",
                            "place_date": "Kota Contoh, 21 Desember 2026",
                            "role": "Penulis,",
                            "name": "Nama Penulis Contoh",
                        },
                    ],
                },
                {"title": "DAFTAR ISI", "is_toc": True, "blocks": []},
            ],
            "chapters": [
                {
                    "title": "BAB I PENDAHULUAN",
                    "blocks": [
                        {"type": "heading", "level": 2, "text": "1.1 Latar Belakang"},
                        {"type": "paragraph", "text": "Pengujian sistem memerlukan standar dokumen yang konsisten dan terukur (Alpha, 2024; Beta, 2025)."},
                    ],
                },
                {
                    "title": "LAMPIRAN",
                    "blocks": [
                        {"type": "heading", "level": 2, "text": "Lampiran A. Kode Program"},
                        {"type": "code", "caption": "Listing A.1 Contoh", "code": "print('ready')"},
                    ],
                },
            ],
            "references": [
                "Alpha, A. (2024). *Pedoman Tata Letak Akademik*. Penerbit Contoh.",
                "Beta, B. (2025). *Pengujian Dokumen Terstruktur*. Penerbit Contoh.",
            ],
        }
        out_fc = self.tmp / "laporan_fc.docx"
        build_docx(spec_fc, "akademik-id", out_fc)

        # Verify right-aligned signature XML with 54pt (1080 twips) gap and no underline
        with zipfile.ZipFile(out_fc, "r") as zf:
            doc_xml = zf.read("word/document.xml").decode("utf-8")
            self.assertIn('w:jc w:val="right"', doc_xml)
            self.assertIn('w:after="1080"', doc_xml)

        rep_fc = audit_docx(out_fc, preset_ref="akademik-id", doc_type="laporan")
        self.assertTrue(rep_fc["summary"]["passed"], json.dumps(rep_fc, indent=2))
        self.assertEqual(rep_fc["tiers"]["tier4_source"]["metrics"]["bibliography_entries"], 2)

        # 2. Custom preset with different_first_page=True & header_right still emits w:titlePg
        split_preset_path = self.tmp / "split-header.json"
        base_preset = json.loads((REPO_ROOT / "skills" / "ForDoc" / "presets" / "akademik-id.json").read_text(encoding="utf-8"))
        base_preset["id"] = "split-header"
        base_preset["chapter"]["different_first_page"] = True
        base_preset["chapter"]["continuation_page_number_pos"] = "header_right"
        split_preset_path.write_text(json.dumps(base_preset, indent=2), encoding="utf-8")

        out_split = self.tmp / "laporan_split.docx"
        build_docx(spec_fc, split_preset_path, out_split)

        rep_split = audit_docx(out_split, preset_ref=split_preset_path, doc_type="laporan")
        self.assertTrue(rep_split["summary"]["passed"], json.dumps(rep_split, indent=2))
        self.assertGreaterEqual(rep_split["tiers"]["tier1_structural"]["metrics"]["titlePg_sections"], 2)

        # 3. Auditing a header-numbered docx against footer_center akademik-id MUST FAIL Tier 1
        rep_mismatch = audit_docx(out_split, preset_ref="akademik-id", doc_type="laporan")
        self.assertFalse(rep_mismatch["summary"]["passed"])
        self.assertEqual(rep_mismatch["tiers"]["tier1_structural"]["status"], "FAIL")

    def test_12_blockquote_abstract_b5_and_artikel_jurnal_preset(self) -> None:
        """Verify native blockquote, abstract + keywords, Markdown > quotes, artikel-jurnal-id preset, and B5 paper geometry."""
        md_art = """---
category: kuliah
doc_type: artikel
title: Kajian Tata Tulis Ilmiah
author: Penulis Uji
---

# Kajian Tata Tulis Ilmiah

## Pendahuluan

Tulisan ilmiah memerlukan kejelasan struktur kalimat dan konsistensi rujukan (Keraf, 2004).

> Kutipan langsung panjang yang terdiri atas banyak kata ditulis terpisah dengan spasi tunggal dan menjorok ke dalam tanpa tanda kutip ganda.

## Simpulan

Penerapan kaidah ejaan meningkatkan keterbacaan naskah (Keraf, 2004).

# DAFTAR PUSTAKA

- Keraf, G. (2004). *Komposisi*. Ende: Nusa Indah.
"""
        spec = markdown_to_spec(md_art)
        self.assertEqual(spec["preset"], "artikel-jurnal-id")
        self.assertTrue(any(b.get("type") == "blockquote" for b in spec["blocks"]))
        spec["blocks"].insert(
            0,
            {
                "type": "abstract",
                "heading": "ABSTRAK",
                "text": "Ringkasan padat mengenai penerapan kaidah bahasa baku pada penulisan artikel jurnal.",
                "keywords": ["artikel ilmiah", "PUEBI", "kutipan"],
            },
        )
        out_art = self.tmp / "artikel.docx"
        build_docx(spec, "artikel-jurnal-id", out_art)
        rep = audit_docx(out_art, preset_ref="artikel-jurnal-id", doc_type="artikel")
        self.assertTrue(rep["summary"]["passed"], json.dumps(rep, indent=2))
        self.assertEqual(rep["summary"]["warnings"], 0, json.dumps(rep, indent=2))

        with zipfile.ZipFile(out_art, "r") as zf:
            doc_xml = zf.read("word/document.xml").decode("utf-8")
            self.assertIn('w:pStyle w:val="BlockQuote"', doc_xml)
            self.assertIn("Kata Kunci: ", doc_xml)

        # Verify B5 paper size support
        b5_preset = json.loads((REPO_ROOT / "skills" / "ForDoc" / "presets" / "artikel-jurnal-id.json").read_text(encoding="utf-8"))
        b5_preset["id"] = "test-b5"
        b5_preset["paper"] = "B5"
        b5_path = self.tmp / "b5.json"
        b5_path.write_text(json.dumps(b5_preset, indent=2), encoding="utf-8")
        out_b5 = self.tmp / "b5.docx"
        build_docx(spec, b5_path, out_b5)
        rep_b5 = audit_docx(out_b5, preset_ref=b5_path, doc_type="artikel")
        self.assertTrue(rep_b5["summary"]["passed"], json.dumps(rep_b5, indent=2))

    def test_13_native_ooxml_footnotes_xml_and_tier4_audit(self) -> None:
        """Inline [^footnote] generates valid OOXML word/footnotes.xml, relationships, and passes Tier 4 audit."""
        spec = {
            "category": "kuliah",
            "doc_type": "makalah",
            "title": "Makalah Berbasis Catatan Kaki",
            "chapters": [
                {
                    "title": "BAB I PENDAHULUAN",
                    "blocks": [
                        {"type": "heading", "level": 2, "text": "1.1 Latar Belakang"},
                        {
                            "type": "paragraph",
                            "text": (
                                "Tradisi ilmiah menekankan pencantuman sumber secara jujur dan runtut."
                                "[^Harun Nasution, *Filsafat Agama* (Jakarta: Bulan Bintang, 1975), hlm. 14.] "
                                "Rujukan ulang langsung cukup memakai singkatan baku.[^Ibid., hlm. 22.]"
                            ),
                        },
                    ],
                }
            ],
            "references": [
                "al-Ghazali, Abu Hamid. (t.th.). *Ihya Ulum al-Din*. Kairo: Dar al-Fikr.",
                "Nasution, Harun. (1975). *Filsafat Agama*. Jakarta: Bulan Bintang.",
            ],
        }
        out_fn = self.tmp / "footnotes.docx"
        build_docx(spec, "akademik-id", out_fn)

        with zipfile.ZipFile(out_fn, "r") as zf:
            names = set(zf.namelist())
            self.assertIn("word/footnotes.xml", names)
            fn_xml = zf.read("word/footnotes.xml").decode("utf-8")
            self.assertIn('w:id="1"', fn_xml)
            self.assertIn('w:id="2"', fn_xml)
            self.assertIn("Filsafat Agama", fn_xml)
            self.assertIn("Ibid., hlm. 22.", fn_xml)
            rels_xml = zf.read("word/_rels/document.xml.rels").decode("utf-8")
            self.assertIn("footnotes.xml", rels_xml)
            ct_xml = zf.read("[Content_Types].xml").decode("utf-8")
            self.assertIn("footnotes+xml", ct_xml)

        rep = audit_docx(out_fn, preset_ref="akademik-id", doc_type="makalah")
        self.assertTrue(rep["summary"]["passed"], json.dumps(rep, indent=2))
        self.assertEqual(rep["tiers"]["tier4_source"]["metrics"]["footnotes_found"], 2)
        self.assertTrue(rep["tiers"]["tier4_source"]["metrics"]["apa_alphabetical_ok"])

    def test_14_puebi_rules_trailing_period_vague_phrases_and_bib_titles(self) -> None:
        """audit_docx warns on trailing period in headings/captions, vague phrases (dan lain-lain), op.cit., and academic titles in bibliography."""
        spec = {
            "category": "kuliah",
            "doc_type": "makalah",
            "title": "Uji Peringatan Kaidah PUEBI",
            "chapters": [
                {
                    "title": "BAB I PENDAHULUAN",
                    "blocks": [
                        {"type": "heading", "level": 2, "text": "1.1 Latar Belakang."},
                        {
                            "type": "paragraph",
                            "text": (
                                "Sistem ini mendukung fitur pemantauan, pencatatan, dan lain-lain sesuai kebutuhan."
                                "[^Nasution, op. cit., hlm. 10.]"
                            ),
                        },
                        {
                            "type": "table",
                            "caption": "Tabel 1.1 Ringkasan Data Uji.",
                            "headers": ["Item", "Nilai"],
                            "rows": [["A", "10"]],
                        },
                    ],
                }
            ],
            "references": [
                "Prof. Dr. Harun Nasution. (1975). *Filsafat Agama*. Jakarta: Bulan Bintang."
            ],
        }
        out_p = self.tmp / "puebi_warn.docx"
        build_docx(spec, "akademik-id", out_p)
        rep = audit_docx(out_p, preset_ref="akademik-id", doc_type="makalah")
        self.assertTrue(rep["summary"]["passed"])  # warnings do not break build
        self.assertGreaterEqual(len(rep["tiers"]["tier2_format"]["metrics"]["trailing_period_headings"]), 2)
        self.assertIn("dan lain-lain", rep["tiers"]["tier3_content"]["metrics"]["vague_academic_phrases"])
        self.assertTrue(rep["tiers"]["tier3_content"]["metrics"]["obsolete_footnote_markers"])
        self.assertTrue(rep["tiers"]["tier4_source"]["metrics"]["bib_academic_titles"])

    def test_15_provenance_dedup_placeholder_doi_uncited_and_vague_float(self) -> None:
        """Tier 4 blocks duplicate DOIs and placeholder DOIs, warns on uncited bibliography entries; Tier 2 warns on vague float refs."""
        bad_prov = {
            "category": "kuliah",
            "doc_type": "makalah",
            "chapters": [
                {
                    "title": "BAB I PENDAHULUAN",
                    "blocks": [
                        {"type": "heading", "level": 2, "text": "1.1 Uji Provenance"},
                        {"type": "paragraph", "text": "Hasil pengujian dirangkum pada tabel di bawah ini mengacu pada penelitian sebelumnya (Alpha, 2024)."},
                        {
                            "type": "table",
                            "caption": "Tabel 1.1 Hasil Pengujian",
                            "headers": ["Metrik", "Nilai"],
                            "rows": [["Akurasi", "94,2%"]],
                        },
                    ],
                }
            ],
            "references": [
                "Alpha, A. (2024). *Kajian Pertama*. https://doi.org/10.1145/1234567",
                "Alpha, A. (2024). *Duplikat DOI Sama*. https://doi.org/10.1145/1234567",
                "Gamma, G. (2025). *Sumber Belum Dikutip*. https://doi.org/10.xxxx/placeholder",
            ],
        }
        out_bad = self.tmp / "bad_prov.docx"
        build_docx(bad_prov, "akademik-id", out_bad)
        rep = audit_docx(out_bad, preset_ref="akademik-id", doc_type="makalah")
        self.assertFalse(rep["summary"]["passed"])
        self.assertEqual(rep["tiers"]["tier4_source"]["status"], "FAIL")
        t4m = rep["tiers"]["tier4_source"]["metrics"]
        self.assertEqual(len(t4m["duplicate_bib_entries"]), 1)
        self.assertEqual(len(t4m["suspicious_source_ids"]), 1)
        self.assertEqual(len(t4m["uncited_bib_entries"]), 1)
        self.assertEqual(len(rep["tiers"]["tier2_format"]["metrics"]["vague_float_references"]), 1)

        clean_prov = {
            "category": "kuliah",
            "doc_type": "tugas",
            "blocks": [
                {"type": "heading", "level": 2, "text": "1.1 Hasil Pengujian"},
                {"type": "paragraph", "text": "Ringkasan metrik disajikan pada Tabel 1.1 berdasarkan protokol evaluasi (Alpha, 2024)."},
                {
                    "type": "table",
                    "caption": "Tabel 1.1 Hasil Pengujian",
                    "headers": ["Metrik", "Nilai"],
                    "rows": [["Akurasi", "94,2%"]],
                },
            ],
            "references": [
                "Alpha, A. (2024). *Kajian Terverifikasi*. https://doi.org/10.1145/1234567",
            ],
        }
        out_ok = self.tmp / "clean_prov.docx"
        build_docx(clean_prov, "akademik-id", out_ok)
        rep_ok = audit_docx(out_ok, preset_ref="akademik-id", doc_type="tugas")
        self.assertTrue(rep_ok["summary"]["passed"], json.dumps(rep_ok, indent=2))
        self.assertEqual(rep_ok["tiers"]["tier2_format"]["metrics"]["vague_float_references"], [])
        self.assertEqual(rep_ok["tiers"]["tier4_source"]["metrics"]["duplicate_bib_entries"], [])
        self.assertEqual(rep_ok["tiers"]["tier4_source"]["metrics"]["uncited_bib_entries"], [])

    def test_16_postgraduate_b5_footnote_restart_grouped_bib_monograf_and_puebi_checks(self) -> None:
        """Verify pascasarjana-b5-id, eachSect footnote restart, LOT/LOF, classified Daftar Kepustakaan, MONOGRAF paper, and new PUEBI/citation warnings."""
        # 1. Clean postgraduate B5 example with LOT, eachSect footnotes, classified Daftar Kepustakaan, and 9-dash repeat author
        ex6 = json.loads((EXAMPLES_DIR / "06-makalah-pascasarjana-b5-footnote.json").read_text(encoding="utf-8"))
        ex6["front_matter"].append({"title": "DAFTAR GAMBAR", "is_lof": True, "blocks": []})
        out_b5 = self.tmp / "pasca_b5.docx"
        build_docx(ex6, "pascasarjana-b5-id", out_b5)

        with zipfile.ZipFile(out_b5, "r") as zf:
            settings_xml = zf.read("word/settings.xml").decode("utf-8")
            doc_xml = zf.read("word/document.xml").decode("utf-8")
            self.assertIn('<w:footnotePr><w:numRestart w:val="eachSect"/></w:footnotePr>', settings_xml)
            self.assertIn('TOC \\h \\z \\c &quot;Tabel&quot;', doc_xml)
            self.assertIn('TOC \\h \\z \\c &quot;Gambar&quot;', doc_xml)
            self.assertIn('w:pStyle w:val="BibliographyHeading"', doc_xml)
            # Chapter opening page uses empty footer when first_page_number_pos == "none"
            self.assertIn('<w:footerReference w:type="first" r:id="rId6"/>', doc_xml)

        rep_b5 = audit_docx(out_b5, preset_ref="pascasarjana-b5-id", doc_type="makalah")
        self.assertTrue(rep_b5["summary"]["passed"], json.dumps(rep_b5, indent=2))
        self.assertEqual(rep_b5["tiers"]["tier1_structural"]["metrics"]["footnote_restart"], "eachSect")
        self.assertTrue(rep_b5["tiers"]["tier4_source"]["metrics"]["apa_alphabetical_ok"])
        self.assertEqual(rep_b5["tiers"]["tier4_source"]["metrics"]["footnote_academic_titles"], [])
        self.assertEqual(rep_b5["tiers"]["tier3_content"]["metrics"]["first_person_academic_hits"], [])
        self.assertEqual(rep_b5["tiers"]["tier3_content"]["metrics"]["punctuation_spacing_hits"], [])

        # 2. Verify MONOGRAF paper size (15.0 x 22.5 cm) and Markdown '# DAFTAR KEPUSTAKAAN'
        md_mono = """---
category: kuliah
doc_type: makalah
title: Uji Monograf dan Daftar Kepustakaan
---
# BAB I PENDAHULUAN

## A. Latar Belakang

Pembahasan mengikuti kaidah penulisan baku (Nasution, 1975).

# DAFTAR KEPUSTAKAAN

- Nasution, Harun. (1975). *Filsafat Agama*. Jakarta: Bulan Bintang.
- ---------. (1986). *Akal dan Wahyu*. Jakarta: UI Press.
"""
        spec_mono = markdown_to_spec(md_mono)
        self.assertEqual(spec_mono.get("references_title"), "DAFTAR KEPUSTAKAAN")
        mono_preset = json.loads((REPO_ROOT / "skills" / "ForDoc" / "presets" / "pascasarjana-b5-id.json").read_text(encoding="utf-8"))
        mono_preset["id"] = "test-monograf"
        mono_preset["paper"] = "MONOGRAF"
        mono_preset["margins_cm"] = {"top": 2.0, "bottom": 2.0, "left": 2.0, "right": 2.0}
        mono_preset["font"]["body_size_pt"] = 11.5
        mono_preset["font"]["footnote_size_pt"] = 9.5
        mono_path = self.tmp / "monograf.json"
        mono_path.write_text(json.dumps(mono_preset, indent=2), encoding="utf-8")
        out_mono = self.tmp / "monograf.docx"
        build_docx(spec_mono, mono_path, out_mono)
        rep_mono = audit_docx(out_mono, preset_ref=mono_path, doc_type="makalah")
        self.assertTrue(rep_mono["summary"]["passed"], json.dumps(rep_mono, indent=2))
        # Repeat-author 9-dash inherits Nasution so zero uncited warnings
        self.assertEqual(rep_mono["tiers"]["tier4_source"]["metrics"]["uncited_bib_entries"], [])

        # 3. Verify Tier 3 & 4 warnings: punctuation spacing, first-person subjectivity (body only), narrative paren citation, footnote author title
        noisy = {
            "category": "kuliah",
            "doc_type": "makalah",
            "front_matter": [
                {
                    "title": "KATA PENGANTAR",
                    "blocks": [
                        {"type": "paragraph", "text": "Saya mengucapkan terima kasih atas bimbingan akademik selama penyusunan makalah ini."},
                    ],
                }
            ],
            "chapters": [
                {
                    "title": "BAB I PENDAHULUAN",
                    "blocks": [
                        {"type": "heading", "level": 2, "text": "1.1 Latar Belakang"},
                        {
                            "type": "paragraph",
                            "text": (
                                "Maka dari itu kami menyajikan analisis yang efektif . "
                                "Menurut (Keraf, 2004), sistematika ilmiah wajib dijaga."
                                "[^Prof. Dr. Harun Nasution, *Filsafat Agama* (Jakarta: Bulan Bintang, 1975), hlm. 10.]"
                            ),
                        },
                    ],
                }
            ],
            "references": [
                "Keraf, G. (2004). *Komposisi*. Ende: Nusa Indah.",
                "Nasution, H. (1975). *Filsafat Agama*. Jakarta: Bulan Bintang.",
            ],
        }
        out_noisy = self.tmp / "noisy_puebi.docx"
        build_docx(noisy, "akademik-id", out_noisy)
        rep_n = audit_docx(out_noisy, preset_ref="akademik-id", doc_type="makalah")
        self.assertTrue(rep_n["summary"]["passed"])  # warnings do not fail build
        self.assertEqual(len(rep_n["tiers"]["tier3_content"]["metrics"]["punctuation_spacing_hits"]), 1)
        # Only body paragraph ('kami') flagged, NOT Kata Pengantar ('Saya')
        self.assertEqual(len(rep_n["tiers"]["tier3_content"]["metrics"]["first_person_academic_hits"]), 1)
        self.assertEqual(len(rep_n["tiers"]["tier4_source"]["metrics"]["narrative_paren_citations"]), 1)
        self.assertEqual(len(rep_n["tiers"]["tier4_source"]["metrics"]["footnote_academic_titles"]), 1)

    def test_17_bundled_6_skill_suite_integrity_and_unified_placeholders(self) -> None:
        """All 6 bundled MIT skills exist without bloat, stay <=800 lines, keep LICENSEs, ship working naskah-id scripts, and audit catches unified placeholders."""
        skills_root = REPO_ROOT / "skills"
        expected_skills = {
            "ForDoc",
            "naskah-id",
            "humanizer",
            "antislop",
            "antislop-copywriting",
            "stop-slop",
        }
        actual_dirs = {p.name for p in skills_root.iterdir() if p.is_dir()}
        self.assertEqual(actual_dirs, expected_skills)

        for sk in sorted(expected_skills):
            sk_dir = skills_root / sk
            sk_md = sk_dir / "SKILL.md"
            self.assertTrue(sk_md.is_file(), f"Missing SKILL.md in {sk}")
            raw_bytes = sk_md.read_bytes()
            self.assertFalse(raw_bytes.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM found in {sk}/SKILL.md")
            text = raw_bytes.decode("utf-8")
            lines = text.splitlines()
            self.assertLessEqual(len(lines), 800, f"{sk}/SKILL.md exceeds 800 lines ({len(lines)})")
            self.assertTrue(text.startswith("---"), f"{sk}/SKILL.md missing YAML frontmatter")
            self.assertRegex(text[:1200], r"(?m)^name:\s*\S+")
            self.assertRegex(text[:1500], r"(?m)^description:\s*\S+")
            if sk != "ForDoc":
                self.assertTrue((sk_dir / "LICENSE").is_file(), f"Missing MIT LICENSE in bundled companion skill {sk}")

        # Verify naskah-id pure MIT compliance (no CC BY-SA contoh/korpus) and working stdlib scripts
        naskah_dir = skills_root / "naskah-id"
        self.assertFalse((naskah_dir / "contoh" / "korpus").exists(), "CC BY-SA contoh/korpus must not be bundled in MIT repo")
        periksa_py = naskah_dir / "scripts" / "periksa.py"
        openalex_py = naskah_dir / "scripts" / "openalex.py"
        self.assertTrue(periksa_py.is_file())
        self.assertTrue(openalex_py.is_file())

        # Smoke-test periksa.py on a real built .docx and openalex.py --help
        sample_spec = json.loads((EXAMPLES_DIR / "05-artikel-jurnal-id.json").read_text(encoding="utf-8"))
        sample_docx = self.tmp / "periksa_smoke.docx"
        build_docx(sample_spec, sample_spec.get("preset"), sample_docx)
        proc_p = subprocess.run([sys.executable, str(periksa_py), str(sample_docx)], capture_output=True, text=True)
        self.assertIn(proc_p.returncode, (0, 1), proc_p.stderr)
        proc_o = subprocess.run([sys.executable, str(openalex_py), "--help"], capture_output=True, text=True)
        self.assertEqual(proc_o.returncode, 0, proc_o.stderr)

        # Verify unified placeholder detection catches naskah-id [PERLU DATA] and [PERLU RUJUKAN] alongside [DIISI PENGGUNA]
        ph_spec = {
            "category": "kuliah",
            "doc_type": "tugas",
            "blocks": [
                {"type": "heading", "level": 2, "text": "1.1 Uji Penanda Terpadu"},
                {
                    "type": "paragraph",
                    "text": (
                        "Nilai pengujian sementara adalah [PERLU DATA: hasil uji latensi] "
                        "berdasarkan kajian awal [PERLU RUJUKAN: sumber arsitektur jaringan] "
                        "yang disusun oleh [DIISI PENGGUNA: Nama Penyusun]."
                    ),
                },
            ],
        }
        ph_docx = self.tmp / "unified_placeholders.docx"
        build_docx(ph_spec, "akademik-id", ph_docx)
        rep_ph = audit_docx(ph_docx, preset_ref="akademik-id", doc_type="tugas")
        self.assertTrue(rep_ph["summary"]["passed"])
        self.assertEqual(rep_ph["tiers"]["tier3_content"]["metrics"]["placeholder_count"], 3)


if __name__ == "__main__":
    unittest.main()
