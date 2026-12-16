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
  <img src="https://img.shields.io/badge/Python-3.9%2B%20Zero%20Pip%20Deps-141619?style=for-the-badge" alt="Python 3.9+ Zero Pip Deps" />
  &nbsp;
  <img src="https://img.shields.io/badge/QA-5--Tier%20OOXML%20Audit-B83227?style=for-the-badge" alt="5-Tier OOXML Audit" />
  &nbsp;
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-1B365D?style=for-the-badge" alt="MIT License" />
  </a>
</p>

**ForDoc (`v0.1`)** is an open-source, zero-dependency AI agent skill and pure-Python OOXML toolkit for creating, inspecting, auditing, and repairing formal, academic, and office documents (`.docx` and `.pdf`).

Instead of letting AI agents guess margins, invent citations, or write fragile `.docx` scripts from scratch, ForDoc enforces a mandatory **Category Intake Gate (Academic vs. Office)**, compiles native WordprocessingML with modular A4/F4 presets and inline rich text (`*italic*`, `**bold**`, `` `code` ``), blocks fabricated sources via **`SOURCE_LOCK`**, and verifies every output through an automated **5-Tier QA auditor** using **Python Standard Library only** (zero `pip install` required).

## Promo Preview

<p align="center">
  <a href="https://github.com/Aydrz/ForDoc/releases/download/v1.0.0/fordoc-promo.mp4">
    <img src="docs/media/fordoc-preview.gif" alt="ForDoc v0.1 25-Second Promo Video Preview" width="100%" />
  </a>
</p>

<p align="center">
  <sub>Auto-playing animated preview (25s). Click to watch or download the full 1080p HD MP4 with audio (<a href="https://github.com/Aydrz/ForDoc/releases/download/v1.0.0/fordoc-promo.mp4">Direct HD MP4</a> | <a href="docs/media/fordoc-promo.mp4">Repository MP4</a> | <a href="https://github.com/Aydrz/ForDoc/releases/latest">Download Skill ZIP</a>).</sub>
</p>

---

## Why ForDoc?

- **No more broken layouts:** Generates real OOXML (`Heading1..3`, `nextPage` section breaks, `<w:titlePg/>` split chapter pagination, native `{ TOC }` & `PAGE` fields, `<w:tblHeader/>`, `<w:cantSplit/>`, and `<w:updateFields w:val="true"/>`).
- **Academic and office tracks stay separate:** Assignments (`Tugas`) and official letters (`Surat`/`Nota Dinas`/`BAST`) never get polluted with unsolicited academic covers or `BAB I-III` chapters.
- **Zero external Python dependencies:** Every script in `skills/ForDoc/scripts/` runs out of the box on Python 3.9+ (Windows, macOS, Linux, CI) without installing `python-docx` or `lxml`.
- **Zero fabricated citations (`SOURCE_LOCK`):** Invented authors, DOIs, letter numbers, or metrics are strictly forbidden; missing details are explicitly marked with `[DIISI PENGGUNA: ...]`.

---

## Category Intake Gate (Academic vs. Office)

Whenever a user request does not explicitly state both the category and concrete document type, an agent using ForDoc pauses and asks once across two clean tracks:

| Track | Document Group | Supported Types | Default Preset | Key Structural Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **Academic (`Kuliah`)** | **1. Assignments (`Tugas`)** | Essay, Analysis, Resume, Review, Case Study, Exam Answers | `akademik-id` | Clean flat layout with identity header; no forced Cover, TOC, or Chapters unless requested. |
| **Academic (`Kuliah`)** | **2. Papers (`Makalah`)** | Course Papers, Seminar Papers | `akademik-id` | Cover (unnumbered) -> Front matter (`lowerRoman`, 1.5 TOC) -> Chapters (`w:titlePg` split page numbers) -> A-Z Bibliography. |
| **Academic (`Kuliah`)** | **3. Academic Reports (`Laporan`)** | Lab Reports, Internship/PKL Reports, Proposals, Theses | `akademik-id` / `internasional-apa-ieee` | Multi-chapter OOXML structure, sequential `Tabel`/`Gambar` captions, `Courier New 11 pt` code blocks. |
| **Office (`Kantor`)** | **4. Letters & Memos (`Surat`)** | Official Letters (`Surat Resmi`), `Nota Dinas`, Assignment Letters, Invitations | `kantor-dinas-id` / `kantor-f4-dinas` | Double-rule letterhead (`kop surat`), aligned `Nomor/Lampiran/Perihal` block, recipient block, right-aligned signature. |
| **Office (`Kantor`)** | **5. Minutes & Handover (`Administrasi`)** | Handover Minutes (`BAST`), Meeting Minutes (`Notulen`), Internal Memos, SPPD | `kantor-dinas-id` / `kantor-f4-dinas` | Structured party/item tables + side-by-side 2-column signature blocks (`Pihak Pertama` & `Pihak Kedua`). |
| **Office (`Kantor`)** | **6. Work Documents (`Laporan Kerja`)** | Progress Reports, Project Proposals, SOPs, Terms of Reference (`KAK/TOR`) | `kantor-dinas-id` | Clean executive layout, bordered progress/procedure tables, formal approval block. |

