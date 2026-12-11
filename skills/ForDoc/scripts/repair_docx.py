"""ForDoc v0.1 Non-Destructive OOXML (.docx) Repair Tool (Zero Dependencies).

Cleans common Word formatting defects without overwriting the source file:
  - Removes consecutive empty paragraphs (manual Enter spam)
  - Normalizes paper size and margins across sections to match a preset
  - Normalizes non-code body font family, size, and line spacing
  - Optional dash cleanup (em-dash / en-dash -> standard hyphen)
  - Injects <w:updateFields w:val="true"/> into word/settings.xml

Usage:
    python scripts/repair_docx.py input.docx --output repaired.docx --preset akademik-id [--clean-dashes]
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ooxml_core import (
    R_NS,
    W_NS,
    cm_to_twips,
    get_paper_twips,
    line_spacing_to_val,
    load_preset,
    pt_to_half_pt,
)

W = f"{{{W_NS}}}"
ET.register_namespace("w", W_NS)
ET.register_namespace("r", R_NS)

MANUAL_TOC_RE = re.compile(r".{3,}\.{5,}\s*\d+\s*$")


def _p_text(p_elem: ET.Element) -> str:
    return "".join(t.text or "" for t in p_elem.iter(f"{W}t"))


def _is_removable_empty_p(el: ET.Element) -> bool:
    if el.tag != f"{W}p":
        return False
    if _p_text(el).strip():
        return False
    if el.find(f".//{W}drawing") is not None or el.find(f".//{W}br") is not None:
        return False
    ppr = el.find(f"{W}pPr")
    if ppr is not None and ppr.find(f"{W}sectPr") is not None:
        return False
    return True


def _p_style(p_elem: ET.Element) -> str:
    ppr = p_elem.find(f"{W}pPr")
    if ppr is None:
        return ""
    ps = ppr.find(f"{W}pStyle")
    return ps.attrib.get(f"{W}val", "") if ps is not None else ""


def repair_docx(
    input_path: str | Path,
    output_path: str | Path | None,
    preset_ref: str | Path = "akademik-id",
    *,
    clean_dashes: bool = True,
    force_in_place: bool = False,
) -> dict[str, Any]:
    """Repair a .docx file according to preset and return a repair summary."""
    src = Path(input_path).resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Berkas sumber tidak ditemukan: {src}")

    if output_path is None:
        dst = src.with_name(f"{src.stem}-repaired{src.suffix}")
    else:
        dst = Path(output_path).resolve()

    if dst == src and not force_in_place:
        raise ValueError(
            "Menolak menimpa berkas asli secara langsung. Berikan --output berbeda atau --force-in-place."
        )

    preset = load_preset(preset_ref)
    exp_w, exp_h = get_paper_twips(preset["paper"])
    m = preset["margins_cm"]
    exp_m = {
        "top": str(cm_to_twips(m["top"])),
        "bottom": str(cm_to_twips(m["bottom"])),
        "left": str(cm_to_twips(m["left"])),
        "right": str(cm_to_twips(m["right"])),
    }
    body_font = preset["font"]["body_family"]
    body_sz = str(pt_to_half_pt(preset["font"]["body_size_pt"]))
    body_line = str(line_spacing_to_val(preset["spacing"]["body_line"]))

    stats: dict[str, Any] = {
        "input": str(src),
        "output": str(dst),
        "preset": preset.get("id", str(preset_ref)),
        "empty_paragraphs_removed": 0,
        "sections_normalized": 0,
        "runs_normalized": 0,
        "dashes_cleaned": 0,
        "manual_toc_lines_flagged": 0,
    }

    with zipfile.ZipFile(src, "r") as zin:
        items = {name: zin.read(name) for name in zin.namelist()}

    # 1. Repair word/document.xml
    doc_root = ET.fromstring(items["word/document.xml"])
    body = doc_root.find(f"{W}body")
    if body is not None:
        # Remove consecutive empty paragraphs (keep 0 spam)
        to_remove: list[ET.Element] = []
        run_empty = 0
        for child in list(body):
            if _is_removable_empty_p(child):
                run_empty += 1
                if run_empty >= 1:
                    to_remove.append(child)
            else:
                run_empty = 0
        for elem in to_remove:
            body.remove(elem)
            stats["empty_paragraphs_removed"] += 1

        # Normalize sections (pgSz + pgMar)
        for sp in doc_root.iter(f"{W}sectPr"):
            pgsz = sp.find(f"{W}pgSz")
            if pgsz is None:
                pgsz = ET.SubElement(sp, f"{W}pgSz")
            pgsz.attrib[f"{W}w"] = str(exp_w)
            pgsz.attrib[f"{W}h"] = str(exp_h)

            pgmar = sp.find(f"{W}pgMar")
            if pgmar is None:
                pgmar = ET.SubElement(sp, f"{W}pgMar")
            for side, val in exp_m.items():
                pgmar.attrib[f"{W}{side}"] = val
            stats["sections_normalized"] += 1

        # Normalize paragraphs, runs, dashes, and flag manual TOC
        for p in doc_root.iter(f"{W}p"):
            txt = _p_text(p).strip()
            if MANUAL_TOC_RE.match(txt):
                stats["manual_toc_lines_flagged"] += 1

            st = _p_style(p)
            is_code = st == "CodeBlock"
            is_heading = st.lower().startswith("heading")
            is_caption = st in ("Caption", "Bibliography")

            if not is_code and not is_caption and not is_heading:
                ppr = p.find(f"{W}pPr")
                if ppr is None:
                    ppr = ET.Element(f"{W}pPr")
                    p.insert(0, ppr)
                sp = ppr.find(f"{W}spacing")
                if sp is None:
                    sp = ET.SubElement(ppr, f"{W}spacing")
                sp.attrib[f"{W}line"] = body_line
                sp.attrib[f"{W}lineRule"] = "auto"

            for r in p.findall(f"{W}r"):
                if clean_dashes:
                    for t in r.findall(f"{W}t"):
                        if t.text and ("\u2014" in t.text or "\u2013" in t.text):
                            c = t.text.count("\u2014") + t.text.count("\u2013")
                            t.text = t.text.replace("\u2014", " - ").replace("\u2013", "-")
                            stats["dashes_cleaned"] += c
                if is_code:
                    continue
                rpr = r.find(f"{W}rPr")
                if rpr is None:
                    rpr = ET.Element(f"{W}rPr")
                    r.insert(0, rpr)
                rf = rpr.find(f"{W}rFonts")
                if rf is None:
                    rf = ET.SubElement(rpr, f"{W}rFonts")
                rf.attrib[f"{W}ascii"] = body_font
                rf.attrib[f"{W}hAnsi"] = body_font
                rf.attrib[f"{W}cs"] = body_font
                if not is_heading and not is_caption:
                    sz = rpr.find(f"{W}sz")
                    if sz is None:
                        sz = ET.SubElement(rpr, f"{W}sz")
                    sz.attrib[f"{W}val"] = body_sz
                    szcs = rpr.find(f"{W}szCs")
                    if szcs is None:
                        szcs = ET.SubElement(rpr, f"{W}szCs")
                    szcs.attrib[f"{W}val"] = body_sz
                stats["runs_normalized"] += 1

    items["word/document.xml"] = ET.tostring(doc_root, encoding="utf-8", xml_declaration=True)

    # 2. Ensure <w:updateFields w:val="true"/> in word/settings.xml
    if "word/settings.xml" in items:
        set_root = ET.fromstring(items["word/settings.xml"])
        uf = set_root.find(f"{W}updateFields")
        if uf is None:
            uf = ET.SubElement(set_root, f"{W}updateFields")
        uf.attrib[f"{W}val"] = "true"
        items["word/settings.xml"] = ET.tostring(set_root, encoding="utf-8", xml_declaration=True)

    dst.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name, data in items.items():
            zout.writestr(name, data)

    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ForDoc v0.1 Non-Destructive .docx Repair Tool")
    parser.add_argument("input", help="Source .docx path")
    parser.add_argument("--output", default=None, help="Output repaired .docx path (default: <stem>-repaired.docx)")
    parser.add_argument("--preset", default="akademik-id", help="Preset ID or JSON path")
    parser.add_argument("--keep-dashes", action="store_true", help="Do not replace em/en-dashes")
    parser.add_argument("--force-in-place", action="store_true", help="Allow overwriting input path")
    args = parser.parse_args(argv)

    res = repair_docx(
        args.input,
        args.output,
        preset_ref=args.preset,
        clean_dashes=not args.keep_dashes,
        force_in_place=args.force_in_place,
    )
    print(f"[OK] Repaired .docx -> {res['output']}")
    print(
        f"     empty_removed={res['empty_paragraphs_removed']}, "
        f"sections={res['sections_normalized']}, runs={res['runs_normalized']}, "
        f"dashes_cleaned={res['dashes_cleaned']}, manual_toc_flagged={res['manual_toc_lines_flagged']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
