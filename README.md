<p align="left">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/svg/fordoc-lockup-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="brand/svg/fordoc-lockup-light.svg">
    <img alt="ForDoc" src="brand/svg/fordoc-lockup-light.svg" width="280">
  </picture>
</p>

# ForDoc

<p>
  <a href="https://github.com/Aydrz/ForDoc/releases/latest">
    <img src="https://img.shields.io/badge/Version-v0.1-1e6bf1?style=for-the-badge" alt="ForDoc v0.1" />
  </a>
  &nbsp;
  <a href="docs/media/fordoc-promo.mp4">
    <img src="https://img.shields.io/badge/Watch-Promo%20Video%20(25s)-141619?style=for-the-badge" alt="Watch ForDoc Promo Video" />
  </a>
</p>

**ForDoc (`v0.1`)** is an open-source, zero-dependency AI agent skill and Python OOXML toolkit for building, inspecting, auditing, and repairing formal, academic, and office documents (`.docx` and `.pdf`).

Designed to be universal for any university, government office, or company, ForDoc separates academic and office workflows through a mandatory **Category Intake Gate**, ships with modular JSON presets (A4 and F4/Folio), supports inline rich text (`*italic*`, `**bold**`, `` `code` ``), enforces strict anti-fabrication (`SOURCE_LOCK`), and runs automated **5-Tier OOXML QA** using Python Standard Library only (no `pip install` required).

## Promo Video

<p align="center">
  <a href="https://github.com/Aydrz/ForDoc/releases/download/v1.0.0/fordoc-promo.mp4">
    <img src="docs/media/fordoc-preview.gif" alt="ForDoc 25-Second Promo Video Preview" width="100%" />
  </a>
</p>

<p align="center">
  <sub>Auto-playing animated preview. Click the preview to watch or download the full 1080p HD MP4 with audio (<a href="https://github.com/Aydrz/ForDoc/releases/download/v1.0.0/fordoc-promo.mp4">Direct HD MP4</a> | <a href="docs/media/fordoc-promo.mp4">Repository MP4</a>).</sub>
</p>

## Key Capabilities

- **Mandatory Category Intake Gate (Academic vs. Office):** Whenever a prompt is ambiguous, the agent pauses and asks cleanly across two distinct tracks before drafting:
  - **Academic (`Kuliah`):** Assignments (`Tugas`), Papers (`Makalah`), and Academic Reports (`Laporan Praktikum`, `Laporan Magang/PKL`, `Proposal`, `Skripsi`).
  - **Office (`Kantor`):** Official Letters (`Surat Resmi`, `Nota Dinas`, `Surat Tugas`, `Undangan`), Minutes & Handover (`BAST`, `Notulen`, `Memo`, `SPPD`), and Work Documents (`Laporan Kerja`, `Proposal Proyek`, `SOP`, `KAK/TOR`).
- **Zero-Dependency Python OOXML Toolkit (`scripts/`):** Runs on any Python 3.9+ environment with zero external packages:
  - `scripts/build_docx.py`: Builds native WordprocessingML `.docx` files with inline rich text (`*italic*`, `**bold**`, `` `code` ``), semantic Headings, `nextPage` section breaks, `<w:titlePg/>` split chapter numbering, native `{ TOC }` & `PAGE` fields, table headers (`w:tblHeader`, `w:cantSplit`), embedded PNG/JPEG figures, official letterheads with double borders, and 1- or 2-column signature blocks.
  - `scripts/inspect_docx.py`: Inspects any existing `.docx` template from a campus or office and exports its exact geometry, font, spacing, and indents into a reusable ForDoc preset JSON.
  - `scripts/md_to_spec.py`: Converts clean Markdown (with optional YAML frontmatter, headings, tables, code blocks, images, and references) into a ForDoc JSON spec and optionally compiles directly to `.docx`.
  - `scripts/audit_docx.py`: Runs automated **5-Tier QA** (Structural OOXML + subheading consistency, Format vs. Preset + sequential caption numbering, Content/Hygiene, APA & IEEE Citation-Bibliography Integrity + alphabetical check, and honest Visual QA reporting).
  - `scripts/repair_docx.py`: Non-destructively repairs raw `.docx` files without overwriting the original source.