---

## Zero-Dependency Python OOXML Toolkit

All five tools live in `skills/ForDoc/scripts/` and share `ooxml_core.py` (100% Python Standard Library):

| Script | Purpose | Key Capabilities |
| :--- | :--- | :--- |
| `scripts/build_docx.py` | **Native `.docx` Builder** | Compiles structured JSON + preset into Word-ready `.docx` with inline `*italic*`, `**bold**`, `***bold-italic***`, `` `code` ``, embedded PNG/JPEG figures, letterheads, tables, code blocks, and 1- or 2-column signatures. |
| `scripts/inspect_docx.py` | **Template Style Extractor** | Reads any existing `.docx` template from a campus or office and exports its paper size, margins (cm), font family/size, line spacing, indents, and `w:titlePg` settings directly to a reusable ForDoc JSON preset. |
| `scripts/md_to_spec.py` | **Markdown-to-DOCX Converter** | Converts clean Markdown (YAML frontmatter, `# BAB`, `##`, pipe tables, fenced code, `![Caption](...)`, lists, `# DAFTAR PUSTAKA`) into `spec.json` and optionally builds `.docx` in one command. |
| `scripts/audit_docx.py` | **5-Tier OOXML Auditor** | Runs automated checks across all 5 QA tiers, returning a readable or `--json` report with `Exit Code 0` (pass) or `1` (critical defects). |
| `scripts/repair_docx.py` | **Non-Destructive Repairer** | Cleans consecutive empty-paragraph spam, normalizes paper/margins/fonts/spacing to any preset, cleans em/en-dashes, and enables `<w:updateFields/>` without overwriting the source file. |

### Quick CLI Commands

```bash
# 1. Build a native .docx from any JSON spec and preset
python skills/ForDoc/scripts/build_docx.py --spec examples/02-makalah-akademik.json --output makalah.docx --preset akademik-id

# 2. Extract a reusable preset directly from your campus or office .docx template
python skills/ForDoc/scripts/inspect_docx.py template-resmi.docx --export-preset skills/ForDoc/presets/custom.json --category kuliah

# 3. Convert Markdown straight to spec.json and native .docx in one shot
python skills/ForDoc/scripts/md_to_spec.py draft.md --output spec.json --build-docx hasil.docx --preset akademik-id

# 4. Run automated 5-Tier QA audit (add --json for CI/agent parsing)
python skills/ForDoc/scripts/audit_docx.py makalah.docx --preset akademik-id --doc-type makalah

# 5. Non-destructively repair a messy existing .docx file
python skills/ForDoc/scripts/repair_docx.py messy.docx --output messy-repaired.docx --preset kantor-f4-dinas

# 6. Run the full automated test suite (10 unit & integration tests)
python -m unittest discover -s tests -v
```

---

## Modular Presets & Bundled Examples

### Built-in Presets (`skills/ForDoc/presets/`)

| Preset ID | Paper | Margins (T-B-L-R) | Body Font & Spacing | Pagination & Style |
| :--- | :--- | :--- | :--- | :--- |
| `akademik-id` | A4 (`21.0 x 29.7 cm`) | `4 - 3 - 4 - 3 cm` | Times New Roman `12 pt`, `2.0x` (`1.5x` TOC) | `lowerRoman` front matter, `w:titlePg` split chapters, `1.27 cm` indent, APA |
| `kantor-dinas-id` | A4 (`21.0 x 29.7 cm`) | `2.5 - 2.5 - 3.0 - 2.5 cm` | Arial `11 pt`, `1.15x` | Flush-left office paragraphs, double-rule letterhead, 1/2-col signatures |
| `kantor-f4-dinas` | F4 / Folio (`21.5 x 33.0 cm`) | `2.5 - 2.5 - 3.0 - 2.5 cm` | Arial `11 pt`, `1.15x` | Indonesian government F4/Folio official letter, Nota Dinas, and BAST format |
| `internasional-apa-ieee` | A4 (`21.0 x 29.7 cm`) | `2.54 cm` all sides | Times New Roman `12 pt`, `2.0x` | 1-inch margins, APA 7th or IEEE `[1]` numeric citation workflows |

### Ready-to-Run Examples (`examples/`)

