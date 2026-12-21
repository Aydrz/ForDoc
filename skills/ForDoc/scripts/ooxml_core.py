"""Zero-dependency OOXML core helpers for ForDoc v0.2.

Provides unit conversions, preset loading, inline rich-text run parsing
([^footnote], **bold**, *italic*, `code`), XML construction helpers, and basic
PNG/JPEG image dimension inspection using Python Standard Library only.
"""

from __future__ import annotations

import json
import re
import struct
from pathlib import Path
from typing import Any, Callable
from xml.sax.saxutils import escape as _xml_escape

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

PAPER_SIZES_CM: dict[str, tuple[float, float]] = {
    "A4": (21.0, 29.7),
    "B5": (17.6, 25.0),
    "F4": (21.5, 33.0),
    "LETTER": (21.59, 27.94),
    "MONOGRAF": (15.0, 22.5),
}

PRESETS_DIR = Path(__file__).resolve().parent.parent / "presets"


def cm_to_twips(cm: float) -> int:
    """Convert centimeters to OOXML twips (1/20 pt, 1/1440 inch)."""
    return int(round(float(cm) * 566.9291338582677))


def pt_to_twips(pt: float) -> int:
    """Convert typographic points to OOXML twips."""
    return int(round(float(pt) * 20.0))


def pt_to_half_pt(pt: float) -> int:
    """Convert typographic points to OOXML half-points (w:sz)."""
    return int(round(float(pt) * 2.0))


def cm_to_emu(cm: float) -> int:
    """Convert centimeters to English Metric Units (360,000 EMU per cm)."""
    return int(round(float(cm) * 360000.0))


def line_spacing_to_val(multiplier: float) -> int:
    """Convert line spacing multiplier (1.0, 1.15, 1.5, 2.0) to OOXML w:line auto value."""
    return int(round(float(multiplier) * 240.0))


def xml_escape(text: str) -> str:
    """Escape XML special characters and strip invalid XML 1.0 control chars."""
    cleaned = "".join(
        ch for ch in str(text)
        if ch in ("\t", "\n", "\r") or (0x20 <= ord(ch) <= 0xD7FF) or (0xE000 <= ord(ch) <= 0xFFFD)
    )
    return _xml_escape(cleaned, {'"': "&quot;", "'": "&apos;"})


def resolve_preset_path(preset_ref: str | Path) -> Path:
    """Resolve a preset by ID (e.g. 'akademik-id') or explicit filesystem path."""
    p = Path(preset_ref)
    if p.is_file():
        return p
    candidate = PRESETS_DIR / f"{preset_ref}.json"
    if candidate.is_file():
        return candidate
    candidate_raw = PRESETS_DIR / str(preset_ref)
    if candidate_raw.is_file():
        return candidate_raw
    raise FileNotFoundError(
        f"Preset tidak ditemukan: '{preset_ref}'. Cek folder {PRESETS_DIR}"
    )


def load_preset(preset_ref: str | Path) -> dict[str, Any]:
    """Load and validate a ForDoc JSON preset."""
    path = resolve_preset_path(preset_ref)
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    for key in ("paper", "margins_cm", "font", "spacing", "paragraph"):
        if key not in data:
            raise ValueError(f"Preset '{path.name}' kehilangan field wajib '{key}'.")
    return data


def get_paper_twips(paper_name: str) -> tuple[int, int]:
    """Return (width_twips, height_twips) for A4, B5, F4, Letter, or Monograf."""
    key = str(paper_name).strip().upper()
    if key not in PAPER_SIZES_CM:
        raise ValueError(
            f"Ukuran kertas tidak dikenal: '{paper_name}'. Pilihan: {sorted(PAPER_SIZES_CM)}"
        )
    w_cm, h_cm = PAPER_SIZES_CM[key]
    return cm_to_twips(w_cm), cm_to_twips(h_cm)


def read_image_info(image_path: Path) -> tuple[str, int, int]:
    """Return (ext, width_px, height_px) for PNG or JPEG using stdlib only."""
    data = image_path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        w, h = struct.unpack(">II", data[16:24])
        return "png", int(w), int(h)
    if data[:2] == b"\xff\xd8":
        i = 2
        n = len(data)
        while i + 4 < n:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            i += 2
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                continue
            if i + 2 > n:
                break
            seg_len = struct.unpack(">H", data[i : i + 2])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if i + 7 <= n:
                    h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                    return "jpeg", int(w), int(h)
                break
            i += seg_len
        return "jpeg", 600, 600
    raise ValueError(f"Format gambar belum didukung (gunakan PNG/JPEG): {image_path}")


