"""ForDoc v0.2 Zero-Dependency Native OOXML (.docx) Builder.

Builds clean, Word-compliant .docx files for both academic (Kuliah: Tugas,
Makalah, Artikel Ilmiah, Laporan/Tesis/Disertasi) and office (Kantor: Surat,
Nota Dinas, BAST, Laporan Kerja, SOP, Proposal) categories using Python
Standard Library only.

Usage:
    python scripts/build_docx.py --spec spec.json --output out.docx [--preset akademik-id]
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ooxml_core import (
    A_NS,
    CT_NS,
    PIC_NS,
    R_NS,
    REL_NS,
    W_NS,
    WP_NS,
    cm_to_emu,
    cm_to_twips,
    field_xml,
    get_paper_twips,
    line_spacing_to_val,
    load_preset,
    make_sectpr_xml,
    pt_to_half_pt,
    pt_to_twips,
    read_image_info,
    rich_runs_xml,
    run_xml,
    xml_escape,
)


class DocxPackageBuilder:
    """Assembles valid OOXML .docx parts from structured JSON spec + preset."""

    def __init__(self, spec: dict[str, Any], preset: dict[str, Any]) -> None:
        self.spec = spec
        self.preset = preset
        self.doc_type = str(spec.get("doc_type", "makalah")).strip().lower()
        self.category = str(spec.get("category", preset.get("category", "kuliah"))).strip().lower()

        self.media_files: list[tuple[str, bytes]] = []
        self.media_exts: set[str] = set()
        self.extra_rels: list[tuple[str, str, str]] = []
        self.footnotes: list[tuple[int, str]] = []
        self._next_footnote_id = 1
        self._next_rid = 10
        self._next_docpr_id = 1

        # Fixed header/footer/footnotes rIds (rId4..rId9)
        self.RID_HDR_EMPTY = "rId4"
        self.RID_HDR_RIGHT = "rId5"
        self.RID_FTR_EMPTY = "rId6"
        self.RID_FTR_CENTER = "rId7"
        self.RID_FTR_RIGHT = "rId8"
        self.RID_FOOTNOTES = "rId9"

        self.font_body = preset["font"]["body_family"]
        self.size_body = float(preset["font"]["body_size_pt"])
        self.size_chapter = float(preset["font"]["chapter_size_pt"])
        self.size_subhead = float(preset["font"]["subhead_size_pt"])
        self.font_code = preset["font"]["code_family"]
        self.size_code = float(preset["font"]["code_size_pt"])
        self.size_caption = float(preset["font"]["caption_size_pt"])
        self.size_footnote = float(preset["font"].get("footnote_size_pt", 10.0))
        self.footnote_restart = str(
            spec.get("footnote_restart", preset.get("footnote_restart", "continuous"))
        ).strip()

        self.line_body = line_spacing_to_val(preset["spacing"]["body_line"])
        self.line_toc = line_spacing_to_val(preset["spacing"]["toc_line"])
        self.line_caption = line_spacing_to_val(preset["spacing"]["caption_line"])
        self.line_cover = line_spacing_to_val(preset["spacing"]["cover_line"])
        self.line_code = line_spacing_to_val(preset["spacing"]["code_line"])
        self.line_bib = line_spacing_to_val(preset["spacing"]["bib_line"])
        self.after_body = pt_to_twips(preset["spacing"].get("body_after_pt", 0))
        self.after_bib = pt_to_twips(preset["spacing"].get("bib_after_pt", 6))

        self.align_body = preset["paragraph"]["align"]
        self.indent_first = cm_to_twips(preset["paragraph"]["first_line_indent_cm"])
        self.indent_hanging = cm_to_twips(preset["paragraph"]["hanging_indent_cm"])

        w_twips, _ = get_paper_twips(preset["paper"])
        m = preset["margins_cm"]
        self.content_width_twips = w_twips - cm_to_twips(m["left"]) - cm_to_twips(m["right"])

    def _register_footnote(self, text: str) -> int:
        fn_id = self._next_footnote_id
        self._next_footnote_id += 1
        self.footnotes.append((fn_id, str(text).strip()))
        return fn_id

    def _rich(
        self,
        text: str,
        size_pt: float | None = None,
        *,
        bold: bool = False,
        italic: bool = False,
        underline: bool = False,
        color: str = "000000",
        allow_footnotes: bool = True,
    ) -> str:
        sz = float(size_pt) if size_pt is not None else self.size_body
        return rich_runs_xml(
            text,
            self.font_body,
            sz,
            code_family=self.font_code,
            code_size_pt=self.size_code if sz >= self.size_body else max(8.0, sz - 1.0),
            bold=bold,
            italic=italic,
            underline=underline,
            color=color,
            footnote_cb=self._register_footnote if allow_footnotes else None,
        )

    def _add_image(self, image_path: Path, width_cm: float, height_cm: float | None = None) -> tuple[str, int, int]:
        ext, w_px, h_px = read_image_info(image_path)
        img_index = len(self.media_files) + 1
        media_name = f"media/image{img_index}.{ext}"
        self.media_files.append((f"word/{media_name}", image_path.read_bytes()))
        self.media_exts.add(ext)

        rid = f"rId{self._next_rid}"
        self._next_rid += 1
        self.extra_rels.append((
            rid,
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
            media_name,
        ))

        cx = cm_to_emu(width_cm)
        if height_cm is not None:
            cy = cm_to_emu(height_cm)
        else:
            ratio = (h_px / w_px) if w_px > 0 else 1.0
            cy = int(round(cx * ratio))
        return rid, cx, cy

    def _drawing_xml(self, rid: str, cx: int, cy: int, name: str = "Image") -> str:
        docpr_id = self._next_docpr_id
        self._next_docpr_id += 1
        safe_name = xml_escape(name)
        return (
            f'<w:r><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0" xmlns:wp="{WP_NS}">'
            f'<wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:docPr id="{docpr_id}" name="{safe_name}"/>'
            f'<wp:cNvGraphicFramePr>'
            f'<a:graphicFrameLocks xmlns:a="{A_NS}" noChangeAspect="1"/>'
            f'</wp:cNvGraphicFramePr>'
            f'<a:graphic xmlns:a="{A_NS}">'
            f'<a:graphicData uri="{PIC_NS}">'
            f'<pic:pic xmlns:pic="{PIC_NS}">'
            f'<pic:nvPicPr>'
            f'<pic:cNvPr id="{docpr_id}" name="{safe_name}"/>'
            f'<pic:cNvPicPr/>'
            f'</pic:nvPicPr>'
            f'<pic:blipFill>'
            f'<a:blip r:embed="{rid}"/>'
            f'<a:stretch><a:fillRect/></a:stretch>'
            f'</pic:blipFill>'
            f'<pic:spPr>'
            f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
            f'</pic:spPr>'
            f'</pic:pic>'
            f'</a:graphicData>'
            f'</a:graphic>'
            f'</wp:inline>'
            f'</w:drawing></w:r>'
        )

    def _p_xml(
        self,
        runs: str,
        *,
        style: str | None = None,
        align: str | None = None,
        line: int | None = None,
        before: int = 0,
        after: int = 0,
        first_line: int | None = None,
        hanging: int | None = None,
        left_indent: int | None = None,
        right_indent: int | None = None,
        keep_next: bool = False,
        keep_lines: bool = False,
        page_break_before: bool = False,
        num_id: int | None = None,
        shading: str | None = None,
        border_bottom: str | None = None,
        border_left: str | None = None,
        sect_pr: str | None = None,
    ) -> str:
        ppr: list[str] = []
        if style:
            ppr.append(f'<w:pStyle w:val="{xml_escape(style)}"/>')
        if keep_next:
            ppr.append("<w:keepNext/>")
        if keep_lines:
            ppr.append("<w:keepLines/>")
        if page_break_before:
            ppr.append("<w:pageBreakBefore/>")
        if num_id is not None:
            ppr.append(f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num_id}"/></w:numPr>')
        if border_bottom or border_left:
            b_parts = []
            if border_bottom:
                b_parts.append(border_bottom)
            if border_left:
                b_parts.append(border_left)
            ppr.append("<w:pBdr>" + "".join(b_parts) + "</w:pBdr>")
        if shading:
            ppr.append(f'<w:shd w:val="clear" w:color="auto" w:fill="{xml_escape(shading)}"/>')
        sp_attrs = [f'w:before="{before}"', f'w:after="{after}"']
        if line is not None:
            sp_attrs.append(f'w:line="{line}"')
            sp_attrs.append('w:lineRule="auto"')
        ppr.append(f'<w:spacing {" ".join(sp_attrs)}/>')

        ind_attrs = []
        if left_indent is not None:
            ind_attrs.append(f'w:left="{left_indent}"')
        if right_indent is not None:
            ind_attrs.append(f'w:right="{right_indent}"')
        if first_line is not None and first_line > 0:
            ind_attrs.append(f'w:firstLine="{first_line}"')
        elif hanging is not None and hanging > 0:
            ind_attrs.append(f'w:hanging="{hanging}"')
        if ind_attrs:
            ppr.append(f'<w:ind {" ".join(ind_attrs)}/>')

        if align:
            ppr.append(f'<w:jc w:val="{xml_escape(align)}"/>')
        if sect_pr:
            ppr.append(sect_pr)

        ppr_str = f"<w:pPr>{''.join(ppr)}</w:pPr>" if ppr else ""
        return f"<w:p>{ppr_str}{runs}</w:p>"

    def _render_block(self, block: dict[str, Any]) -> list[str]:
        btype = str(block.get("type", "paragraph")).strip().lower()
        out: list[str] = []

        if btype == "paragraph":
            text = str(block.get("text", ""))
            use_indent = block.get("indent", self.indent_first > 0)
            align = str(block.get("align", self.align_body))
            bold = bool(block.get("bold", False))
            italic = bool(block.get("italic", False))
            line = line_spacing_to_val(block["line_spacing"]) if "line_spacing" in block else self.line_body
            after = pt_to_twips(block["after_pt"]) if "after_pt" in block else self.after_body
            out.append(
                self._p_xml(
                    self._rich(text, bold=bold, italic=italic),
                    style="Normal",
                    align=align,
                    line=line,
                    after=after,
                    first_line=self.indent_first if use_indent else None,
                )
            )
            return out

        if btype in ("blockquote", "quote"):
            # Long direct quotation (>= 40 words / >= 6 lines) or translation: 1.0 spacing, indented left, no quotes
            text = str(block.get("text", ""))
            q_indent = cm_to_twips(float(block.get("indent_cm", 1.27)))
            q_size = float(block.get("size_pt", self.size_caption))
            q_italic = bool(block.get("italic", False))
            q_align = str(block.get("align", self.align_body))
            source = block.get("source")
            out.append(
                self._p_xml(
                    self._rich(text, size_pt=q_size, italic=q_italic),
                    style="BlockQuote",
                    align=q_align,
                    line=self.line_caption,
                    before=pt_to_twips(6),
                    after=pt_to_twips(2) if source else pt_to_twips(6),
                    left_indent=q_indent,
                )
            )
            if source:
                out.append(
                    self._p_xml(
                        self._rich(str(source), size_pt=q_size, italic=True),
                        style="BlockQuote",
                        align="right",
                        line=self.line_caption,
                        after=pt_to_twips(6),
                        left_indent=q_indent,
                    )
                )
            return out

        if btype == "abstract":
            # Academic abstract (1.0 spacing, optional heading, optional symmetric indent, keywords line)
            ab_heading = block.get("heading")
            ab_indent_cm = float(block.get("indent_cm", 1.0 if self.doc_type == "artikel" else 0.0))
            ab_indent = cm_to_twips(ab_indent_cm) if ab_indent_cm > 0 else None
            ab_size = float(block.get("size_pt", self.size_caption if self.doc_type == "artikel" else self.size_body))
            ab_italic = bool(block.get("italic", False))
            if ab_heading:
                out.append(
                    self._p_xml(
                        run_xml(str(ab_heading), self.font_body, self.size_subhead, bold=True, italic=ab_italic),
                        align="center",
                        line=self.line_caption,
                        before=pt_to_twips(8),
                        after=pt_to_twips(4),
                        keep_next=True,
                    )
                )
            raw_paras = block.get("paragraphs") or ([block.get("text", "")] if block.get("text") else [])
            for idx_p, p_txt in enumerate(raw_paras):
                out.append(
                    self._p_xml(
                        self._rich(str(p_txt), size_pt=ab_size, italic=ab_italic, allow_footnotes=False),
                        style="Normal",
                        align="both",
                        line=self.line_caption,
                        after=pt_to_twips(4) if idx_p < len(raw_paras) - 1 else pt_to_twips(4),
                        left_indent=ab_indent,
                        right_indent=ab_indent,
                    )
                )
            keywords = block.get("keywords") or []
            if keywords:
                kw_label = str(block.get("keywords_label", "Keywords" if ab_italic else "Kata Kunci")).rstrip(":")
                kw_text = ", ".join(str(k).strip() for k in keywords if str(k).strip())
                kw_runs = (
                    run_xml(f"{kw_label}: ", self.font_body, ab_size, bold=True, italic=ab_italic)
                    + self._rich(kw_text, size_pt=ab_size, italic=ab_italic, allow_footnotes=False)
                )
                out.append(
                    self._p_xml(
                        kw_runs,
                        style="Normal",
                        align="left",
                        line=self.line_caption,
                        after=pt_to_twips(10),
                        left_indent=ab_indent,
                        right_indent=ab_indent,
                    )
                )
            return out

        if btype == "heading":
            level = int(block.get("level", 2))
            text = str(block.get("text", ""))
            if level <= 1:
                ch_upper = bool(self.preset.get("chapter", {}).get("uppercase", False))
                ch_center = bool(self.preset.get("chapter", {}).get("centered", False))
                display = text.upper() if ch_upper else text
                out.append(
                    self._p_xml(
                        run_xml(display, self.font_body, self.size_chapter, bold=True),
                        style="Heading1",
                        align="center" if ch_center else "left",
                        line=self.line_body,
                        before=pt_to_twips(6),
                        after=pt_to_twips(12),
                        keep_next=True,
                        keep_lines=True,
                    )
                )
            elif level == 2:
                out.append(
                    self._p_xml(
                        run_xml(text, self.font_body, self.size_subhead, bold=True),
                        style="Heading2",
                        align="left",
                        line=self.line_body,
                        before=pt_to_twips(10),
                        after=pt_to_twips(4),
                        keep_next=True,
                        keep_lines=True,
                    )
                )
            else:
                out.append(
                    self._p_xml(
                        run_xml(text, self.font_body, self.size_subhead, bold=True),
                        style="Heading3",
                        align="left",
                        line=self.line_body,
                        before=pt_to_twips(8),
                        after=pt_to_twips(2),
                        keep_next=True,
                        keep_lines=True,
                    )
                )
            return out

        if btype in ("bullets", "numbered"):
            num_id = 1 if btype == "bullets" else 2
            for item in block.get("items", []):
                out.append(
                    self._p_xml(
                        self._rich(str(item)),
                        style="Normal",
                        align=self.align_body,
                        line=self.line_body,
                        after=pt_to_twips(2),
                        num_id=num_id,
                    )
                )
            return out

        if btype == "code":
            code_text = str(block.get("code", ""))
            caption = block.get("caption")
            if caption:
                out.append(
                    self._p_xml(
                        run_xml(str(caption), self.font_body, self.size_caption, bold=True),
                        style="Caption",
                        align="left",
                        line=self.line_caption,
                        before=pt_to_twips(6),
                        after=pt_to_twips(2),
                        keep_next=True,
                    )
                )
            code_lines = code_text.splitlines() or [""]
            for idx, ln in enumerate(code_lines):
                out.append(
                    self._p_xml(
                        run_xml(ln if ln else " ", self.font_code, self.size_code),
                        style="CodeBlock",
                        align="left",
                        line=self.line_code,
                        before=pt_to_twips(4) if idx == 0 else 0,
                        after=pt_to_twips(6) if idx == len(code_lines) - 1 else 0,
                        left_indent=cm_to_twips(0.4),
                        shading="F5F5F5",
                        border_left='<w:left w:val="single" w:sz="12" w:space="6" w:color="666666"/>',
                        keep_lines=True,
                    )
                )
            return out

        if btype == "table":
            caption = block.get("caption")
            if caption:
                # Table caption MUST sit ABOVE the table with keepNext
                out.append(
                    self._p_xml(
                        run_xml(str(caption), self.font_body, self.size_caption, bold=True),
                        style="Caption",
                        align="center",
                        line=self.line_caption,
                        before=pt_to_twips(8),
                        after=pt_to_twips(4),
                        keep_next=True,
                    )
                )
            headers = [str(h) for h in block.get("headers", [])]
            rows = [[str(c) for c in r] for r in block.get("rows", [])]
            ncols = len(headers) if headers else (len(rows[0]) if rows else 1)
            col_widths_cm = block.get("col_widths_cm")
            if col_widths_cm and len(col_widths_cm) == ncols:
                col_widths = [cm_to_twips(c) for c in col_widths_cm]
            else:
                each = max(800, self.content_width_twips // max(1, ncols))
                col_widths = [each] * ncols

            tbl_grid = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths) + "</w:tblGrid>"
            tbl_pr = (
                "<w:tblPr>"
                f'<w:tblW w:w="{sum(col_widths)}" w:type="dxa"/>'
                '<w:jc w:val="center"/>'
                '<w:tblBorders>'
                '<w:top w:val="single" w:sz="6" w:space="0" w:color="333333"/>'
                '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="333333"/>'
                '<w:left w:val="single" w:sz="4" w:space="0" w:color="333333"/>'
                '<w:right w:val="single" w:sz="4" w:space="0" w:color="333333"/>'
                '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="666666"/>'
                '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="666666"/>'
                "</w:tblBorders>"
                '<w:tblCellMar>'
                '<w:top w:w="80" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/>'
                '<w:left w:w="110" w:type="dxa"/><w:right w:w="110" w:type="dxa"/>'
                "</w:tblCellMar>"
                "</w:tblPr>"
            )

            tr_list: list[str] = []
            if headers:
                cells = []
                for idx, h_text in enumerate(headers):
                    w = col_widths[idx] if idx < len(col_widths) else col_widths[-1]
                    cell_p = self._p_xml(
                        run_xml(h_text, self.font_body, self.size_caption, bold=True),
                        align="center",
                        line=self.line_caption,
                    )
                    cells.append(
                        f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>'
                        f'<w:shd w:val="clear" w:color="auto" w:fill="EDEDED"/>'
                        f'</w:tcPr>{cell_p}</w:tc>'
                    )
                tr_list.append("<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>" + "".join(cells) + "</w:tr>")

            for row in rows:
                cells = []
                for idx in range(ncols):
                    val = row[idx] if idx < len(row) else ""
                    w = col_widths[idx]
                    cell_p = self._p_xml(
                        rich_runs_xml(
                            val,
                            self.font_body,
                            self.size_caption,
                            code_family=self.font_code,
                            code_size_pt=max(8.0, self.size_caption - 1.0),
                        ),
                        align="left",
                        line=self.line_caption,
                    )
                    cells.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>{cell_p}</w:tc>')
                tr_list.append("<w:tr><w:trPr><w:cantSplit/></w:trPr>" + "".join(cells) + "</w:tr>")

            out.append(f"<w:tbl>{tbl_pr}{tbl_grid}{''.join(tr_list)}</w:tbl>")
            return out

        if btype == "kv_table":
            rows = block.get("rows", [])
            label_w = cm_to_twips(float(block.get("label_width_cm", 4.2)))
            colon_w = cm_to_twips(0.5)
            val_w = max(2000, self.content_width_twips - label_w - colon_w)
            tbl_pr = (
                "<w:tblPr>"
                f'<w:tblW w:w="{label_w + colon_w + val_w}" w:type="dxa"/>'
                '<w:tblBorders>'
                '<w:top w:val="none"/><w:bottom w:val="none"/><w:left w:val="none"/>'
                '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
                "</w:tblBorders>"
                '<w:tblCellMar><w:top w:w="30" w:type="dxa"/><w:bottom w:w="30" w:type="dxa"/>'
                '<w:left w:w="40" w:type="dxa"/><w:right w:w="40" w:type="dxa"/></w:tblCellMar>'
                "</w:tblPr>"
            )
            tbl_grid = f'<w:tblGrid><w:gridCol w:w="{label_w}"/><w:gridCol w:w="{colon_w}"/><w:gridCol w:w="{val_w}"/></w:tblGrid>'
            tr_list = []
            for pair in rows:
                k = str(pair[0]) if len(pair) > 0 else ""
                v = str(pair[1]) if len(pair) > 1 else ""
                p_k = self._p_xml(run_xml(k, self.font_body, self.size_body), align="left", line=self.line_caption)
                p_c = self._p_xml(run_xml(":", self.font_body, self.size_body), align="center", line=self.line_caption)
                p_v = self._p_xml(
                    rich_runs_xml(
                        v,
                        self.font_body,
                        self.size_body,
                        code_family=self.font_code,
                        code_size_pt=self.size_code,
                    ),
                    align="left",
                    line=self.line_caption,
                )
                tr_list.append(
                    "<w:tr><w:trPr><w:cantSplit/></w:trPr>"
                    f'<w:tc><w:tcPr><w:tcW w:w="{label_w}" w:type="dxa"/></w:tcPr>{p_k}</w:tc>'
                    f'<w:tc><w:tcPr><w:tcW w:w="{colon_w}" w:type="dxa"/></w:tcPr>{p_c}</w:tc>'
                    f'<w:tc><w:tcPr><w:tcW w:w="{val_w}" w:type="dxa"/></w:tcPr>{p_v}</w:tc>'
                    "</w:tr>"
                )
            out.append(f"<w:tbl>{tbl_pr}{tbl_grid}{''.join(tr_list)}</w:tbl>")
            return out

        if btype == "figure":
            img_path_raw = block.get("image_path")
            width_cm = float(block.get("width_cm", 11.0))
            caption = block.get("caption")
            if img_path_raw and Path(img_path_raw).is_file():
                rid, cx, cy = self._add_image(Path(img_path_raw), width_cm=width_cm)
                out.append(
                    self._p_xml(
                        self._drawing_xml(rid, cx, cy, name=str(caption or "Figure")),
                        align="center",
                        line=self.line_caption,
                        before=pt_to_twips(8),
                        after=pt_to_twips(4),
                        keep_next=bool(caption),
                    )
                )
            else:
                note = str(block.get("placeholder_note", "[SCREENSHOT REQUIRED / GAMBAR BELUM DILAMPIRKAN]"))
                box_tbl = (
                    "<w:tbl><w:tblPr>"
                    f'<w:tblW w:w="{cm_to_twips(width_cm)}" w:type="dxa"/>'
                    '<w:jc w:val="center"/>'
                    '<w:tblBorders>'
                    '<w:top w:val="dashed" w:sz="6" w:space="0" w:color="777777"/>'
                    '<w:bottom w:val="dashed" w:sz="6" w:space="0" w:color="777777"/>'
                    '<w:left w:val="dashed" w:sz="6" w:space="0" w:color="777777"/>'
                    '<w:right w:val="dashed" w:sz="6" w:space="0" w:color="777777"/>'
                    "</w:tblBorders></w:tblPr>"
                    f'<w:tblGrid><w:gridCol w:w="{cm_to_twips(width_cm)}"/></w:tblGrid>'
                    "<w:tr><w:trPr><w:cantSplit/></w:trPr>"
                    f'<w:tc><w:tcPr><w:tcW w:w="{cm_to_twips(width_cm)}" w:type="dxa"/>'
                    '<w:shd w:val="clear" w:color="auto" w:fill="FAFAFA"/></w:tcPr>'
                    + self._p_xml(
                        run_xml(note, self.font_body, self.size_caption, italic=True, color="555555"),
                        align="center",
                        line=self.line_caption,
                        before=pt_to_twips(18),
                        after=pt_to_twips(18),
                    )
                    + "</w:tc></w:tr></w:tbl>"
                )
                out.append(box_tbl)

            if caption:
                # Figure caption MUST sit BELOW the figure
                out.append(
                    self._p_xml(
                        run_xml(str(caption), self.font_body, self.size_caption, bold=True),
                        style="Caption",
                        align="center",
                        line=self.line_caption,
                        before=pt_to_twips(4),
                        after=pt_to_twips(8),
                    )
                )
            return out

        if btype == "signature":
            return self._render_signatures([block])

        if btype == "signatures":
            return self._render_signatures(list(block.get("items") or []))

        return out

    def _render_cover(self, cover: dict[str, Any]) -> list[str]:
        out: list[str] = []
        title_sz = float(self.preset["font"].get("cover_title_size_pt", 14))
        inst_sz = float(self.preset["font"].get("cover_inst_size_pt", 14))

        title = str(cover.get("title", "[DIISI PENGGUNA: JUDUL DOKUMEN]")).upper()
        out.append(
            self._p_xml(
                run_xml(title, self.font_body, title_sz, bold=True),
                align="center",
                line=self.line_cover,
                before=pt_to_twips(12),
                after=pt_to_twips(6),
            )
        )
        if cover.get("subtitle"):
            out.append(
                self._p_xml(
                    run_xml(str(cover["subtitle"]), self.font_body, self.size_body, bold=True),
                    align="center",
                    line=self.line_cover,
                    after=pt_to_twips(18),
                )
            )
        if cover.get("purpose"):
            out.append(
                self._p_xml(
                    run_xml(str(cover["purpose"]), self.font_body, self.size_body),
                    align="center",
                    line=self.line_cover,
                    before=pt_to_twips(12),
                    after=pt_to_twips(24),
                )
            )

        logo_path = cover.get("logo_path")
        logo_cm = float(cover.get("logo_cm", 5.0))
        if logo_path and Path(logo_path).is_file():
            rid, cx, cy = self._add_image(Path(logo_path), width_cm=logo_cm, height_cm=logo_cm)
            out.append(
                self._p_xml(
                    self._drawing_xml(rid, cx, cy, name="InstitutionLogo"),
                    align="center",
                    line=self.line_cover,
                    before=pt_to_twips(24),
                    after=pt_to_twips(24),
                )
            )

        if cover.get("author_lines"):
            out.append(
                self._p_xml(
                    run_xml("Oleh:", self.font_body, self.size_body),
                    align="center",
                    line=self.line_cover,
                    before=pt_to_twips(28),
                    after=pt_to_twips(6),
                )
            )
            for idx, ln in enumerate(cover["author_lines"]):
                out.append(
                    self._p_xml(
                        run_xml(str(ln), self.font_body, self.size_body, bold=True),
                        align="center",
                        line=self.line_cover,
                        after=pt_to_twips(24) if idx == len(cover["author_lines"]) - 1 else pt_to_twips(2),
                    )
                )

        if cover.get("institution_lines"):
            for idx, ln in enumerate(cover["institution_lines"]):
                out.append(
                    self._p_xml(
                        run_xml(str(ln).upper(), self.font_body, inst_sz, bold=True),
                        align="center",
                        line=self.line_cover,
                        before=pt_to_twips(42) if idx == 0 else 0,
                        after=pt_to_twips(2),
                    )
                )
        return out

    def _render_letterhead(self, lh: dict[str, Any]) -> list[str]:
        out: list[str] = []
        lines_xml: list[str] = []
        if lh.get("org_top"):
            lines_xml.append(
                self._p_xml(
                    run_xml(str(lh["org_top"]).upper(), self.font_body, 12, bold=True),
                    align="center",
                    line=self.line_caption,
                )
            )
        if lh.get("org_main"):
            lines_xml.append(
                self._p_xml(
                    run_xml(str(lh["org_main"]).upper(), self.font_body, 14, bold=True),
                    align="center",
                    line=self.line_caption,
                )
            )
        addr_line = " | ".join(x for x in [lh.get("address"), lh.get("contact")] if x)
        if addr_line:
            lines_xml.append(
                self._p_xml(
                    run_xml(addr_line, self.font_body, 9),
                    align="center",
                    line=self.line_caption,
                    after=pt_to_twips(4),
                )
            )

        logo_path = lh.get("logo_path")
        if logo_path and Path(logo_path).is_file():
            logo_cm = float(lh.get("logo_cm", 2.0))
            rid, cx, cy = self._add_image(Path(logo_path), width_cm=logo_cm)
            logo_w = cm_to_twips(logo_cm + 0.5)
            text_w = max(4000, self.content_width_twips - logo_w)
            tbl = (
                "<w:tbl><w:tblPr>"
                f'<w:tblW w:w="{logo_w + text_w}" w:type="dxa"/>'
                '<w:tblBorders>'
                '<w:top w:val="none"/><w:left w:val="none"/><w:right w:val="none"/>'
                '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
                '<w:bottom w:val="double" w:sz="12" w:space="0" w:color="000000"/>'
                "</w:tblBorders></w:tblPr>"
                f'<w:tblGrid><w:gridCol w:w="{logo_w}"/><w:gridCol w:w="{text_w}"/></w:tblGrid>'
                "<w:tr><w:trPr><w:cantSplit/></w:trPr>"
                f'<w:tc><w:tcPr><w:tcW w:w="{logo_w}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
                + self._p_xml(self._drawing_xml(rid, cx, cy, name="LetterheadLogo"), align="center", line=self.line_caption)
                + "</w:tc>"
                f'<w:tc><w:tcPr><w:tcW w:w="{text_w}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
                + "".join(lines_xml)
                + "</w:tc></w:tr></w:tbl>"
            )
            out.append(tbl)
        else:
            if lines_xml:
                # Attach double bottom border to last letterhead paragraph
                last = lines_xml[-1].replace(
                    "</w:pPr>",
                    '<w:pBdr><w:bottom w:val="double" w:sz="12" w:space="4" w:color="000000"/></w:pBdr></w:pPr>',
                    1,
                )
                lines_xml[-1] = last
                out.extend(lines_xml)
        return out

    def _render_signatures(self, signatures: list[dict[str, Any]]) -> list[str]:
        if not signatures:
            return []
        out: list[str] = []
        if len(signatures) == 1:
            sig = signatures[0]
            left_w = int(self.content_width_twips * 0.52)
            right_w = self.content_width_twips - left_w
            cols = [({}, left_w), (sig, right_w)]
        else:
            each = self.content_width_twips // len(signatures)
            cols = [(s, each) for s in signatures]

        tbl_pr = (
            "<w:tblPr>"
            f'<w:tblW w:w="{sum(w for _, w in cols)}" w:type="dxa"/>'
            '<w:tblBorders>'
            '<w:top w:val="none"/><w:bottom w:val="none"/><w:left w:val="none"/>'
            '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
            "</w:tblBorders></w:tblPr>"
        )
        tbl_grid = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for _, w in cols) + "</w:tblGrid>"
        cells: list[str] = []
        for sig, w in cols:
            if not sig:
                cell_body = self._p_xml("", align="left", line=self.line_caption)
            else:
                ps: list[str] = []
                sig_align = str(sig.get("align", "right" if len(signatures) == 1 and self.category == "kuliah" else "center"))
                if sig.get("place_date"):
                    ps.append(
                        self._p_xml(
                            run_xml(str(sig["place_date"]), self.font_body, self.size_body),
                            align=sig_align,
                            line=self.line_caption,
                            before=pt_to_twips(12),
                        )
                    )
                if sig.get("role"):
                    ps.append(
                        self._p_xml(
                            run_xml(str(sig["role"]), self.font_body, self.size_body),
                            align=sig_align,
                            line=self.line_caption,
                            after=pt_to_twips(54),
                        )
                    )
                if sig.get("name"):
                    ps.append(
                        self._p_xml(
                            run_xml(str(sig["name"]), self.font_body, self.size_body, bold=True, underline=bool(sig.get("underline", self.category != "kuliah"))),
                            align=sig_align,
                            line=self.line_caption,
                        )
                    )
                if sig.get("id_label"):
                    ps.append(
                        self._p_xml(
                            run_xml(str(sig["id_label"]), self.font_body, self.size_body),
                            align=sig_align,
                            line=self.line_caption,
                        )
                    )
                cell_body = "".join(ps) or self._p_xml("", align="center", line=self.line_caption)
            cells.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>{cell_body}</w:tc>')
        out.append(f"<w:tbl>{tbl_pr}{tbl_grid}<w:tr><w:trPr><w:cantSplit/></w:trPr>{''.join(cells)}</w:tr></w:tbl>")
        return out

    def _sort_bib_items(self, refs: list[str]) -> list[str]:
        items = list(refs)
        if self.spec.get("preserve_reference_order", False):
            return items
        if any(re.match(r"^[-_]{3,}", str(s).strip()) for s in items):
            return items
        return sorted(
            items,
            key=lambda s: re.sub(r"^(?:al-|el-)", "", str(s).strip(), flags=re.IGNORECASE).lower(),
        )

    def _render_references(
        self,
        refs: list[str] | None = None,
        title: str | None = None,
        grouped: list[dict[str, Any]] | None = None,
    ) -> list[str]:
        out: list[str] = []
        heading_title = title or str(self.spec.get("references_title", "DAFTAR PUSTAKA"))
        ch_upper = bool(self.preset.get("chapter", {}).get("uppercase", True))
        ch_center = bool(self.preset.get("chapter", {}).get("centered", True))
        out.append(
            self._p_xml(
                run_xml(heading_title.upper() if ch_upper else heading_title, self.font_body, self.size_chapter, bold=True),
                style="Heading1",
                align="center" if ch_center else "left",
                line=self.line_body,
                after=pt_to_twips(12),
                keep_next=True,
            )
        )
        if grouped:
            for grp in grouped:
                grp_head = str(grp.get("heading", "")).strip()
                if grp_head:
                    out.append(
                        self._p_xml(
                            run_xml(grp_head, self.font_body, self.size_subhead, bold=True),
                            style="BibliographyHeading",
                            align="left",
                            line=self.line_bib,
                            before=pt_to_twips(8),
                            after=pt_to_twips(4),
                            keep_next=True,
                        )
                    )
                for ref in self._sort_bib_items(grp.get("items") or []):
                    out.append(
                        self._p_xml(
                            rich_runs_xml(
                                str(ref),
                                self.font_body,
                                self.size_body,
                                code_family=self.font_code,
                                code_size_pt=self.size_code,
                            ),
                            style="Bibliography",
                            align=self.align_body,
                            line=self.line_bib,
                            after=self.after_bib,
                            left_indent=self.indent_hanging,
                            hanging=self.indent_hanging,
                        )
                    )
            return out

        for ref in self._sort_bib_items(refs or []):
            out.append(
                self._p_xml(
                    rich_runs_xml(
                        str(ref),
                        self.font_body,
                        self.size_body,
                        code_family=self.font_code,
                        code_size_pt=self.size_code,
                    ),
                    style="Bibliography",
                    align=self.align_body,
                    line=self.line_bib,
                    after=self.after_bib,
                    left_indent=self.indent_hanging,
                    hanging=self.indent_hanging,
                )
            )
        return out

    def _section_break_p(self, sect_pr: str) -> str:
        return self._p_xml("", line=self.line_caption, sect_pr=sect_pr)

    def _build_document_xml(self) -> str:
        sections_content: list[tuple[list[str], str]] = []

        # 1. Optional Cover Section (no page number)
        cover = self.spec.get("cover")
        if cover:
            cover_sect = make_sectpr_xml(
                self.preset,
                section_type="nextPage",
                title_pg=False,
                header_default_rid=self.RID_HDR_EMPTY,
                footer_default_rid=self.RID_FTR_EMPTY,
            )
            sections_content.append((self._render_cover(cover), cover_sect))

        # 2. Optional Front Matter Section (lowerRoman footer center, native TOC)
        front_matter = self.spec.get("front_matter") or []
        if front_matter:
            fm_elems: list[str] = []
            for idx, fm in enumerate(front_matter):
                fm_title = str(fm.get("title", "")).upper()
                is_list_field = bool(fm.get("is_toc") or fm.get("is_lot") or fm.get("is_lof"))
                fm_elems.append(
                    self._p_xml(
                        run_xml(fm_title, self.font_body, self.size_chapter, bold=True),
                        style="TOCHeading" if is_list_field else "Heading1",
                        align="center",
                        line=self.line_toc if is_list_field else self.line_body,
                        after=pt_to_twips(12),
                        keep_next=True,
                        page_break_before=(idx > 0),
                    )
                )
                if fm.get("is_toc"):
                    fm_elems.append(
                        self._p_xml(
                            field_xml(
                                'TOC \\o "1-3" \\h \\z \\u',
                                self.font_body,
                                self.size_body,
                                placeholder="[Klik kanan -> Update Field di Word/LibreOffice untuk memperbarui Daftar Isi otomatis]",
                            ),
                            style="Normal",
                            align="left",
                            line=self.line_toc,
                            after=pt_to_twips(6),
                        )
                    )
                elif fm.get("is_lot"):
                    fm_elems.append(
                        self._p_xml(
                            field_xml(
                                'TOC \\h \\z \\c "Tabel"',
                                self.font_body,
                                self.size_body,
                                placeholder="[Klik kanan -> Update Field di Word/LibreOffice untuk memperbarui Daftar Tabel otomatis]",
                            ),
                            style="Normal",
                            align="left",
                            line=self.line_toc,
                            after=pt_to_twips(6),
                        )
                    )
                elif fm.get("is_lof"):
                    fm_elems.append(
                        self._p_xml(
                            field_xml(
                                'TOC \\h \\z \\c "Gambar"',
                                self.font_body,
                                self.size_body,
                                placeholder="[Klik kanan -> Update Field di Word/LibreOffice untuk memperbarui Daftar Gambar otomatis]",
                            ),
                            style="Normal",
                            align="left",
                            line=self.line_toc,
                            after=pt_to_twips(6),
                        )
                    )
                for blk in fm.get("blocks", []):
                    fm_elems.extend(self._render_block(blk))

            fm_sect = make_sectpr_xml(
                self.preset,
                section_type="nextPage",
                title_pg=False,
                pg_num_fmt=self.preset.get("front_matter_num_format", "lowerRoman"),
                pg_num_start=1,
                header_default_rid=self.RID_HDR_EMPTY,
                footer_default_rid=self.RID_FTR_CENTER,
            )
            sections_content.append((fm_elems, fm_sect))

        # 3. Chaptered Mode (Makalah / Laporan Akademik) OR Single-Section Mode (Tugas / Kantor)
        chapters = self.spec.get("chapters") or []
        if chapters:
            ch_cfg = self.preset.get("chapter", {})
            diff_first = bool(ch_cfg.get("different_first_page", False))
            first_pos = ch_cfg.get("first_page_number_pos", "footer_center")
            cont_pos = ch_cfg.get("continuation_page_number_pos", "footer_center")

            hdr_def = self.RID_HDR_RIGHT if cont_pos == "header_right" else self.RID_HDR_EMPTY
            ftr_def = self.RID_FTR_RIGHT if cont_pos == "footer_right" else (
                self.RID_FTR_CENTER if cont_pos == "footer_center" else self.RID_FTR_EMPTY
            )
            hdr_first = self.RID_HDR_EMPTY
            ftr_first = (
                self.RID_FTR_EMPTY
                if first_pos == "none"
                else (self.RID_FTR_CENTER if first_pos == "footer_center" else self.RID_FTR_RIGHT)
            )

            for idx, ch in enumerate(chapters):
                ch_elems: list[str] = []
                ch_title = str(ch.get("title", f"BAB {idx + 1}"))
                ch_upper = bool(ch_cfg.get("uppercase", True))
                ch_center = bool(ch_cfg.get("centered", True))
                ch_elems.append(
                    self._p_xml(
                        run_xml(ch_title.upper() if ch_upper else ch_title, self.font_body, self.size_chapter, bold=True),
                        style="Heading1",
                        align="center" if ch_center else "left",
                        line=self.line_body,
                        after=pt_to_twips(12),
                        keep_next=True,
                        keep_lines=True,
                    )
                )
                for blk in ch.get("blocks", []):
                    ch_elems.extend(self._render_block(blk))

                ch_sect = make_sectpr_xml(
                    self.preset,
                    section_type="nextPage",
                    title_pg=diff_first,
                    pg_num_fmt="decimal",
                    pg_num_start=1 if idx == 0 else None,
                    header_default_rid=hdr_def,
                    header_first_rid=hdr_first if diff_first else None,
                    footer_default_rid=ftr_def,
                    footer_first_rid=ftr_first if diff_first else None,
                )
                sections_content.append((ch_elems, ch_sect))

            refs = self.spec.get("references") or []
            refs_grouped = self.spec.get("references_grouped") or []
            if refs or refs_grouped:
                ref_elems = self._render_references(refs, grouped=refs_grouped or None)
                ref_sect = make_sectpr_xml(
                    self.preset,
                    section_type="nextPage",
                    title_pg=diff_first,
                    pg_num_fmt="decimal",
                    header_default_rid=hdr_def,
                    header_first_rid=hdr_first if diff_first else None,
                    footer_default_rid=ftr_def,
                    footer_first_rid=ftr_first if diff_first else None,
                )
                sections_content.append((ref_elems, ref_sect))
        else:
            # Flat Document Mode (Tugas, Surat/Nota Dinas, BAST, Laporan Kerja, SOP)
            body_elems: list[str] = []
            if self.spec.get("letterhead"):
                body_elems.extend(self._render_letterhead(self.spec["letterhead"]))
            if self.spec.get("doc_header_title"):
                body_elems.append(
                    self._p_xml(
                        run_xml(str(self.spec["doc_header_title"]).upper(), self.font_body, self.size_chapter, bold=True),
                        style="Heading1",
                        align="center",
                        line=self.line_caption,
                        before=pt_to_twips(10),
                        after=pt_to_twips(4),
                        keep_next=True,
                    )
                )
            if self.spec.get("doc_number"):
                body_elems.append(
                    self._p_xml(
                        run_xml(str(self.spec["doc_number"]), self.font_body, self.size_body),
                        align="center",
                        line=self.line_caption,
                        after=pt_to_twips(10),
                    )
                )
            if self.spec.get("meta_fields"):
                body_elems.extend(self._render_block({"type": "kv_table", "rows": self.spec["meta_fields"]}))
            if self.spec.get("recipient"):
                rec = self.spec["recipient"]
                if rec.get("place_date"):
                    body_elems.append(
                        self._p_xml(
                            run_xml(str(rec["place_date"]), self.font_body, self.size_body),
                            align="right",
                            line=self.line_caption,
                            before=pt_to_twips(8),
                            after=pt_to_twips(6),
                        )
                    )
                for ln in rec.get("lines", []):
                    body_elems.append(
                        self._p_xml(
                            run_xml(str(ln), self.font_body, self.size_body),
                            align="left",
                            line=self.line_caption,
                        )
                    )
            for blk in self.spec.get("blocks", []):
                body_elems.extend(self._render_block(blk))
            if self.spec.get("references") or self.spec.get("references_grouped"):
                body_elems.extend(
                    self._render_references(
                        self.spec.get("references") or [],
                        grouped=self.spec.get("references_grouped") or None,
                    )
                )
            if self.spec.get("signatures"):
                body_elems.extend(self._render_signatures(self.spec["signatures"]))

            show_page_num = bool(self.spec.get("show_page_numbers", self.category == "kuliah"))
            flat_pos = self.preset.get("chapter", {}).get("continuation_page_number_pos", "footer_center")
            flat_ftr = (
                self.RID_FTR_CENTER if flat_pos == "footer_center" else self.RID_FTR_RIGHT
            ) if show_page_num else self.RID_FTR_EMPTY
            flat_sect = make_sectpr_xml(
                self.preset,
                section_type=None,
                title_pg=False,
                pg_num_fmt="decimal" if show_page_num else None,
                pg_num_start=1 if show_page_num else None,
                header_default_rid=self.RID_HDR_EMPTY,
                footer_default_rid=flat_ftr,
            )
            sections_content.append((body_elems, flat_sect))

        # Assemble body: all sections except last attach their sectPr via trailing paragraph,
        # final section attaches its sectPr directly as final child of <w:body>.
        body_parts: list[str] = []
        for idx, (elems, sect_pr) in enumerate(sections_content):
            is_last = idx == len(sections_content) - 1
            if not is_last:
                body_parts.extend(elems)
                body_parts.append(self._section_break_p(sect_pr))
            else:
                body_parts.extend(elems)
                body_parts.append(sect_pr)

        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<w:document xmlns:w="{W_NS}" xmlns:r="{R_NS}" xmlns:wp="{WP_NS}" '
            f'xmlns:a="{A_NS}" xmlns:pic="{PIC_NS}">'
            f"<w:body>{''.join(body_parts)}</w:body></w:document>"
        )

    def _build_styles_xml(self) -> str:
        fam = xml_escape(self.font_body)
        code_fam = xml_escape(self.font_code)
        sz_body = pt_to_half_pt(self.size_body)
        sz_ch = pt_to_half_pt(self.size_chapter)
        sz_sub = pt_to_half_pt(self.size_subhead)
        sz_code = pt_to_half_pt(self.size_code)
        sz_cap = pt_to_half_pt(self.size_caption)
        sz_fn = pt_to_half_pt(self.size_footnote)
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<w:styles xmlns:w="{W_NS}">'
            "<w:docDefaults><w:rPrDefault><w:rPr>"
            f'<w:rFonts w:ascii="{fam}" w:hAnsi="{fam}" w:cs="{fam}"/>'
            '<w:color w:val="000000"/>'
            f'<w:sz w:val="{sz_body}"/><w:szCs w:val="{sz_body}"/>'
            "</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>"
            f'<w:spacing w:after="{self.after_body}" w:line="{self.line_body}" w:lineRule="auto"/>'
            "</w:pPr></w:pPrDefault></w:docDefaults>"
            '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
            '<w:name w:val="Normal"/><w:qFormat/>'
            "</w:style>"
            '<w:style w:type="paragraph" w:styleId="Heading1">'
            '<w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
            '<w:pPr><w:keepNext/><w:keepLines/><w:outlineLvl w:val="0"/></w:pPr>'
            f'<w:rPr><w:b/><w:sz w:val="{sz_ch}"/><w:szCs w:val="{sz_ch}"/></w:rPr>'
            "</w:style>"
            '<w:style w:type="paragraph" w:styleId="Heading2">'
            '<w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
            '<w:pPr><w:keepNext/><w:keepLines/><w:outlineLvl w:val="1"/></w:pPr>'
            f'<w:rPr><w:b/><w:sz w:val="{sz_sub}"/><w:szCs w:val="{sz_sub}"/></w:rPr>'
            "</w:style>"
            '<w:style w:type="paragraph" w:styleId="Heading3">'
            '<w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
            '<w:pPr><w:keepNext/><w:keepLines/><w:outlineLvl w:val="2"/></w:pPr>'
            f'<w:rPr><w:b/><w:sz w:val="{sz_sub}"/><w:szCs w:val="{sz_sub}"/></w:rPr>'
            "</w:style>"
            '<w:style w:type="paragraph" w:styleId="TOCHeading">'
            '<w:name w:val="TOC Heading"/><w:basedOn w:val="Normal"/><w:qFormat/>'
            '<w:pPr><w:keepNext/></w:pPr>'
            f'<w:rPr><w:b/><w:sz w:val="{sz_ch}"/><w:szCs w:val="{sz_ch}"/></w:rPr>'
            "</w:style>"
            '<w:style w:type="paragraph" w:styleId="Caption">'
            '<w:name w:val="caption"/><w:basedOn w:val="Normal"/><w:qFormat/>'
            f'<w:pPr><w:spacing w:line="{self.line_caption}" w:lineRule="auto"/></w:pPr>'
            f'<w:rPr><w:b/><w:sz w:val="{sz_cap}"/><w:szCs w:val="{sz_cap}"/></w:rPr>'
            "</w:style>"
            '<w:style w:type="paragraph" w:styleId="CodeBlock">'
            '<w:name w:val="Code Block"/><w:basedOn w:val="Normal"/>'
            f'<w:pPr><w:spacing w:line="{self.line_code}" w:lineRule="auto"/></w:pPr>'
            f'<w:rPr><w:rFonts w:ascii="{code_fam}" w:hAnsi="{code_fam}" w:cs="{code_fam}"/>'
            f'<w:sz w:val="{sz_code}"/><w:szCs w:val="{sz_code}"/></w:rPr>'
            "</w:style>"
            '<w:style w:type="paragraph" w:styleId="BibliographyHeading">'
            '<w:name w:val="Bibliography Heading"/><w:basedOn w:val="Normal"/>'
            f'<w:pPr><w:keepNext/><w:spacing w:before="160" w:after="80" w:line="{self.line_bib}" w:lineRule="auto"/></w:pPr>'
            f'<w:rPr><w:b/><w:sz w:val="{sz_sub}"/><w:szCs w:val="{sz_sub}"/></w:rPr>'
            "</w:style>"
            '<w:style w:type="paragraph" w:styleId="Bibliography">'
            '<w:name w:val="Bibliography"/><w:basedOn w:val="Normal"/>'
            f'<w:pPr><w:spacing w:after="{self.after_bib}" w:line="{self.line_bib}" w:lineRule="auto"/>'
            f'<w:ind w:left="{self.indent_hanging}" w:hanging="{self.indent_hanging}"/></w:pPr>'
            "</w:style>"
            '<w:style w:type="paragraph" w:styleId="BlockQuote">'
            '<w:name w:val="Quote"/><w:basedOn w:val="Normal"/>'
            f'<w:pPr><w:spacing w:line="{self.line_caption}" w:lineRule="auto"/>'
            f'<w:ind w:left="{cm_to_twips(1.27)}"/></w:pPr>'
            f'<w:rPr><w:sz w:val="{sz_cap}"/><w:szCs w:val="{sz_cap}"/></w:rPr>'
            "</w:style>"
            '<w:style w:type="character" w:styleId="FootnoteReference">'
            '<w:name w:val="footnote reference"/>'
            '<w:rPr><w:vertAlign w:val="superscript"/></w:rPr>'
            "</w:style>"
            '<w:style w:type="paragraph" w:styleId="FootnoteText">'
            '<w:name w:val="footnote text"/><w:basedOn w:val="Normal"/>'
            f'<w:pPr><w:spacing w:before="0" w:after="40" w:line="{self.line_caption}" w:lineRule="auto"/></w:pPr>'
            f'<w:rPr><w:rFonts w:ascii="{fam}" w:hAnsi="{fam}" w:cs="{fam}"/>'
            f'<w:sz w:val="{sz_fn}"/><w:szCs w:val="{sz_fn}"/></w:rPr>'
            "</w:style>"
            "</w:styles>"
        )

    def _build_settings_xml(self) -> str:
        fn_pr = (
            '<w:footnotePr><w:numRestart w:val="eachSect"/></w:footnotePr>'
            if self.footnote_restart == "eachSect"
            else ""
        )
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<w:settings xmlns:w="{W_NS}">'
            '<w:updateFields w:val="true"/>'
            '<w:defaultTabStop w:val="720"/>'
            f"{fn_pr}"
            "</w:settings>"
        )

    def _build_numbering_xml(self) -> str:
        fam = xml_escape(self.font_body)
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<w:numbering xmlns:w="{W_NS}">'
            '<w:abstractNum w:abstractNumId="0">'
            '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/>'
            '<w:lvlText w:val="\u2022"/><w:lvlJc w:val="left"/>'
            '<w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr>'
            f'<w:rPr><w:rFonts w:ascii="{fam}" w:hAnsi="{fam}"/></w:rPr>'
            "</w:lvl></w:abstractNum>"
            '<w:abstractNum w:abstractNumId="1">'
            '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/>'
            '<w:lvlText w:val="%1."/><w:lvlJc w:val="left"/>'
            '<w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr>'
            f'<w:rPr><w:rFonts w:ascii="{fam}" w:hAnsi="{fam}"/></w:rPr>'
            "</w:lvl></w:abstractNum>"
            '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
            '<w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>'
            "</w:numbering>"
        )

    def _hdr_ftr_xml(self, root_tag: str, page_align: str | None) -> str:
        if page_align:
            inner = self._p_xml(
                field_xml("PAGE", self.font_body, self.size_body),
                align=page_align,
                line=self.line_caption,
            )
        else:
            inner = self._p_xml("", align="left", line=self.line_caption)
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<w:{root_tag} xmlns:w="{W_NS}" xmlns:r="{R_NS}">{inner}</w:{root_tag}>'
        )

    def _build_footnotes_xml(self) -> str:
        fam = xml_escape(self.font_body)
        sz_fn = pt_to_half_pt(self.size_footnote)
        fn_items = [
            '<w:footnote w:type="separator" w:id="-1">'
            '<w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
            '<w:r><w:separator/></w:r></w:p></w:footnote>',
            '<w:footnote w:type="continuationSeparator" w:id="0">'
            '<w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
            '<w:r><w:continuationSeparator/></w:r></w:p></w:footnote>',
        ]
        for fn_id, fn_text in self.footnotes:
            ref_run = (
                "<w:r><w:rPr>"
                '<w:rStyle w:val="FootnoteReference"/>'
                f'<w:rFonts w:ascii="{fam}" w:hAnsi="{fam}" w:cs="{fam}"/>'
                f'<w:sz w:val="{sz_fn}"/><w:szCs w:val="{sz_fn}"/><w:vertAlign w:val="superscript"/>'
                "</w:rPr><w:footnoteRef/></w:r>"
            )
            body_runs = rich_runs_xml(
                f" {fn_text}",
                self.font_body,
                self.size_footnote,
                code_family=self.font_code,
                code_size_pt=max(8.0, self.size_footnote - 1.0),
            )
            p_xml = self._p_xml(
                ref_run + body_runs,
                style="FootnoteText",
                align="left",
                line=self.line_caption,
                after=pt_to_twips(2),
            )
            fn_items.append(f'<w:footnote w:id="{fn_id}">{p_xml}</w:footnote>')
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<w:footnotes xmlns:w="{W_NS}" xmlns:r="{R_NS}">{"".join(fn_items)}</w:footnotes>'
        )

    def _build_document_rels_xml(self) -> str:
        rels = [
            ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles", "styles.xml"),
            ("rId2", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings", "settings.xml"),
            ("rId3", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering", "numbering.xml"),
            (self.RID_HDR_EMPTY, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header", "header_empty.xml"),
            (self.RID_HDR_RIGHT, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header", "header_right.xml"),
            (self.RID_FTR_EMPTY, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer", "footer_empty.xml"),
            (self.RID_FTR_CENTER, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer", "footer_center.xml"),
            (self.RID_FTR_RIGHT, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer", "footer_right.xml"),
        ]
        if self.footnotes:
            rels.append((
                self.RID_FOOTNOTES,
                "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes",
                "footnotes.xml",
            ))
        rels += self.extra_rels
        entries = "".join(
            f'<Relationship Id="{rid}" Type="{rtype}" Target="{target}"/>'
            for rid, rtype, target in rels
        )
        return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="{REL_NS}">{entries}</Relationships>'

    def _build_root_rels_xml(self) -> str:
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<Relationships xmlns="{REL_NS}">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
            "</Relationships>"
        )

    def _build_content_types_xml(self) -> str:
        defaults = [
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
            '<Default Extension="xml" ContentType="application/xml"/>',
        ]
        if "png" in self.media_exts:
            defaults.append('<Default Extension="png" ContentType="image/png"/>')
        if "jpeg" in self.media_exts:
            defaults.append('<Default Extension="jpeg" ContentType="image/jpeg"/>')
        overrides = [
            '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>',
            '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>',
            '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>',
            '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>',
            '<Override PartName="/word/header_empty.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>',
            '<Override PartName="/word/header_right.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>',
            '<Override PartName="/word/footer_empty.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>',
            '<Override PartName="/word/footer_center.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>',
            '<Override PartName="/word/footer_right.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>',
            '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>',
        ]
        if self.footnotes:
            overrides.append(
                '<Override PartName="/word/footnotes.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"/>'
            )
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<Types xmlns="{CT_NS}">{"".join(defaults)}{"".join(overrides)}</Types>'
        )

    def _build_core_props_xml(self) -> str:
        title = xml_escape(self.spec.get("title", self.spec.get("cover", {}).get("title", "ForDoc Document")))
        author = xml_escape(self.spec.get("author", "ForDoc"))
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            f"<dc:title>{title}</dc:title>"
            f"<dc:creator>{author}</dc:creator>"
            f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
            f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>'
            "</cp:coreProperties>"
        )

    def write(self, output_path: Path) -> Path:
        doc_xml = self._build_document_xml()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", self._build_content_types_xml().encode("utf-8"))
            zf.writestr("_rels/.rels", self._build_root_rels_xml().encode("utf-8"))
            zf.writestr("docProps/core.xml", self._build_core_props_xml().encode("utf-8"))
            zf.writestr("word/document.xml", doc_xml.encode("utf-8"))
            zf.writestr("word/styles.xml", self._build_styles_xml().encode("utf-8"))
            zf.writestr("word/settings.xml", self._build_settings_xml().encode("utf-8"))
            zf.writestr("word/numbering.xml", self._build_numbering_xml().encode("utf-8"))
            zf.writestr("word/header_empty.xml", self._hdr_ftr_xml("hdr", None).encode("utf-8"))
            zf.writestr("word/header_right.xml", self._hdr_ftr_xml("hdr", "right").encode("utf-8"))
            zf.writestr("word/footer_empty.xml", self._hdr_ftr_xml("ftr", None).encode("utf-8"))
            zf.writestr("word/footer_center.xml", self._hdr_ftr_xml("ftr", "center").encode("utf-8"))
            zf.writestr("word/footer_right.xml", self._hdr_ftr_xml("ftr", "right").encode("utf-8"))
            if self.footnotes:
                zf.writestr("word/footnotes.xml", self._build_footnotes_xml().encode("utf-8"))
            zf.writestr("word/_rels/document.xml.rels", self._build_document_rels_xml().encode("utf-8"))
            for media_path, media_bytes in self.media_files:
                zf.writestr(media_path, media_bytes)
        return output_path


def build_docx(spec: dict[str, Any], preset_ref: str | Path | None, output_path: str | Path) -> Path:
    """Build a native OOXML .docx file from a spec dict and preset reference."""
    chosen = preset_ref or spec.get("preset")
    if not chosen:
        cat = str(spec.get("category", "kuliah")).strip().lower()
        chosen = "kantor-dinas-id" if cat == "kantor" else "akademik-id"
    preset = load_preset(chosen)
    builder = DocxPackageBuilder(spec, preset)
    return builder.write(Path(output_path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ForDoc v0.2 Zero-Dependency .docx Builder")
    parser.add_argument("--spec", required=True, help="Path to JSON document specification")
    parser.add_argument("--output", required=True, help="Path to output .docx file")
    parser.add_argument("--preset", default=None, help="Preset ID (akademik-id, artikel-jurnal-id, pascasarjana-b5-id, kantor-dinas-id, kantor-f4-dinas, internasional-apa-ieee) or JSON path")
    args = parser.parse_args(argv)

    spec_path = Path(args.spec)
    with spec_path.open("r", encoding="utf-8") as fh:
        spec = json.load(fh)

    out_path = build_docx(spec, args.preset, args.output)
    print(f"[OK] Built native .docx: {out_path} ({out_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
