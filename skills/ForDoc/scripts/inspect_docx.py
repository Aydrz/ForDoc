"""ForDoc v0.1 Automatic .docx Style & Preset Extractor (Zero Dependencies).

Inspects any existing .docx template (from a university, ministry, or company)
and extracts paper size, margins, dominant font, line spacing, indents, and
chapter layout into a reusable ForDoc JSON preset.

Usage:
    python scripts/inspect_docx.py template.docx [--export-preset presets/custom.json] [--json]
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ooxml_core import PAPER_SIZES_CM, W_NS, cm_to_twips

W = f"{{{W_NS}}}"


def _twips_to_cm(twips: int) -> float:
    return round(float(twips) / 566.9291338582677, 2)


def _closest_paper(w_twips: int, h_twips: int) -> str:
    best_name = "A4"
    best_diff = 10**9
    for name, (w_cm, h_cm) in PAPER_SIZES_CM.items():
        diff = abs(w_twips - cm_to_twips(w_cm)) + abs(h_twips - cm_to_twips(h_cm))
        if diff < best_diff:
            best_diff = diff
            best_name = name
    return best_name


def _p_style(p_elem: ET.Element) -> str:
    ppr = p_elem.find(f"{W}pPr")
    if ppr is None:
        return ""
    ps = ppr.find(f"{W}pStyle")
    return ps.attrib.get(f"{W}val", "") if ps is not None else ""


def _p_text(p_elem: ET.Element) -> str:
    return "".join(t.text or "" for t in p_elem.iter(f"{W}t"))


def inspect_docx(docx_path: str | Path) -> dict[str, Any]:
    """Extract structural and typographic measurements from a .docx file."""
    path = Path(docx_path)
    if not path.is_file():
        raise FileNotFoundError(f"Berkas tidak ditemukan: {path}")

    with zipfile.ZipFile(path, "r") as zf:
        doc_root = ET.fromstring(zf.read("word/document.xml"))
        styles_root = (
            ET.fromstring(zf.read("word/styles.xml"))
            if "word/styles.xml" in zf.namelist()
            else None
        )

    # Fallback defaults from styles.xml
    default_font = "Times New Roman"
    default_sz_pt = 12.0
    default_line = 1.5
    if styles_root is not None:
        rf = styles_root.find(f".//{W}rPrDefault//{W}rFonts")
        if rf is not None:
            default_font = rf.attrib.get(f"{W}ascii") or rf.attrib.get(f"{W}hAnsi") or default_font
        sz = styles_root.find(f".//{W}rPrDefault//{W}sz")
        if sz is not None and f"{W}val" in sz.attrib:
            default_sz_pt = round(int(sz.attrib[f"{W}val"]) / 2.0, 1)
        sp = styles_root.find(f".//{W}pPrDefault//{W}spacing")
        if sp is not None and f"{W}line" in sp.attrib:
            default_line = round(int(sp.attrib[f"{W}line"]) / 240.0, 2)

    sect_prs = list(doc_root.iter(f"{W}sectPr"))
    paper_name = "A4"
    paper_cm = [21.0, 29.7]
    margins_cm = {"top": 4.0, "bottom": 3.0, "left": 4.0, "right": 3.0}
    has_title_pg = False
    has_lower_roman = False

    if sect_prs:
        # Use last/main body section for primary paper & margin geometry
        main_sp = sect_prs[-1]
        pgsz = main_sp.find(f"{W}pgSz")
        if pgsz is not None:
            w_t = int(pgsz.attrib.get(f"{W}w", cm_to_twips(21.0)))
            h_t = int(pgsz.attrib.get(f"{W}h", cm_to_twips(29.7)))
            paper_name = _closest_paper(w_t, h_t)
            paper_cm = [_twips_to_cm(w_t), _twips_to_cm(h_t)]
        pgmar = main_sp.find(f"{W}pgMar")
        if pgmar is not None:
            for side in ("top", "bottom", "left", "right"):
                if f"{W}{side}" in pgmar.attrib:
                    margins_cm[side] = _twips_to_cm(int(pgmar.attrib[f"{W}{side}"]))
        has_title_pg = any(sp.find(f"{W}titlePg") is not None for sp in sect_prs)
        for sp in sect_prs:
            pn = sp.find(f"{W}pgNumType")
            if pn is not None and pn.attrib.get(f"{W}fmt") == "lowerRoman":
                has_lower_roman = True

    font_counts: collections.Counter[str] = collections.Counter()
    sz_counts: collections.Counter[float] = collections.Counter()
    line_counts: collections.Counter[float] = collections.Counter()
    align_counts: collections.Counter[str] = collections.Counter()
    indent_counts: collections.Counter[float] = collections.Counter()
    h1_sizes: list[float] = []
    h1_centered = 0
    h1_upper = 0
    h1_total = 0

    body = doc_root.find(f"{W}body")
    body_ps = [el for el in (list(body) if body is not None else []) if el.tag == f"{W}p"]

    for p in body_ps:
        st = _p_style(p)
        txt = _p_text(p).strip()
        ppr = p.find(f"{W}pPr")
        if st.lower() == "heading1" and txt:
            h1_total += 1
            if txt == txt.upper() and any(ch.isalpha() for ch in txt):
                h1_upper += 1
            if ppr is not None:
                jc = ppr.find(f"{W}jc")
                if jc is not None and jc.attrib.get(f"{W}val") == "center":
                    h1_centered += 1
            for r in p.findall(f"{W}r"):
                sz = r.find(f".//{W}sz")
                if sz is not None and f"{W}val" in sz.attrib:
                    h1_sizes.append(round(int(sz.attrib[f"{W}val"]) / 2.0, 1))
            continue

        if st in ("CodeBlock", "Caption", "TOCHeading", "Bibliography") or not txt:
            continue

        if ppr is not None:
            sp = ppr.find(f"{W}spacing")
            if sp is not None and f"{W}line" in sp.attrib:
                line_counts[round(int(sp.attrib[f"{W}line"]) / 240.0, 2)] += 1
            jc = ppr.find(f"{W}jc")
            if jc is not None and f"{W}val" in jc.attrib:
                align_counts[jc.attrib[f"{W}val"]] += 1
            ind = ppr.find(f"{W}ind")
            if ind is not None and f"{W}firstLine" in ind.attrib:
                indent_counts[_twips_to_cm(int(ind.attrib[f"{W}firstLine"]))] += 1
            else:
                indent_counts[0.0] += 1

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
                    sz_counts[round(int(sz.attrib[f"{W}val"]) / 2.0, 1)] += 1

    dom_font = font_counts.most_common(1)[0][0] if font_counts else default_font
    dom_sz = sz_counts.most_common(1)[0][0] if sz_counts else default_sz_pt
    dom_line = line_counts.most_common(1)[0][0] if line_counts else default_line
    dom_align = align_counts.most_common(1)[0][0] if align_counts else "both"
    dom_indent = indent_counts.most_common(1)[0][0] if indent_counts else 0.0
    ch_sz = max(h1_sizes) if h1_sizes else (dom_sz + 2.0 if dom_sz <= 12 else dom_sz)

    return {
        "source_file": str(path),
        "paper": paper_name,
        "paper_cm": paper_cm,
        "margins_cm": margins_cm,
        "dominant_font": dom_font,
        "dominant_size_pt": dom_sz,
        "chapter_size_pt": ch_sz,
        "dominant_line_spacing": dom_line,
        "dominant_align": dom_align,
        "first_line_indent_cm": dom_indent,
        "sections_count": len(sect_prs),
        "has_title_pg": has_title_pg,
        "has_lower_roman": has_lower_roman,
        "heading1_count": h1_total,
        "heading1_centered": (h1_centered * 2 >= h1_total) if h1_total else False,
        "heading1_uppercase": (h1_upper * 2 >= h1_total) if h1_total else False,
    }


def export_preset_from_inspection(
    info: dict[str, Any],
    preset_id: str,
    name: str | None = None,
    category: str = "kuliah",
) -> dict[str, Any]:
    """Convert inspection metrics into a valid ForDoc JSON preset."""
    is_office = category.strip().lower() == "kantor"
    return {
        "id": preset_id,
        "name": name or f"Preset Ekstrak dari {Path(info['source_file']).name}",
        "category": "kantor" if is_office else "kuliah",
        "paper": info["paper"],
        "margins_cm": info["margins_cm"],
        "font": {
            "body_family": info["dominant_font"],
            "body_size_pt": info["dominant_size_pt"],
            "chapter_size_pt": info["chapter_size_pt"],
            "subhead_size_pt": info["dominant_size_pt"],
            "code_family": "Courier New",
            "code_size_pt": max(9, int(info["dominant_size_pt"]) - 1),
            "caption_size_pt": max(9, int(info["dominant_size_pt"]) - 1),
            "cover_title_size_pt": max(14, int(info["chapter_size_pt"])),
            "cover_inst_size_pt": max(12, int(info["chapter_size_pt"])),
        },
        "spacing": {
            "body_line": info["dominant_line_spacing"],
            "toc_line": 1.5 if not is_office else info["dominant_line_spacing"],
            "caption_line": 1.0,
            "cover_line": 1.0,
            "code_line": 1.0,
            "bib_line": 1.0,
            "bib_after_pt": 6,
            "body_after_pt": 6 if is_office else 0,
        },
        "paragraph": {
            "align": info["dominant_align"],
            "first_line_indent_cm": info["first_line_indent_cm"],
            "hanging_indent_cm": 1.27,
        },
        "chapter": {
            "uppercase": info["heading1_uppercase"],
            "centered": info["heading1_centered"],
            "section_break_per_chapter": info["has_title_pg"] or (not is_office and info["sections_count"] > 2),
            "different_first_page": info["has_title_pg"],
            "first_page_number_pos": "footer_center" if (info["has_title_pg"] or not is_office) else "footer_right",
            "continuation_page_number_pos": (
                "header_right" if info["has_title_pg"] else ("footer_center" if not is_office else "footer_right")
            ),
        },
        "front_matter_num_format": "lowerRoman" if info["has_lower_roman"] else "decimal",
        "citation_style": "none" if is_office else "APA",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ForDoc v0.1 Automatic .docx Style & Preset Extractor")
    parser.add_argument("docx", help="Source template .docx file to inspect")
    parser.add_argument("--export-preset", default=None, help="Optional output path to save extracted ForDoc preset JSON")
    parser.add_argument("--preset-id", default="custom-extracted", help="Preset ID for exported JSON")
    parser.add_argument("--preset-name", default=None, help="Human-readable name for exported JSON")
    parser.add_argument("--category", default="kuliah", choices=["kuliah", "kantor"], help="Document category")
    parser.add_argument("--json", action="store_true", help="Print inspection output as JSON")
    args = parser.parse_args(argv)

    info = inspect_docx(args.docx)
    if args.export_preset:
        preset_obj = export_preset_from_inspection(
            info,
            preset_id=args.preset_id,
            name=args.preset_name,
            category=args.category,
        )
        out_p = Path(args.export_preset)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(preset_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] Exported preset JSON -> {out_p}")

    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        m = info["margins_cm"]
        print(f"=== ForDoc Template Inspector: {info['source_file']} ===")
        print(f"Paper       : {info['paper']} ({info['paper_cm'][0]} x {info['paper_cm'][1]} cm)")
        print(f"Margins (cm): top={m['top']}, bottom={m['bottom']}, left={m['left']}, right={m['right']}")
        print(f"Font        : {info['dominant_font']} {info['dominant_size_pt']} pt (H1: {info['chapter_size_pt']} pt)")
        print(f"Spacing     : line={info['dominant_line_spacing']} | align={info['dominant_align']} | indent={info['first_line_indent_cm']} cm")
        print(f"Structure   : sections={info['sections_count']}, w:titlePg={info['has_title_pg']}, lowerRoman={info['has_lower_roman']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