def rpr_xml(
    font_family: str,
    size_pt: float,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    color: str = "000000",
) -> str:
    """Build a WordprocessingML <w:rPr> element string."""
    sz = pt_to_half_pt(size_pt)
    fam = xml_escape(font_family)
    parts = [
        f'<w:rFonts w:ascii="{fam}" w:hAnsi="{fam}" w:cs="{fam}"/>',
        f'<w:color w:val="{xml_escape(color)}"/>',
        f'<w:sz w:val="{sz}"/>',
        f'<w:szCs w:val="{sz}"/>',
    ]
    if bold:
        parts.append("<w:b/>")
    if italic:
        parts.append("<w:i/>")
    if underline:
        parts.append('<w:u w:val="single"/>')
    return "<w:rPr>" + "".join(parts) + "</w:rPr>"


def run_xml(
    text: str,
    font_family: str,
    size_pt: float,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    color: str = "000000",
) -> str:
    """Build a WordprocessingML <w:r> element preserving spaces and line breaks."""
    rpr = rpr_xml(font_family, size_pt, bold=bold, italic=italic, underline=underline, color=color)
    lines = str(text).split("\n")
    inner_parts: list[str] = []
    for idx, seg in enumerate(lines):
        if idx > 0:
            inner_parts.append("<w:br/>")
        inner_parts.append(f'<w:t xml:space="preserve">{xml_escape(seg)}</w:t>')
    return f"<w:r>{rpr}{''.join(inner_parts)}</w:r>"


_INLINE_TOKEN_RE = re.compile(
    r"(\[\^[^\]]+?\]|\*\*\*[^*\n]+?\*\*\*|\*\*[^*\n]+?\*\*|\*[^*\n]+?\*|`[^`\n]+?`)"
)


def footnote_ref_run_xml(fn_id: int, font_family: str, size_pt: float) -> str:
    """Build a native OOXML superscript <w:footnoteReference> run."""
    fam = xml_escape(font_family)
    sz = pt_to_half_pt(size_pt)
    return (
        "<w:r><w:rPr>"
        '<w:rStyle w:val="FootnoteReference"/>'
        f'<w:rFonts w:ascii="{fam}" w:hAnsi="{fam}" w:cs="{fam}"/>'
        f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
        '<w:vertAlign w:val="superscript"/>'
        f'</w:rPr><w:footnoteReference w:id="{int(fn_id)}"/></w:r>'
    )


def rich_runs_xml(
    text: str,
    font_family: str,
    size_pt: float,
    *,
    code_family: str = "Courier New",
    code_size_pt: float | None = None,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    color: str = "000000",
    footnote_cb: Callable[[str], int] | None = None,
) -> str:
    """Parse lightweight inline markdown ([^footnote], ***bi***, **bold**, *italic*, `code`) into OOXML <w:r> runs."""
    raw = str(text)
    if not raw:
        return ""
    c_sz = float(code_size_pt) if code_size_pt is not None else max(8.0, float(size_pt) - 1.0)
    parts: list[str] = []
    pos = 0
    for m in _INLINE_TOKEN_RE.finditer(raw):
        if m.start() > pos:
            parts.append(
                run_xml(
                    raw[pos : m.start()],
                    font_family,
                    size_pt,
                    bold=bold,
                    italic=italic,
                    underline=underline,
                    color=color,
                )
            )
        tok = m.group(0)
        if tok.startswith("[^") and tok.endswith("]"):
            if footnote_cb is not None:
                fn_id = footnote_cb(tok[2:-1].strip())
                parts.append(footnote_ref_run_xml(fn_id, font_family, size_pt))
            else:
                parts.append(
                    run_xml(
                        tok,
                        font_family,
                        size_pt,
                        bold=bold,
                        italic=italic,
                        underline=underline,
                        color=color,
                    )
                )
        elif tok.startswith("***") and tok.endswith("***"):
            parts.append(
                run_xml(
                    tok[3:-3],
                    font_family,
                    size_pt,
                    bold=True,
                    italic=True,
                    underline=underline,
                    color=color,
                )
            )
        elif tok.startswith("**") and tok.endswith("**"):
            parts.append(
                run_xml(
                    tok[2:-2],
                    font_family,
                    size_pt,
                    bold=True,
                    italic=italic,
                    underline=underline,
                    color=color,
                )
            )
        elif tok.startswith("*") and tok.endswith("*"):
            parts.append(
                run_xml(
                    tok[1:-1],
                    font_family,
                    size_pt,
                    bold=bold,
                    italic=True,
                    underline=underline,
                    color=color,
                )
            )
        elif tok.startswith("`") and tok.endswith("`"):
            parts.append(
                run_xml(
                    tok[1:-1],
                    code_family,
                    c_sz,
                    bold=bold,
                    italic=italic,
                    underline=underline,
                    color=color,
                )
            )
        pos = m.end()
    if pos < len(raw):
        parts.append(
            run_xml(
                raw[pos:],
                font_family,
                size_pt,
                bold=bold,
                italic=italic,
                underline=underline,
                color=color,
            )
        )
    return "".join(parts)


