"""ForDoc v0.2 Markdown-to-Spec Converter (+ Optional One-Shot .docx Build).

Converts clean Markdown (with optional simple YAML frontmatter, headings,
tables, fenced code blocks, images, lists, and Daftar Pustaka) into a valid
ForDoc JSON spec using Python Standard Library only.

Usage:
    python scripts/md_to_spec.py naskah.md --output spec.json [--build-docx hasil.docx] [--preset akademik-id]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_docx import build_docx

IMG_RE = re.compile(r"^!\[(.*?)\]\((.*?)\)\s*$")
NUM_LIST_RE = re.compile(r"^\d+[.)]\s+(.*)$")
BULLET_RE = re.compile(r"^[-*+]\s+(.*)$")
TABLE_SEP_RE = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?$")


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if len(lines) >= 3 and lines[0].strip() == "---":
        meta: dict[str, str] = {}
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                return meta, "\n".join(lines[idx + 1 :])
            if ":" in lines[idx]:
                k, v = lines[idx].split(":", 1)
                meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    return {}, text


def _split_pipe_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [c.strip() for c in stripped.split("|")]


def markdown_to_spec(md_text: str) -> dict[str, Any]:
    """Convert Markdown text with optional frontmatter into a ForDoc JSON spec."""
    meta, body = _parse_frontmatter(md_text)
    category = meta.get("category", "kuliah").lower()
    doc_type = meta.get("doc_type", "makalah" if category == "kuliah" else "kantor").lower()
    default_preset = (
        "kantor-dinas-id"
        if category == "kantor"
        else ("artikel-jurnal-id" if doc_type == "artikel" else "akademik-id")
    )
    preset = meta.get("preset") or default_preset

    spec: dict[str, Any] = {
        "category": category,
        "doc_type": doc_type,
        "preset": preset,
        "title": meta.get("title", "ForDoc Document"),
        "author": meta.get("author", "ForDoc"),
    }
    if meta.get("doc_header_title"):
        spec["doc_header_title"] = meta["doc_header_title"]
    if meta.get("doc_number"):
        spec["doc_number"] = meta["doc_number"]

    use_chapters = doc_type in ("makalah", "laporan")
    if use_chapters and meta.get("include_toc", "true").lower() in ("true", "yes", "1"):
        spec["front_matter"] = [{"title": "DAFTAR ISI", "is_toc": True, "blocks": []}]

    chapters: list[dict[str, Any]] = []
    flat_blocks: list[dict[str, Any]] = []
    references: list[str] = []

    current_target: list[dict[str, Any]] = flat_blocks
    in_references = False
    pending_caption: str | None = None

    lines = body.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        raw = lines[i]
        stripped = raw.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing fence
            blk: dict[str, Any] = {"type": "code", "language": lang, "code": "\n".join(code_lines)}
            if pending_caption:
                blk["caption"] = pending_caption
                pending_caption = None
            current_target.append(blk)
            continue

        # Headings
        if stripped.startswith("# "):
            heading_txt = stripped[2:].strip()
            upper_h = heading_txt.upper()
            if upper_h in ("DAFTAR PUSTAKA", "DAFTAR KEPUSTAKAAN", "DAFTAR RUJUKAN", "REFERENCES", "BIBLIOGRAFI"):
                in_references = True
                spec["references_title"] = heading_txt
                i += 1
                continue
            in_references = False
            if use_chapters:
                ch = {"title": heading_txt, "blocks": []}
                chapters.append(ch)
                current_target = ch["blocks"]
            else:
                if "doc_header_title" not in spec:
                    spec["doc_header_title"] = heading_txt
                else:
                    current_target.append({"type": "heading", "level": 1, "text": heading_txt})
            i += 1
            continue

        if stripped.startswith("## "):
            in_references = False
            current_target.append({"type": "heading", "level": 2, "text": stripped[3:].strip()})
            i += 1
            continue

        if stripped.startswith("### "):
            in_references = False
            current_target.append({"type": "heading", "level": 3, "text": stripped[4:].strip()})
            i += 1
            continue

        # Inside references section
        if in_references:
            ref_txt = BULLET_RE.sub(r"\1", NUM_LIST_RE.sub(r"\1", stripped)).strip()
            if ref_txt:
                references.append(ref_txt)
            i += 1
            continue

        # Caption line right before a table or code block
        if (
            re.match(r"^(Tabel|Listing)\s+\d+", stripped, re.IGNORECASE)
            and i + 1 < n
            and (lines[i + 1].strip().startswith("|") or lines[i + 1].strip().startswith("```"))
        ):
            pending_caption = stripped
            i += 1
            continue

        # Markdown pipe table
        if "|" in stripped and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1].strip()):
            headers = _split_pipe_row(stripped)
            rows: list[list[str]] = []
            i += 2
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(_split_pipe_row(lines[i]))
                i += 1
            tbl_blk: dict[str, Any] = {"type": "table", "headers": headers, "rows": rows}
            if pending_caption:
                tbl_blk["caption"] = pending_caption
                pending_caption = None
            current_target.append(tbl_blk)
            continue

        # Image / Figure
        m_img = IMG_RE.match(stripped)
        if m_img:
            cap = m_img.group(1).strip()
            src = m_img.group(2).strip()
            fig_blk: dict[str, Any] = {"type": "figure", "caption": cap}
            if src and not src.lower().startswith("placeholder:") and Path(src).is_file():
                fig_blk["image_path"] = src
            else:
                fig_blk["placeholder_note"] = (
                    src.split(":", 1)[1].strip()
                    if src.lower().startswith("placeholder:")
                    else f"[SCREENSHOT REQUIRED: {cap or 'Gambar belum dilampirkan'}]"
                )
            current_target.append(fig_blk)
            i += 1
            continue

        # Blockquote (> ...)
        if stripped.startswith(">"):
            q_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip()[1:].strip())
                i += 1
            current_target.append({"type": "blockquote", "text": " ".join(q_lines)})
            continue

        # Bullet list
        if BULLET_RE.match(stripped):
            items: list[str] = []
            while i < n and BULLET_RE.match(lines[i].strip()):
                items.append(BULLET_RE.match(lines[i].strip()).group(1).strip())  # type: ignore[union-attr]
                i += 1
            current_target.append({"type": "bullets", "items": items})
            continue

        # Numbered list
        if NUM_LIST_RE.match(stripped):
            items = []
            while i < n and NUM_LIST_RE.match(lines[i].strip()):
                items.append(NUM_LIST_RE.match(lines[i].strip()).group(1).strip())  # type: ignore[union-attr]
                i += 1
            current_target.append({"type": "numbered", "items": items})
            continue

        # Regular paragraph (merge consecutive plain lines)
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith("```")
                or nxt.startswith(">")
                or BULLET_RE.match(nxt)
                or NUM_LIST_RE.match(nxt)
                or IMG_RE.match(nxt)
                or ("|" in nxt and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1].strip()))
            ):
                break
            para_lines.append(nxt)
            i += 1
        current_target.append({"type": "paragraph", "text": " ".join(para_lines)})

    if use_chapters and chapters:
        spec["chapters"] = chapters
    else:
        spec["blocks"] = flat_blocks

    if references:
        spec["references"] = references

    return spec


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ForDoc v0.2 Markdown-to-Spec Converter")
    parser.add_argument("markdown", help="Input Markdown (.md) file")
    parser.add_argument("--output", required=True, help="Output JSON spec file")
    parser.add_argument("--build-docx", default=None, help="Optional direct output .docx path")
    parser.add_argument("--preset", default=None, help="Optional preset override")
    args = parser.parse_args(argv)

    md_path = Path(args.markdown)
    spec = markdown_to_spec(md_path.read_text(encoding="utf-8-sig"))
    if args.preset:
        spec["preset"] = args.preset

    out_json = Path(args.output)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Converted Markdown -> {out_json}")

    if args.build_docx:
        out_docx = build_docx(spec, args.preset or spec.get("preset"), args.build_docx)
        print(f"[OK] Built native .docx -> {out_docx} ({out_docx.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