| Example Spec | Category | Preset | Demonstrates |
| :--- | :--- | :--- | :--- |
| [`examples/01-tugas-kuliah.json`](examples/01-tugas-kuliah.json) | Academic (`tugas`) | `akademik-id` | Flat coursework layout, identity `kv_table`, inline `*italic*`/`**bold**`/`` `code` ``, SQL code listing |
| [`examples/02-makalah-akademik.json`](examples/02-makalah-akademik.json) | Academic (`makalah`) | `akademik-id` | Full cover, `lowerRoman` Kata Pengantar + native TOC, BAB I-III `w:titlePg`, comparison table, APA bibliography |
| [`examples/03-nota-dinas-kantor.json`](examples/03-nota-dinas-kantor.json) | Office (`kantor`) | `kantor-f4-dinas` | F4 Folio paper, double-rule letterhead, Nota Dinas metadata grid, single right-aligned signature |
| [`examples/04-bast-kantor.json`](examples/04-bast-kantor.json) | Office (`kantor`) | `kantor-dinas-id` | Handover minutes (`BAST`), asset table with header repeat, parallel 2-column signatures |

---

## Automated 5-Tier QA Verification

Every document built or repaired by ForDoc can be audited deterministically via `scripts/audit_docx.py`:

| Tier | Scope | What Is Verified |
| :--- | :--- | :--- |
| **Tier 1: Structural** | OOXML Integrity | Valid ZIP & well-formed XML across all parts, semantic `Heading1..3`, `<w:titlePg/>`, native `TOC` & `PAGE` fields, zero manual dotted TOC lines, zero consecutive empty paragraphs, and consistent subheading numbering (`1.1` vs `A.`). |
| **Tier 2: Format** | Preset Fidelity | Paper size (`A4`/`F4`/`Letter`), exact margins (`+/- 35 twips`), dominant font & size, line spacing, `Tabel` captions placed above tables, `Gambar` captions placed below figures, and sequential caption numbering with zero gaps or duplicates. |
| **Tier 3: Content** | Prose & Hygiene | Word count sanity, explicit inventory of `[DIISI PENGGUNA: ...]` / `[DATA CONTOH]` placeholders, zero em-dash (`U+2014`) or en-dash (`U+2013`), and AI cliche detection. |
| **Tier 4: Source** | `SOURCE_LOCK` | Verifies both APA `(Author, 2024)` and IEEE `[1]` in-text citations exist in the Bibliography, plus alphabetical A-Z ordering check for APA references. |
| **Tier 5: Visual** | Layout Inspection | Converts `.docx` to PDF via headless LibreOffice (`soffice`) when `--render-dir` is passed; if LibreOffice is not installed, reports honestly `VISUAL_QA = NOT_AVAILABLE` instead of faking a pass. |

---

## Bundled Skill Suite & Auto-Update

Running `npx skills add Aydrz/ForDoc` installs **5 coordinated skills** together so every academic or office document automatically passes human-quality prose checks before OOXML compilation:

| Bundled Skill | Role in ForDoc Workflow | Upstream Repository & Author | License |
| :--- | :--- | :--- | :---: |
| **`ForDoc`** | Core OOXML `.docx`/`.pdf` engine, Category Intake Gate, `SOURCE_LOCK`, 5-Tier QA | [Aydrz/ForDoc](https://github.com/Aydrz/ForDoc) (Aydrz) | MIT |
| **`humanizer`** | Removes structural AI tells & adapts prose into natural human Indonesian/English | [blader/humanizer](https://github.com/blader/humanizer) (Siqi Chen) | MIT |
| **`antislop`** | Core Anti-Slop mechanism & Delivery Gate required by `antislop-copywriting` | [miqdadbadjuber/anti-slop](https://github.com/miqdadbadjuber/anti-slop) (Miqdad Badjuber) | MIT |
| **`antislop-copywriting`** | Strips AI buzzwords, significance inflation, and fabricated claims from headings & prose | [miqdadbadjuber/anti-slop](https://github.com/miqdadbadjuber/anti-slop) (Miqdad Badjuber) | MIT |
| **`stop-slop`** | Enforces active voice, zero filler adverbs, rhythm variation, and 50-point prose rubric (`>= 35/50`) | [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) (Hardik Pandya) | MIT |

All four bundled companion skills are kept up to date automatically every Monday via [`.github/workflows/sync-companion-skills.yml`](.github/workflows/sync-companion-skills.yml) (`cron` + `workflow_dispatch`), preserving each upstream `LICENSE` file inside its respective `skills/<name>/` directory.

---

## Installation

### Option 1: Install Full 5-Skill Suite via `skills` CLI

```bash
npx skills add Aydrz/ForDoc
```

This installs `ForDoc`, `humanizer`, `antislop`, `antislop-copywriting`, and `stop-slop` in one command.

### Option 2: Download the Release ZIP

Download `ForDoc-v0.1-Skill.zip` from [GitHub Releases](https://github.com/Aydrz/ForDoc/releases/latest) and extract the `ForDoc/` folder directly into your AI assistant's skills directory.

### Option 3: Copy Manually from Source

Copy `skills/ForDoc` to your AI coding assistant's skills directory:

- **Antigravity (Global):** `%USERPROFILE%\.gemini\config\skills\ForDoc`
- **Project Workspace (`.agents`):** `<project-root>\.agents\skills\ForDoc`
- **Claude Code / Cursor / Windsurf:** `<project-root>\.claude\skills\ForDoc`

### Example Prompts in Chat

- *"Use ForDoc to help me prepare a formal document on network asset management."* *(Triggers the Academic vs. Office Category Intake Gate automatically.)*
- *"Use ForDoc to write an academic paper (`Makalah`) on Zero Trust networking with `akademik-id` preset, native TOC, and run `audit_docx.py`."*
- *"Use ForDoc to draft an office Handover Minute (`BAST`) on F4 paper with a double-rule letterhead and 2-column signatures."*
- *"Extract a reusable ForDoc preset from `campus-template.docx` with `inspect_docx.py`, then repair `draft.docx` without overwriting the original."*

---

## Repository Layout

```text
ForDoc/
├── README.md
├── LICENSE
├── .gitignore
├── brand/
│   ├── BRAND.md                     # Colophon Rule v0.1 brand & usage guidelines
│   ├── svg/                         # Pure-vector light/dark lockups & symbols
│   └── png/                         # High-DPI raster exports
├── docs/
│   └── media/
│       ├── fordoc-preview.gif       # Auto-playing animated README preview
│       └── fordoc-promo.mp4         # Full 1080p 30fps promo video with audio
├── examples/
│   ├── 01-tugas-kuliah.json
│   ├── 02-makalah-akademik.json
│   ├── 03-nota-dinas-kantor.json
│   └── 04-bast-kantor.json
├── .github/
│   └── workflows/
│       ├── publish-package.yml            # GitHub Packages publisher (@aydrz/fordoc)
│       └── sync-companion-skills.yml      # Weekly auto-sync for bundled MIT companion skills
├── tests/
│   └── test_fordoc_engine.py              # 10 stdlib unittest cases (Exit Code 0)
└── skills/
    ├── ForDoc/
    │   ├── SKILL.md
    │   ├── presets/
    │   │   ├── akademik-id.json
    │   │   ├── kantor-dinas-id.json
    │   │   ├── kantor-f4-dinas.json
    │   │   └── internasional-apa-ieee.json
    │   ├── references/
    │   │   ├── category-blueprints.md
    │   │   └── qa-rubric-and-ooxml.md
    │   └── scripts/
    │       ├── ooxml_core.py
    │       ├── build_docx.py
    │       ├── inspect_docx.py
    │       ├── md_to_spec.py
    │       ├── audit_docx.py
    │       └── repair_docx.py
    ├── humanizer/                         # Bundled MIT upstream (blader/humanizer)
    ├── antislop/                          # Bundled MIT upstream (miqdadbadjuber/anti-slop)
    ├── antislop-copywriting/              # Bundled MIT upstream (miqdadbadjuber/anti-slop)
    └── stop-slop/                         # Bundled MIT upstream (hardikpandya/stop-slop)
```

## Customizing for Your University or Organization

ForDoc ships with zero personal data, university names, or institutional logos. To match your local style guide:

1. Extract a preset automatically from your existing template using `python skills/ForDoc/scripts/inspect_docx.py your-template.docx --export-preset local-preset.json`, or copy any JSON inside `skills/ForDoc/presets/`.
2. Pass `--preset path/to/local-preset.json` (or save it as `local-*.json` in your local `presets/` folder). Official guidelines you provide always override built-in presets.

## Credits & Third-Party Attribution

ForDoc gratefully bundles and automatically tracks the following open-source MIT companion skills (each original copyright notice and `LICENSE` file is preserved verbatim inside its bundled folder):

- **Humanizer** by **Siqi Chen (`blader`)**: [https://github.com/blader/humanizer](https://github.com/blader/humanizer) (MIT License, Copyright (c) 2025 Siqi Chen).
- **Anti-Slop (`antislop` & `antislop-copywriting`)** by **Miqdad Badjuber**: [https://github.com/miqdadbadjuber/anti-slop](https://github.com/miqdadbadjuber/anti-slop) (MIT License, Copyright (c) 2026 Miqdad Badjuber).
- **Stop Slop (`stop-slop`)** by **Hardik Pandya**: [https://github.com/hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) (MIT License, Copyright (c) 2025 Hardik Pandya).

## Brand Identity & License

- **Visual Identity:** Pure-vector Swiss Modernist *Colophon Rule* v0.1 mark and lockups documented in [`brand/BRAND.md`](brand/BRAND.md).
- **License:** ForDoc itself is released under the **MIT License** ([LICENSE](LICENSE)); bundled companion skills remain under their respective upstream **MIT Licenses**.