def field_xml(instruction: str, font_family: str, size_pt: float, placeholder: str = "") -> str:
    """Build a native Word complex field (PAGE, TOC, NUMPAGES, etc.)."""
    rpr = rpr_xml(font_family, size_pt)
    parts = [
        f'<w:r>{rpr}<w:fldChar w:fldCharType="begin"/></w:r>',
        f'<w:r>{rpr}<w:instrText xml:space="preserve"> {xml_escape(instruction)} </w:instrText></w:r>',
        f'<w:r>{rpr}<w:fldChar w:fldCharType="separate"/></w:r>',
    ]
    if placeholder:
        parts.append(f'<w:r>{rpr}<w:t xml:space="preserve">{xml_escape(placeholder)}</w:t></w:r>')
    parts.append(f'<w:r>{rpr}<w:fldChar w:fldCharType="end"/></w:r>')
    return "".join(parts)


def make_sectpr_xml(
    preset: dict[str, Any],
    *,
    section_type: str | None = "nextPage",
    title_pg: bool = False,
    pg_num_fmt: str | None = None,
    pg_num_start: int | None = None,
    header_default_rid: str | None = None,
    header_first_rid: str | None = None,
    footer_default_rid: str | None = None,
    footer_first_rid: str | None = None,
) -> str:
    """Build a valid OOXML <w:sectPr> with strict child element order."""
    w_twips, h_twips = get_paper_twips(preset["paper"])
    m = preset["margins_cm"]
    top = cm_to_twips(m["top"])
    bottom = cm_to_twips(m["bottom"])
    left = cm_to_twips(m["left"])
    right = cm_to_twips(m["right"])

    parts: list[str] = []
    if header_default_rid:
        parts.append(f'<w:headerReference w:type="default" r:id="{header_default_rid}"/>')
    if header_first_rid:
        parts.append(f'<w:headerReference w:type="first" r:id="{header_first_rid}"/>')
    if footer_default_rid:
        parts.append(f'<w:footerReference w:type="default" r:id="{footer_default_rid}"/>')
    if footer_first_rid:
        parts.append(f'<w:footerReference w:type="first" r:id="{footer_first_rid}"/>')
    if section_type:
        parts.append(f'<w:type w:val="{section_type}"/>')
    parts.append(f'<w:pgSz w:w="{w_twips}" w:h="{h_twips}"/>')
    parts.append(
        f'<w:pgMar w:top="{top}" w:right="{right}" w:bottom="{bottom}" '
        f'w:left="{left}" w:header="708" w:footer="708" w:gutter="0"/>'
    )
    if pg_num_fmt or pg_num_start is not None:
        attrs = []
        if pg_num_fmt:
            attrs.append(f'w:fmt="{pg_num_fmt}"')
        if pg_num_start is not None:
            attrs.append(f'w:start="{int(pg_num_start)}"')
        parts.append(f'<w:pgNumType {" ".join(attrs)}/>')
    if title_pg:
        parts.append("<w:titlePg/>")
    return "<w:sectPr>" + "".join(parts) + "</w:sectPr>"
