"""ForDoc v0.1 5-Tier QA OOXML Auditor (Zero External Dependencies).

Inspects any .docx archive across 5 QA tiers:
  Tier 1 - Structural OOXML (ZIP/XML integrity, Heading styles, w:titlePg, native TOC/PAGE, empty-paragraph spam, subheading numbering consistency)
  Tier 2 - Format (paper size, margins vs preset, font family/size, spacing, caption placement & numbering sequence)
  Tier 3 - Content & Hygiene (word count, placeholders, em/en-dash, AI cliches)
  Tier 4 - Source Integrity (APA parenthetical & IEEE numeric citations <-> Bibliography consistency + APA alphabetical check)
  Tier 5 - Visual QA (optional LibreOffice render or honest VISUAL_QA = NOT_AVAILABLE)

Usage:
    python scripts/audit_docx.py doc.docx [--preset akademik-id] [--doc-type makalah] [--json]
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ooxml_core import (
    W_NS,
    cm_to_twips,
    get_paper_twips,
    line_spacing_to_val,
    load_preset,
    pt_to_half_pt,
)

W = f"{{{W_NS}}}"

AI_CLICHES = [
    "di era digital saat ini",
    "tidak dapat dipungkiri bahwa",
    "dalam dunia yang terus berkembang",
    "secara keseluruhan, dapat disimpulkan bahwa hal ini sangat penting",
    "delve into",
    "rich tapestry",
    "it is important to note that",
]

VAGUE_ACADEMIC_RE = re.compile(
    r"\b(?:dan\s+lain-lain|dan\s+sebagainya|yang\s+sebesar-besarnya|dll\.|dsb\.)\b",
    re.IGNORECASE,
)
OLD_LATIN_NOTE_RE = re.compile(r"\b(?:op\.?\s*cit\.?|loc\.?\s*cit\.?)\b", re.IGNORECASE)
BIB_TITLE_RE = re.compile(
    r"(?:^H\.\s+[A-Z]|(?:^|[\s,])(?:Prof\.|Dr\.|Ir\.|Drs\.|Dra\.|Hj\.|S\.Kom\.|S\.Pd\.|S\.T\.|S\.E\.|S\.H\.|M\.Kom\.|M\.Pd\.|M\.Si\.|M\.T\.|M\.Ag\.|Ph\.D\.))",
)
VALID_END_ABBR_RE = re.compile(r"(?:\bet\s+al\.|\bdkk\.|\bt\.t\.|\bt\.p\.|\bt\.th\.|\.{3})$", re.IGNORECASE)

PLACEHOLDER_RE = re.compile(r"\[(?:DIISI[^]]*|DATA CONTOH|SAMPLE DATA|SCREENSHOT REQUIRED[^]]*)\]")
MANUAL_TOC_RE = re.compile(r".{3,}\.{5,}\s*\d+\s*$")
CITATION_PAREN_RE = re.compile(r"\(([A-Z][A-Za-z'`-]+(?:\s+(?:&|dan|and)\s+[A-Z][A-Za-z'`-]+|\s+et\s+al\.)?),\s*(\d{4}[a-z]?)\)")
CITATION_IEEE_RE = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")
IEEE_BIB_PREFIX_RE = re.compile(r"^\[(\d+)\]\s+")
CAPTION_NUM_RE = re.compile(r"^(Tabel|Gambar)\s+(\d+(?:\.\d+)?)\b", re.IGNORECASE)
SUBHEAD_DECIMAL_RE = re.compile(r"^\d+\.\d+(?:\.\d+)?\s+")
SUBHEAD_ALPHA_RE = re.compile(r"^[A-Z]\.\s+")


def _p_text(p_elem: ET.Element) -> str:
    return "".join(t.text or "" for t in p_elem.iter(f"{W}t"))


def _p_style(p_elem: ET.Element) -> str:
    ppr = p_elem.find(f"{W}pPr")
    if ppr is None:
        return ""
    ps = ppr.find(f"{W}pStyle")
    return ps.attrib.get(f"{W}val", "") if ps is not None else ""


def _has_drawing_or_break(p_elem: ET.Element) -> bool:
    if p_elem.find(f".//{W}drawing") is not None:
        return True
    if p_elem.find(f".//{W}br") is not None:
        return True
    ppr = p_elem.find(f"{W}pPr")
    if ppr is not None and ppr.find(f"{W}sectPr") is not None:
        return True
    return False


def audit_docx(
    docx_path: str | Path,
    preset_ref: str | Path | None = None,
    doc_type: str | None = None,
    render_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Run 5-Tier QA audit on a .docx file and return a structured report."""
    path = Path(docx_path)
    preset = load_preset(preset_ref) if preset_ref else None
    dtype = (doc_type or "").strip().lower()

    report: dict[str, Any] = {
        "file": str(path),
        "preset": preset["id"] if preset and "id" in preset else (str(preset_ref) if preset_ref else None),
        "doc_type": dtype or None,
        "tiers": {
            "tier1_structural": {"status": "PASS", "failures": [], "warnings": [], "metrics": {}},
            "tier2_format": {"status": "PASS", "failures": [], "warnings": [], "metrics": {}},
            "tier3_content": {"status": "PASS", "failures": [], "warnings": [], "metrics": {}},
            "tier4_source": {"status": "PASS", "failures": [], "warnings": [], "metrics": {}},
            "tier5_visual": {"status": "NOT_AVAILABLE", "failures": [], "warnings": [], "metrics": {}},
        },
        "summary": {"passed": False, "critical_failures": 0, "warnings": 0},
    }

    t1 = report["tiers"]["tier1_structural"]
    t2 = report["tiers"]["tier2_format"]
    t3 = report["tiers"]["tier3_content"]
    t4 = report["tiers"]["tier4_source"]
    t5 = report["tiers"]["tier5_visual"]

    if not path.is_file():
        t1["failures"].append(f"Berkas tidak ditemukan: {path}")
        t1["status"] = "FAIL"
        report["summary"]["critical_failures"] = 1
        return report

    # --- Tier 1: Structural OOXML ---
    try:
        zf = zipfile.ZipFile(path, "r")
    except zipfile.BadZipFile:
        t1["failures"].append("Berkas bukan arsip ZIP/.docx yang valid.")
        t1["status"] = "FAIL"
        report["summary"]["critical_failures"] = 1
        return report

    with zf:
        names = set(zf.namelist())
        required_parts = ["[Content_Types].xml", "_rels/.rels", "word/document.xml"]
        for req in required_parts:
            if req not in names:
                t1["failures"].append(f"Bagian wajib OOXML hilang: {req}")

        xml_errors = 0
        parsed_parts: dict[str, ET.Element] = {}
        for name in sorted(names):
            if name.endswith(".xml") or name.endswith(".rels"):
                try:
                    parsed_parts[name] = ET.fromstring(zf.read(name))
                except ET.ParseError as exc:
                    xml_errors += 1
                    t1["failures"].append(f"XML tidak valid pada {name}: {exc}")

        if "word/document.xml" not in parsed_parts:
            t1["status"] = "FAIL"
            report["summary"]["critical_failures"] = len(t1["failures"])
            return report

        doc_root = parsed_parts["word/document.xml"]
        body = doc_root.find(f"{W}body")
        if body is None:
            t1["failures"].append("Elemen <w:body> hilang pada word/document.xml.")
            t1["status"] = "FAIL"
            report["summary"]["critical_failures"] = len(t1["failures"])
            return report

        body_children = list(body)
        paragraphs = [el for el in body_children if el.tag == f"{W}p"]
        all_paragraphs = list(doc_root.iter(f"{W}p"))

        headings = [p for p in all_paragraphs if _p_style(p).lower().startswith("heading")]
        sect_prs = list(doc_root.iter(f"{W}sectPr"))
        title_pg_count = sum(1 for sp in sect_prs if sp.find(f"{W}titlePg") is not None)

        all_instr = " ".join(
            (el.text or "")
            for part_name, root in parsed_parts.items()
            if part_name.startswith("word/") and part_name.endswith(".xml")
            for el in root.iter(f"{W}instrText")
        )
        has_native_toc = "TOC" in all_instr.upper()
        has_native_page = "PAGE" in all_instr.upper()

        # Check consecutive empty paragraphs (manual Enter spam)
        consec_empty = 0
        max_consec_empty = 0
        for el in body_children:
            if el.tag == f"{W}p" and not _p_text(el).strip() and not _has_drawing_or_break(el):
                consec_empty += 1
                if consec_empty > max_consec_empty:
                    max_consec_empty = consec_empty
            else:
                consec_empty = 0

        if max_consec_empty >= 2:
            t1["failures"].append(
                f"Terdeteksi {max_consec_empty} paragraf kosong berturut-turut (spam Enter manual)."
            )

        manual_toc_hits = [
            _p_text(p).strip()[:80]
            for p in all_paragraphs
            if MANUAL_TOC_RE.match(_p_text(p).strip())
        ]
        if manual_toc_hits:
            t1["failures"].append(
                f"Terdeteksi Daftar Isi titik-titik manual ({len(manual_toc_hits)} baris); wajib pakai field TOC native."
            )

        if dtype in ("makalah", "laporan"):
            if not headings:
                t1["failures"].append("Dokumen makalah/laporan wajib memakai Heading semantik (Heading1/Heading2).")
            ch_cfg = preset.get("chapter", {}) if preset else {}
            if ch_cfg.get("different_first_page", False) and title_pg_count == 0:
                t1["failures"].append("Preset meminta halaman awal Bab berbeda (<w:titlePg/>), tetapi 0 section memilikinya.")
            if ch_cfg.get("continuation_page_number_pos") == "footer_center" and not ch_cfg.get("different_first_page", False):
                # Ensure no section uses a header PAGE field when preset mandates all page numbers bottom-center
                rels_root = parsed_parts.get("word/_rels/document.xml.rels")
                hdr_page_rids: set[str] = set()
                if rels_root is not None:
                    for rel in rels_root:
                        target = rel.attrib.get("Target", "")
                        part_key = f"word/{target.lstrip('/')}" if not target.startswith("word/") else target
                        part_xml = parsed_parts.get(part_key)
                        if "header" in target.lower() and part_xml is not None:
                            part_instr = " ".join((el.text or "") for el in part_xml.iter(f"{W}instrText")).upper()
                            if "PAGE" in part_instr:
                                hdr_page_rids.add(rel.attrib.get("Id", ""))
                R_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
                bad_hdr_refs = [
                    hr.attrib.get(R_ID)
                    for sp in sect_prs
                    for hr in sp.findall(f"{W}headerReference")
                    if hr.attrib.get(R_ID) in hdr_page_rids
                ]
                if bad_hdr_refs:
                    t1["failures"].append(
                        f"Preset meminta semua nomor halaman bawah rata tengah (footer_center), tetapi {len(bad_hdr_refs)} section masih memakai nomor halaman di header."
                    )
            if not has_native_page:
                t1["failures"].append("Field nomor halaman native (PAGE) tidak ditemukan di header/footer.")

        # Check mixed subheading numbering styles (Cara 1: A. vs Cara 2: 1.1)
        h2_texts = [_p_text(p).strip() for p in headings if _p_style(p).lower() == "heading2"]
        has_dec_sub = any(SUBHEAD_DECIMAL_RE.match(t) for t in h2_texts)
        has_alpha_sub = any(SUBHEAD_ALPHA_RE.match(t) for t in h2_texts)
        if has_dec_sub and has_alpha_sub:
            t1["failures"].append(
                "Sistem penomoran subbab tercampur (Cara 1 'A.' dan Cara 2 '1.1'); pilih satu sistem saja secara konsisten."
            )

        t1["metrics"] = {
            "xml_parts_checked": len(parsed_parts),
            "xml_errors": xml_errors,
            "headings_count": len(headings),
            "sections_count": len(sect_prs),
            "titlePg_sections": title_pg_count,
            "has_native_toc": has_native_toc,
            "has_native_page": has_native_page,
            "max_consecutive_empty_paragraphs": max_consec_empty,
            "mixed_subheading_numbering": bool(has_dec_sub and has_alpha_sub),
        }
        if t1["failures"]:
            t1["status"] = "FAIL"

        # --- Tier 2: Format ---
        font_counts: collections.Counter[str] = collections.Counter()
        size_counts: collections.Counter[int] = collections.Counter()
        line_counts: collections.Counter[int] = collections.Counter()
        for p in paragraphs:
            st = _p_style(p)
            if st in ("CodeBlock", "BlockQuote", "FootnoteText"):
                continue
            ppr = p.find(f"{W}pPr")
            if ppr is not None:
                sp = ppr.find(f"{W}spacing")
                if sp is not None and f"{W}line" in sp.attrib:
                    try:
                        line_counts[int(sp.attrib[f"{W}line"])] += 1
                    except ValueError:
                        pass
            for r in p.findall(f"{W}r"):
                rpr = r.find(f"{W}rPr")
                if rpr is not None:
                    rf = rpr.find(f"{W}rFonts")
                    if rf is not None:
                        fam = rf.attrib.get(f"{W}ascii") or rf.attrib.get(f"{W}hAnsi")
                        if fam:
                            font_counts[fam] += 1
                    sz = rpr.find(f"{W}sz")
                    if sz is not None and f"{W}val" in sz.attrib:
                        try:
                            size_counts[int(sz.attrib[f"{W}val"])] += 1
                        except ValueError:
                            pass

        dom_font = font_counts.most_common(1)[0][0] if font_counts else None
        dom_sz = size_counts.most_common(1)[0][0] if size_counts else None
        dom_line = line_counts.most_common(1)[0][0] if line_counts else None

        if preset:
            exp_w, exp_h = get_paper_twips(preset["paper"])
            m = preset["margins_cm"]
            exp_m = {
                "top": cm_to_twips(m["top"]),
                "bottom": cm_to_twips(m["bottom"]),
                "left": cm_to_twips(m["left"]),
                "right": cm_to_twips(m["right"]),
            }
            tol = 35
            for idx, sp in enumerate(sect_prs, 1):
                pgsz = sp.find(f"{W}pgSz")
                if pgsz is not None:
                    w_val = int(pgsz.attrib.get(f"{W}w", 0))
                    h_val = int(pgsz.attrib.get(f"{W}h", 0))
                    if abs(w_val - exp_w) > tol or abs(h_val - exp_h) > tol:
                        t2["failures"].append(
                            f"Section {idx}: ukuran kertas ({w_val}x{h_val} twips) tidak sesuai preset {preset['paper']} ({exp_w}x{exp_h})."
                        )
                pgmar = sp.find(f"{W}pgMar")
                if pgmar is not None:
                    for side, exp_val in exp_m.items():
                        got = int(pgmar.attrib.get(f"{W}{side}", -1))
                        if abs(got - exp_val) > tol:
                            t2["failures"].append(
                                f"Section {idx}: margin {side} ({got} twips) tidak sesuai preset ({exp_val} twips)."
                            )

            exp_font = preset["font"]["body_family"]
            exp_sz = pt_to_half_pt(preset["font"]["body_size_pt"])
            exp_line = line_spacing_to_val(preset["spacing"]["body_line"])
            if dom_font and dom_font.lower() != exp_font.lower():
                t2["failures"].append(f"Font dominan '{dom_font}' tidak sesuai preset '{exp_font}'.")
            if dom_sz and dom_sz != exp_sz:
                t2["warnings"].append(f"Ukuran font dominan {dom_sz / 2:.1f} pt berbeda dari preset {exp_sz / 2:.1f} pt.")
            if dom_line and abs(dom_line - exp_line) > 30 and dtype in ("makalah", "laporan"):
                t2["warnings"].append(f"Spasi dominan ({dom_line / 240:.2f}) berbeda dari preset ({exp_line / 240:.2f}).")

        # Caption position AND sequential numbering check (Tabel above, Gambar below, no duplicates/skips)
        caption_seq: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
        for i, el in enumerate(body_children):
            if el.tag == f"{W}p":
                txt = _p_text(el).strip()
                if re.match(r"^Tabel\s+\d+", txt, re.IGNORECASE):
                    nxt = body_children[i + 1] if i + 1 < len(body_children) else None
                    if nxt is None or nxt.tag != f"{W}tbl":
                        t2["failures"].append(f"Caption tabel tidak berada tepat di atas tabel: '{txt[:60]}'")
                if re.match(r"^Gambar\s+\d+", txt, re.IGNORECASE):
                    prev = body_children[i - 1] if i - 1 >= 0 else None
                    prev_ok = prev is not None and (
                        prev.tag == f"{W}tbl" or prev.find(f".//{W}drawing") is not None
                    )
                    if not prev_ok:
                        t2["failures"].append(f"Caption gambar tidak berada tepat di bawah gambar: '{txt[:60]}'")
                m_cap = CAPTION_NUM_RE.match(txt)
                if m_cap:
                    kind = m_cap.group(1).capitalize()
                    num_str = m_cap.group(2)
                    if "." in num_str:
                        grp, seq_n = num_str.split(".", 1)
                        caption_seq[(kind, grp)].append(int(seq_n))
                    else:
                        caption_seq[(kind, "flat")].append(int(num_str))

        for (kind, grp), nums in caption_seq.items():
            expected = list(range(1, len(nums) + 1))
            if nums != expected:
                lbl = f"{kind} bab {grp}" if grp != "flat" else kind
                t2["failures"].append(
                    f"Nomor urut caption {lbl} tidak berurutan/duplikat: ditemukan {nums}, seharusnya {expected}."
                )

        # PUEBI rule: headings and table/figure captions must NOT end with a trailing period
        trailing_period_headings: list[str] = []
        for h in headings:
            htxt = _p_text(h).strip()
            if htxt.endswith(".") and not VALID_END_ABBR_RE.search(htxt):
                trailing_period_headings.append(htxt[:60])
        for el in body_children:
            if el.tag == f"{W}p":
                txt = _p_text(el).strip()
                if CAPTION_NUM_RE.match(txt) and txt.endswith(".") and not VALID_END_ABBR_RE.search(txt):
                    trailing_period_headings.append(txt[:60])
        if trailing_period_headings:
            t2["warnings"].append(
                f"Judul bab/subbab/caption tidak diakhiri titik (PUEBI): {trailing_period_headings[:5]}"
            )

        t2["metrics"] = {
            "dominant_font": dom_font,
            "dominant_size_pt": (dom_sz / 2.0) if dom_sz else None,
            "dominant_line_spacing": round(dom_line / 240.0, 2) if dom_line else None,
            "trailing_period_headings": trailing_period_headings,
        }
        if t2["failures"]:
            t2["status"] = "FAIL"

        # --- Tier 3: Content & Hygiene ---
        all_texts = [_p_text(p) for p in all_paragraphs]
        full_text = "\n".join(all_texts)
        words = re.findall(r"\b\w+\b", full_text)
        placeholders = PLACEHOLDER_RE.findall(full_text)
        em_dashes = full_text.count("\u2014")
        en_dashes = full_text.count("\u2013")
        low_full = full_text.lower()
        cliche_hits = [c for c in AI_CLICHES if c in low_full]
        vague_hits = sorted(set(m.group(0).lower() for m in VAGUE_ACADEMIC_RE.finditer(full_text))) if dtype in ("makalah", "laporan", "artikel", "tugas") else []

        # Inspect footnotes text as well for obsolete op.cit./loc.cit.
        fn_root = parsed_parts.get("word/footnotes.xml")
        fn_texts: list[str] = []
        fn_ids_defined: set[int] = set()
        if fn_root is not None:
            for fn_el in fn_root.findall(f"{W}footnote"):
                raw_id = fn_el.attrib.get(f"{W}id", "")
                try:
                    fid = int(raw_id)
                except ValueError:
                    continue
                if fid >= 1:
                    fn_ids_defined.add(fid)
                    fn_texts.append("".join(t.text or "" for t in fn_el.iter(f"{W}t")).strip())
        notes_blob = full_text + "\n" + "\n".join(fn_texts)
        old_latin_hits = sorted(set(m.group(0) for m in OLD_LATIN_NOTE_RE.finditer(notes_blob)))

        if len(words) < 10:
            t3["failures"].append(f"Konten dokumen terlalu kosong ({len(words)} kata).")
        if em_dashes > 0 or en_dashes > 0:
            t3["failures"].append(
                f"Terdeteksi em-dash ({em_dashes}) / en-dash ({en_dashes}); ganti dengan tanda hubung biasa atau koma."
            )
        if cliche_hits:
            t3["warnings"].append(f"Frasa klise AI terdeteksi: {', '.join(cliche_hits)}")
        if vague_hits:
            t3["warnings"].append(
                f"Frasa tak spesifik dalam karya ilmiah ({', '.join(vague_hits)}); ganti dengan rincian konkret."
            )
        if old_latin_hits:
            t3["warnings"].append(
                f"Singkatan catatan kaki usang ({', '.join(old_latin_hits)}); gunakan 'Ibid.' atau gaya short-title (Nama Belakang, Judul Singkat, hlm. X)."
            )
        if placeholders:
            t3["warnings"].append(
                f"Terdapat {len(placeholders)} placeholder yang masih perlu dilengkapi pengguna: {placeholders[:5]}"
            )

        t3["metrics"] = {
            "word_count": len(words),
            "placeholder_count": len(placeholders),
            "em_dash_count": em_dashes,
            "en_dash_count": en_dashes,
            "cliche_hits": cliche_hits,
            "vague_academic_phrases": vague_hits,
            "obsolete_footnote_markers": old_latin_hits,
        }
        if t3["failures"]:
            t3["status"] = "FAIL"

        # --- Tier 4: Source Integrity ---
        bib_entries: list[str] = []
        in_bib = False
        body_for_citations: list[str] = []
        for p in paragraphs:
            txt = _p_text(p).strip()
            st = _p_style(p)
            if txt.upper() in ("DAFTAR PUSTAKA", "REFERENCES", "BIBLIOGRAFI"):
                in_bib = True
                continue
            if in_bib and (
                txt.upper().startswith("LAMPIRAN")
                or txt.upper().startswith("APPENDIX")
                or st == "Heading 1"
            ):
                in_bib = False
            if in_bib or st == "Bibliography":
                if txt:
                    bib_entries.append(txt)
            else:
                body_for_citations.append(txt)

        body_joined = "\n".join(body_for_citations)
        citations = CITATION_PAREN_RE.findall(body_joined)
        ieee_nums: list[int] = []
        for match_str in CITATION_IEEE_RE.findall(body_joined):
            for part in match_str.split(","):
                part = part.strip()
                if part.isdigit():
                    ieee_nums.append(int(part))

        missing_in_bib: list[str] = []
        bib_blob = "\n".join(bib_entries).lower()
        for author, year in citations:
            surname = author.split()[0].lower().rstrip(",")
            if surname not in bib_blob or year.lower() not in bib_blob:
                tag = f"({author}, {year})"
                if tag not in missing_in_bib:
                    missing_in_bib.append(tag)

        # IEEE numeric citation check ([1], [2]) against numbered [N] entries or bibliography count
        ieee_bib_ids = {
            int(m.group(1))
            for entry in bib_entries
            if (m := IEEE_BIB_PREFIX_RE.match(entry)) is not None
        }
        missing_ieee: list[str] = []
        for num in sorted(set(ieee_nums)):
            if ieee_bib_ids:
                if num not in ieee_bib_ids:
                    missing_ieee.append(f"[{num}]")
            elif num < 1 or num > len(bib_entries):
                missing_ieee.append(f"[{num}]")

        if (citations or ieee_nums) and not bib_entries:
            t4["failures"].append("Terdapat sitasi dalam teks tetapi Daftar Pustaka tidak ditemukan.")
        else:
            if missing_in_bib:
                t4["failures"].append(f"Sitasi APA berikut belum muncul di Daftar Pustaka: {', '.join(missing_in_bib)}")
            if missing_ieee:
                t4["failures"].append(f"Sitasi IEEE berikut belum muncul di Daftar Pustaka: {', '.join(missing_ieee)}")

        # Native OOXML footnotes cross-check
        fn_refs_in_doc: list[int] = []
        for fnr in doc_root.iter(f"{W}footnoteReference"):
            rid = fnr.attrib.get(f"{W}id", "")
            if rid.isdigit():
                fn_refs_in_doc.append(int(rid))
        missing_fn_defs = sorted(set(fn_refs_in_doc) - fn_ids_defined)
        if missing_fn_defs:
            t4["failures"].append(
                f"Referensi catatan kaki tidak memiliki definisi pada word/footnotes.xml: {missing_fn_defs}"
            )
        if fn_refs_in_doc and not bib_entries and dtype in ("makalah", "laporan", "artikel"):
            t4["warnings"].append(
                "Dokumen memakai catatan kaki rujukan, tetapi Daftar Pustaka belum ditemukan."
            )

        # Alphabetical order check for APA/Indonesian bibliography (skip IEEE [1] & repeat-author dashes; ignore Arabic 'al-')
        apa_sorted_ok = True
        if len(bib_entries) >= 2 and not ieee_bib_ids:
            sortable = [
                re.sub(r"^(?:al-|el-)", "", e.strip(), flags=re.IGNORECASE).lower()
                for e in bib_entries
                if not re.match(r"^[-_]{3,}", e.strip())
            ]
            if len(sortable) >= 2 and sortable != sorted(sortable):
                apa_sorted_ok = False
                t4["warnings"].append("Daftar Pustaka gaya APA belum terurut alfabetis A-Z.")

        # Academic titles in bibliography author names (prohibited across Indonesian academic style guides)
        bib_title_hits = [
            e[:60]
            for e in bib_entries
            if BIB_TITLE_RE.search(
                re.split(r"\(\s*(?:\d{4}|t\.th\.|n\.d\.)", e, maxsplit=1, flags=re.IGNORECASE)[0][:80]
            )
        ]
        if bib_title_hits:
            t4["warnings"].append(
                f"Gelar akademik terdeteksi pada nama penulis di Daftar Pustaka (hapus gelar): {bib_title_hits[:3]}"
            )

        t4["metrics"] = {
            "apa_citations_found": len(citations),
            "ieee_citations_found": len(ieee_nums),
            "footnotes_found": len(fn_refs_in_doc),
            "bibliography_entries": len(bib_entries),
            "unmatched_citations": missing_in_bib + missing_ieee,
            "apa_alphabetical_ok": apa_sorted_ok,
            "bib_academic_titles": bib_title_hits,
        }
        if t4["failures"]:
            t4["status"] = "FAIL"

        # --- Tier 5: Visual QA (Honest Tool Availability) ---
        soffice = shutil.which("soffice") or (
            r"C:\Program Files\LibreOffice\program\soffice.exe"
            if Path(r"C:\Program Files\LibreOffice\program\soffice.exe").is_file()
            else None
        )
        if soffice and render_dir:
            out_dir = Path(render_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            proc = subprocess.run(
                [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), str(path)],
                capture_output=True,
                text=True,
            )
            pdf_out = out_dir / f"{path.stem}.pdf"
            if proc.returncode == 0 and pdf_out.is_file():
                t5["status"] = "PASS"
                t5["metrics"] = {"renderer": "soffice", "pdf_path": str(pdf_out)}
            else:
                t5["status"] = "NOT_AVAILABLE"
                t5["warnings"].append("VISUAL_QA = NOT_AVAILABLE (konversi PDF LibreOffice gagal).")
        else:
            t5["status"] = "NOT_AVAILABLE"
            t5["metrics"] = {"renderer": "none", "note": "VISUAL_QA = NOT_AVAILABLE (soffice/LibreOffice tidak terpasang atau --render-dir tidak diberikan)."}

    crit = sum(len(report["tiers"][k]["failures"]) for k in report["tiers"])
    warns = sum(len(report["tiers"][k]["warnings"]) for k in report["tiers"])
    report["summary"] = {
        "passed": crit == 0,
        "critical_failures": crit,
        "warnings": warns,
    }
    return report


def _print_text_report(report: dict[str, Any]) -> None:
    print(f"=== ForDoc 5-Tier QA Audit: {report['file']} ===")
    for name, data in report["tiers"].items():
        print(f"[{data['status']}] {name}")
        for f in data["failures"]:
            print(f"  - FAIL: {f}")
        for w in data["warnings"]:
            print(f"  - WARN: {w}")
    s = report["summary"]
    verdict = "PASS" if s["passed"] else "FAIL"
    print(f"=== VERDICT: {verdict} (failures={s['critical_failures']}, warnings={s['warnings']}) ===")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ForDoc v0.1 5-Tier QA OOXML Auditor")
    parser.add_argument("docx", help="Path to .docx file to audit")
    parser.add_argument("--preset", default=None, help="Preset ID or path to validate against")
    parser.add_argument("--doc-type", default=None, help="Document type (tugas, makalah, laporan, kantor)")
    parser.add_argument("--render-dir", default=None, help="Optional directory for LibreOffice PDF render (Tier 5)")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args(argv)

    rep = audit_docx(args.docx, preset_ref=args.preset, doc_type=args.doc_type, render_dir=args.render_dir)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        _print_text_report(rep)
    return 0 if rep["summary"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