- **Modular Presets (`presets/`) & Ready Examples (`examples/`):** Ships with `akademik-id.json`, `kantor-dinas-id.json`, `kantor-f4-dinas.json`, and `internasional-apa-ieee.json`, plus 4 ready-to-run JSON examples covering academic and office categories.
- **Automated Test Suite (`tests/`):** Verified end-to-end with `python -m unittest discover -s tests -v`.

## Repository Layout

```text
ForDoc/
├── README.md
├── LICENSE
├── .gitignore
├── brand/
│   ├── BRAND.md
│   ├── svg/
│   └── png/
├── docs/
│   └── media/
│       ├── fordoc-preview.gif
│       └── fordoc-promo.mp4
├── examples/
│   ├── 01-tugas-kuliah.json
│   ├── 02-makalah-akademik.json
│   ├── 03-nota-dinas-kantor.json
│   └── 04-bast-kantor.json
├── tests/
│   └── test_fordoc_engine.py
└── skills/
    └── ForDoc/
        ├── SKILL.md
        ├── presets/
        │   ├── akademik-id.json
        │   ├── kantor-dinas-id.json
        │   ├── kantor-f4-dinas.json
        │   └── internasional-apa-ieee.json
        ├── references/
        │   ├── category-blueprints.md
        │   └── qa-rubric-and-ooxml.md
        └── scripts/
            ├── ooxml_core.py
            ├── build_docx.py
            ├── inspect_docx.py
            ├── md_to_spec.py
            ├── audit_docx.py
            └── repair_docx.py
```

## Quick CLI Usage

Run directly with Python 3.9+ standard library only (zero `pip install`):

```bash
# 1. Build a native .docx from an example spec and preset
python skills/ForDoc/scripts/build_docx.py --spec examples/02-makalah-akademik.json --output makalah.docx --preset akademik-id

# 2. Extract a reusable preset directly from an existing campus/office .docx template
python skills/ForDoc/scripts/inspect_docx.py template-resmi.docx --export-preset skills/ForDoc/presets/custom.json --category kuliah

# 3. Convert Markdown directly into a spec and native .docx
python skills/ForDoc/scripts/md_to_spec.py naskah.md --output spec.json --build-docx hasil.docx --preset akademik-id

# 4. Run automated 5-Tier QA audit (Exit Code 0 on pass, 1 on critical defects)
python skills/ForDoc/scripts/audit_docx.py makalah.docx --preset akademik-id --doc-type makalah

# 5. Non-destructively repair an existing messy .docx
python skills/ForDoc/scripts/repair_docx.py messy.docx --output messy-repaired.docx --preset kantor-f4-dinas

# 6. Run the automated unit & integration test suite
python -m unittest discover -s tests -v
```

## Installation

### Option 1: Install via `skills` CLI

```bash
npx skills add Aydrz/ForDoc
```

### Option 2: Download the Release ZIP

Download the latest Skill ZIP from [GitHub Releases](https://github.com/Aydrz/ForDoc/releases/latest) and extract the `ForDoc/` folder into your AI assistant's skills directory.

### Option 3: Copy Manually from Source

Copy `skills/ForDoc` to your assistant's skills directory:

- **Antigravity (Global):** `%USERPROFILE%\.gemini\config\skills\ForDoc`
- **Workspace (`.agents`):** `<project-root>\.agents\skills\ForDoc`
- **Claude Code / Cursor / Windsurf:** `<project-root>\.claude\skills\ForDoc`

## Customizing for Your University or Organization

ForDoc ships with zero personal data, university names, or institutional logos. To match your official style guide:

1. Extract a preset automatically from your existing template with `python scripts/inspect_docx.py your-template.docx --export-preset local-preset.json`, or copy any JSON inside `skills/ForDoc/presets/`.
2. Pass `--preset path/to/local-preset.json` or attach your official guidelines in chat. User-provided rules always take priority over built-in defaults.

## License

Released under the **MIT License**. See [LICENSE](LICENSE).
