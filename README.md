<div align="center">

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/svg/fordoc-lockup-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="brand/svg/fordoc-lockup-light.svg" />
    <img alt="ForDoc" src="brand/svg/fordoc-lockup-light.svg" width="300" />
  </picture>
</p>

<h1>ForDoc</h1>

<p>
  <strong>Zero-dependency AI agent skill suite and pure-Python OOXML toolkit for formal, academic, and office documents.</strong><br />
  Bundles <strong>6 MIT-licensed skills</strong> (core <code>ForDoc</code> + <code>naskah-id</code> EYD V / OpenAlex verifier + 3-skill anti-slop prose gate) with weekly auto-sync, <code>SOURCE_LOCK</code>, and 5-tier OOXML QA.
</p>

<p>
  <a href="https://github.com/Aydrz/ForDoc/releases/latest"><img src="https://img.shields.io/badge/Skill-v0.2.0-1E6BF1?style=flat-square&logo=github&logoColor=FFFFFF" alt="ForDoc v0.2.0" /></a>
  <img src="https://img.shields.io/badge/Python-3.9%2B_Zero_Pip_Deps-141619?style=flat-square&logo=python&logoColor=FFFFFF" alt="Python 3.9+ Zero Pip Deps" />
  <img src="https://img.shields.io/badge/Bundled_Skills-6_MIT_Skills-1B365D?style=flat-square" alt="6 Bundled MIT Skills" />
  <img src="https://img.shields.io/badge/QA-5--Tier_OOXML_Audit-B83227?style=flat-square" alt="5-Tier OOXML Audit" />
  <a href=".github/workflows/sync-companion-skills.yml"><img src="https://img.shields.io/badge/Companion_Sync-Weekly-15803D?style=flat-square&logo=githubactions&logoColor=FFFFFF" alt="Weekly Auto-Sync" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-15803D?style=flat-square" alt="MIT License" /></a>
</p>

<p>
  <a href="https://github.com/Aydrz/ForDoc/releases/latest"><img src="https://img.shields.io/badge/Download-Releases_%26_Skill_ZIPs-1B365D?style=for-the-badge&logo=github&logoColor=FFFFFF" alt="Download ForDoc Skill ZIPs" /></a>
  &nbsp;
  <a href="https://github.com/Aydrz/ForDoc/releases/download/v1.2.0/fordoc-promo.mp4"><img src="https://img.shields.io/badge/Watch-Promo_Video_(20s)-B83227?style=for-the-badge" alt="Watch ForDoc Promo Video" /></a>
</p>

<p>
  <a href="#promo-preview">Preview</a> &middot;
  <a href="#why-fordoc">Why ForDoc</a> &middot;
  <a href="#category-intake-gate">Intake Gate</a> &middot;
  <a href="#python-ooxml-toolkit">OOXML Toolkit</a> &middot;
  <a href="#presets-and-examples">Presets</a> &middot;
  <a href="#five-tier-qa-verification">5-Tier QA</a> &middot;
  <a href="#bundled-skill-suite-and-auto-update">6-Skill Suite</a> &middot;
  <a href="#installation">Install</a>
</p>

</div>

Instead of letting AI agents guess margins, invent citations, or write fragile `.docx` scripts, ForDoc separates academic and office tracks at intake, runs every draft through its mandatory 3-skill prose gate (`humanizer`, `antislop-copywriting`, and `stop-slop`), compiles native WordprocessingML with modular A4/F4 presets, and audits each file with Python Standard Library tools only (no `pip install`).

## Promo preview

<p align="center">
  <a href="https://github.com/Aydrz/ForDoc/releases/download/v1.2.0/fordoc-promo.mp4">
    <img src="docs/media/fordoc-preview.gif" alt="ForDoc v0.2.0 20-second promo video preview" width="100%" />
  </a>
</p>

<p align="center">
  <sub>20-second animated preview (800x450 GIF, 0.98 MB). Click to watch or download the 1080p HD MP4 with audio (2.02 MB): <a href="https://github.com/Aydrz/ForDoc/releases/download/v1.2.0/fordoc-promo.mp4">Direct HD MP4</a> | <a href="docs/media/fordoc-promo.mp4">Repository MP4</a> | <a href="https://github.com/Aydrz/ForDoc/releases/latest">Release v1.2.0 Assets</a>.</sub>
</p>

## Why ForDoc

- **Mandatory 3-skill prose gate:** Drafts pass through `humanizer` (natural Indonesian and English phrasing), `antislop-copywriting` (buzzword and hype removal), and `stop-slop` (active voice, no filler adverbs, `>= 35/50` rubric) before `.docx` compilation.
- **Native OOXML layouts:** Writes real WordprocessingML (`Heading1..3`, `nextPage` section breaks, uniform bottom-center `footer_center` pagination or `<w:titlePg/>` split/hidden first-page numbering, right-aligned academic preface signatures, `blockquote` long quotes, `abstract` + keywords blocks, native OOXML footnotes via `[^...]` -> `word/footnotes.xml` with optional per-chapter `eachSect` restart, native `{ TOC }` / `{ LOT }` / `{ LOF }` and `PAGE` fields, classified bibliographies, `<w:tblHeader/>`, `<w:cantSplit/>`, and `<w:updateFields w:val="true"/>`).
- **Separate academic and office tracks:** Assignments (`Tugas`) and official letters (`Surat`, `Nota Dinas`, `BAST`) stay clean without unwanted covers or `BAB I-III` chapters.
- **Zero external Python dependencies:** Every script under `skills/ForDoc/scripts/` runs on Python 3.9+ (Windows, macOS, Linux, CI) without `python-docx` or `lxml`.
- **Zero-account free academic research:** Verifies DOIs, bibliographies, and scholarly metadata live against OpenAlex and Crossref via bundled `naskah-id/scripts/openalex.py`, and pairs cleanly with free IDE literature plugins (such as Antigravity's `Scientific Literature` for arXiv, Europe PMC, PubMed, full-text PDFs, and citation checking) without needing paid search subscriptions.
- **No fabricated citations (`SOURCE_LOCK`):** Invented authors, DOIs, letter numbers, or metrics are blocked; missing details are marked with `[DIISI PENGGUNA: ...]`.

## Category intake gate

When a request omits either the category or the concrete document type, an agent running ForDoc pauses and asks once across two tracks:

| Track | Document group | Supported types | Default preset | Key structural behavior |
| :--- | :--- | :--- | :--- | :--- |
| Academic (`Kuliah`) | Assignments (`Tugas`) | Essay, analysis, resume, review, case study, exam answers | `akademik-id` | Flat layout with identity header; no forced cover, TOC, or chapters unless requested. |
| Academic (`Kuliah`) | Papers (`Makalah`) | Course papers, seminar papers | `akademik-id` | Unnumbered cover, `lowerRoman` front matter (right-aligned preface signature, 1.5 TOC), uniform bottom-center (`footer_center`) chapter pagination, A-Z bibliography. |
| Academic (`Kuliah`) | Journal articles (`Artikel Ilmiah`) | Research articles, conceptual journal papers | `artikel-jurnal-id` | Flat article layout (A4 `3-3-3-3 cm`, `1.5x` spacing), title (5-15 words), author without academic degrees, 1-spacing `abstract` + 3-5 keywords, bibliography. |
| Academic (`Kuliah`) | Academic reports (`Laporan`) | Lab reports, internship/PKL reports, proposals, theses, dissertations, monographs | `akademik-id` / `pascasarjana-b5-id` / `internasional-apa-ieee` | Multi-chapter OOXML structure (`A4`/`B5`/`F4`/`Letter`/`MONOGRAF`), sequential `Tabel`/`Gambar` captions, native LOT/LOF, `blockquote`, native `[^footnote]` (`eachSect` restart), `Courier New 11 pt` code blocks. |
| Office (`Kantor`) | Letters and memos (`Surat`) | Official letters (`Surat Resmi`), `Nota Dinas`, assignment letters, invitations | `kantor-dinas-id` / `kantor-f4-dinas` | Double-rule letterhead (`kop surat`), aligned `Nomor/Lampiran/Perihal` block, recipient block, right-aligned signature. |
| Office (`Kantor`) | Minutes and handover (`Administrasi`) | Handover minutes (`BAST`), meeting minutes (`Notulen`), internal memos, SPPD | `kantor-dinas-id` / `kantor-f4-dinas` | Party and item tables plus side-by-side 2-column signature blocks (`Pihak Pertama` and `Pihak Kedua`). |
| Office (`Kantor`) | Work documents (`Laporan Kerja`) | Progress reports, project proposals, SOPs, terms of reference (`KAK/TOR`) | `kantor-dinas-id` | Clean executive layout, bordered progress tables, formal approval block. |

## Python OOXML toolkit

All five tools live in `skills/ForDoc/scripts/` and share `ooxml_core.py` (Python Standard Library only):

| Script | Purpose | Capabilities |
| :--- | :--- | :--- |
| `scripts/build_docx.py` | Native `.docx` builder | Compiles JSON specs and presets into Word-ready `.docx` with inline `*italic*`, `**bold**`, `` `code` ``, `[^footnote]` (`word/footnotes.xml`), `blockquote`, `abstract`, PNG/JPEG figures, letterheads, tables, code blocks, and 1- or 2-column signatures. |
| `scripts/inspect_docx.py` | Template style extractor | Reads an existing `.docx` template from a campus or office and exports paper size, margins (cm), font family/size, line spacing, indents, and `w:titlePg` rules to a reusable JSON preset. |
| `scripts/md_to_spec.py` | Markdown-to-DOCX converter | Converts Markdown (YAML frontmatter, `# BAB`, `##`, pipe tables, fenced code, images, lists, `# DAFTAR PUSTAKA`) into `spec.json` and optionally builds `.docx` in one step. |
| `scripts/audit_docx.py` | 5-tier OOXML auditor | Runs checks across all 5 QA tiers and outputs a readable or `--json` report (`Exit Code 0` on pass, `1` on critical defects). |
| `scripts/repair_docx.py` | Non-destructive repairer | Removes empty-paragraph spam, normalizes paper/margins/fonts/spacing to any preset, cleans em/en-dashes, and enables `<w:updateFields/>` without overwriting the source file. |

### Quick CLI commands

```bash
# 1. Build a native .docx from a JSON spec and preset
python skills/ForDoc/scripts/build_docx.py --spec examples/02-makalah-akademik.json --output makalah.docx --preset akademik-id

# 2. Extract a reusable preset from a campus or office .docx template
python skills/ForDoc/scripts/inspect_docx.py template-resmi.docx --export-preset skills/ForDoc/presets/custom.json --category kuliah

# 3. Convert Markdown straight to spec.json and native .docx
python skills/ForDoc/scripts/md_to_spec.py draft.md --output spec.json --build-docx hasil.docx --preset akademik-id

# 4. Run the 5-tier QA audit (add --json for CI parsing)
python skills/ForDoc/scripts/audit_docx.py makalah.docx --preset akademik-id --doc-type makalah

# 5. Repair an existing .docx without overwriting the original
python skills/ForDoc/scripts/repair_docx.py messy.docx --output messy-repaired.docx --preset kantor-f4-dinas

# 6. Run the automated test suite (17 unittest cases incl. 6-skill bundle integrity)
python -m unittest discover -s tests -v
```

## Presets and examples

### Built-in presets (`skills/ForDoc/presets/`)

| Preset ID | Paper | Margins (T-B-L-R) | Body font and spacing | Pagination and style |
| :--- | :--- | :--- | :--- | :--- |
| `akademik-id` | A4 (`21.0 x 29.7 cm`) | `4 - 3 - 4 - 3 cm` | Times New Roman `12 pt`, `2.0x` (`1.5x` TOC) | `lowerRoman` front matter, uniform bottom-center (`footer_center`) pagination, right-aligned preface signature, `1.27 cm` indent, APA |
| `artikel-jurnal-id` | A4 (`21.0 x 29.7 cm`) | `3 - 3 - 3 - 3 cm` | Times New Roman `12 pt`, `1.5x` (`1.0x` abstract) | Flat journal article layout, `footer_center` pagination, 1-spacing `abstract` + 3-5 keywords, APA / footnote support |
| `pascasarjana-b5-id` | B5 (`17.6 x 25.0 cm`) | `2.5 cm` all sides | Times New Roman `11 pt`, `1.5x` (`10 pt` footnotes) | Postgraduate B5 layout, hidden chapter-first-page number (`titlePg`), `header_right` continuation, per-chapter `eachSect` footnote restart, classified bibliography |
| `kantor-dinas-id` | A4 (`21.0 x 29.7 cm`) | `2.5 - 2.5 - 3.0 - 2.5 cm` | Arial `11 pt`, `1.15x` | Flush-left office paragraphs, double-rule letterhead, 1/2-col signatures |
| `kantor-f4-dinas` | F4 / Folio (`21.5 x 33.0 cm`) | `2.5 - 2.5 - 3.0 - 2.5 cm` | Arial `11 pt`, `1.15x` | Indonesian government F4/Folio official letter, Nota Dinas, and BAST format |
| `internasional-apa-ieee` | A4 (`21.0 x 29.7 cm`) | `2.54 cm` all sides | Times New Roman `12 pt`, `2.0x` | 1-inch margins, APA 7th or IEEE `[1]` numeric citation workflows (supports `A4`, `B5`, `F4`, `Letter`, `MONOGRAF`) |

### Ready-to-run examples (`examples/`)

| Example spec | Category | Preset | Covers |
| :--- | :--- | :--- | :--- |
| [`examples/01-tugas-kuliah.json`](examples/01-tugas-kuliah.json) | Academic (`tugas`) | `akademik-id` | Flat coursework layout, identity `kv_table`, inline formatting, SQL code listing |
| [`examples/02-makalah-akademik.json`](examples/02-makalah-akademik.json) | Academic (`makalah`) | `akademik-id` | Cover, `lowerRoman` Kata Pengantar (right-aligned signature) and native TOC, BAB I-III `footer_center` pagination, table, APA bibliography |
| [`examples/03-nota-dinas-kantor.json`](examples/03-nota-dinas-kantor.json) | Office (`kantor`) | `kantor-f4-dinas` | F4 Folio paper, double-rule letterhead, Nota Dinas metadata grid, single signature |
| [`examples/04-bast-kantor.json`](examples/04-bast-kantor.json) | Office (`kantor`) | `kantor-dinas-id` | Handover minutes (`BAST`), asset table with header repeat, parallel 2-column signatures |
| [`examples/05-artikel-jurnal-id.json`](examples/05-artikel-jurnal-id.json) | Academic (`artikel`) | `artikel-jurnal-id` | Indonesian journal article with 1-spacing `abstract` + keywords, `blockquote`, native `[^footnote]`, APA bibliography |
| [`examples/06-makalah-pascasarjana-b5-footnote.json`](examples/06-makalah-pascasarjana-b5-footnote.json) | Academic (`makalah`) | `pascasarjana-b5-id` | B5 postgraduate paper with native TOC + LOT, per-chapter restarted footnotes, transliteration, `blockquote`, and classified `DAFTAR KEPUSTAKAAN` |

## Five-tier QA verification

Run `scripts/audit_docx.py` on any built or repaired document:

| Tier | Scope | Checked rules |
| :--- | :--- | :--- |
| Tier 1: Structural | OOXML integrity | Valid ZIP and well-formed XML, semantic `Heading1..3`, preset-matched pagination (`footer_center`, `<w:titlePg/>`, or hidden first-page number), `footnotePr/numRestart`, native `TOC`/`LOT`/`LOF` and `PAGE` fields, no manual dotted TOC lines, no consecutive empty paragraphs, consistent subheading numbering (`1.1` vs `A.`). |
| Tier 2: Format | Preset fidelity | Paper size (`A4`/`B5`/`F4`/`Letter`/`MONOGRAF`), exact margins (`+/- 35 twips`), dominant font and size, line spacing, `Tabel` captions above tables, `Gambar` captions below figures, sequential caption numbering, PUEBI warning on trailing periods in headings/captions, and explicit `Tabel X`/`Gambar X` float reference checks. |
| Tier 3: Content | Prose and hygiene | Word count check, inventory of `[DIISI PENGGUNA: ...]` / `[DATA CONTOH]` placeholders, zero em-dash (`U+2014`) or en-dash (`U+2013`), AI cliche detection, vague academic phrase warnings (*"dan lain-lain"*, *"dan sebagainya"*), PUEBI space-before-punctuation checks, academic first-person subjectivity warnings (`saya`/`kami`), and obsolete footnote marker warnings (`op. cit.`/`loc. cit.`). |
| Tier 4: Source | `SOURCE_LOCK` | Confirms APA `(Author, 2024)`, narrative citation syntax (warns on `Menurut (Author, 2024)`), IEEE `[1]`, and native OOXML footnotes (`word/footnotes.xml`) match `Daftar Pustaka` / `Daftar Kepustakaan` (including grouped sections and `---------.` repeat-author dashes), checks A-Z ordering ignoring Arabic `al-`, blocks duplicate DOI/arXiv/title entries and placeholder IDs (`10.xxxx/`), flags uncited bibliography entries, and flags academic titles in bibliography and footnote author names. |
| Tier 5: Visual | Layout inspection | Converts `.docx` to PDF via headless LibreOffice (`soffice`) when `--render-dir` is passed; reports `VISUAL_QA = NOT_AVAILABLE` if LibreOffice is absent. |

## Bundled skill suite and auto-update

Running `npx skills add Aydrz/ForDoc` installs **6 MIT-licensed skills** together as a lean, non-redundant pipeline covering live OpenAlex/Crossref citation verification, EYD V / KBBI fact-preserving diff checks, anti-slop prose polishing, and native `.docx` OOXML compilation + 5-tier QA:

| Bundled skill | Pipeline stage & role | Upstream repository and author | License |
| :--- | :--- | :--- | :---: |
| `ForDoc` | Intake gate, 6 presets (`A4`/`B5`/`F4`/`Letter`/`MONOGRAF`), `SOURCE_LOCK`, native `.docx` builder/repairer & 5-tier OOXML QA | [Aydrz/ForDoc](https://github.com/Aydrz/ForDoc) (Aydrz) | MIT |
| `naskah-id` | Indonesian EYD V / KBBI proofreader + stdlib `scripts/periksa.py` (`--banding` fact-preservation diff on `.md`/`.txt`/`.docx`) + `scripts/openalex.py` (live OpenAlex/Crossref DOI verifier & APA/IEEE/BibTeX generator) | [nothinx/naskah-id](https://github.com/nothinx/naskah-id) (nothinx; MIT core only, excluding CC BY-SA corpus) | MIT |
| `humanizer` | Prose Gate Layer 1: removes structural AI tells into natural Indonesian or English | [blader/humanizer](https://github.com/blader/humanizer) (Siqi Chen) | MIT |
| `antislop` | Prose Gate Core: Anti-Slop mechanism and Delivery Gate required by `antislop-copywriting` | [miqdadbadjuber/anti-slop](https://github.com/miqdadbadjuber/anti-slop) (Miqdad Badjuber) | MIT |
| `antislop-copywriting` | Prose Gate Layer 2: strips buzzwords, significance inflation, and fabricated claims | [miqdadbadjuber/anti-slop](https://github.com/miqdadbadjuber/anti-slop) (Miqdad Badjuber) | MIT |
| `stop-slop` | Prose Gate Layer 3: active voice, concrete specificity, rhythm, and 50-point prose rubric (`>= 35/50`) | [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) (Hardik Pandya) | MIT |

[`.github/workflows/sync-companion-skills.yml`](.github/workflows/sync-companion-skills.yml) automatically syncs all **5 upstream companion skills** from their **4 MIT repositories** every Monday (and on manual `workflow_dispatch`), preserves each upstream `LICENSE`, excludes the CC BY-SA corpus, and runs the full 17-test verification suite before committing.

## Installation

### Option 1: Install the 6-skill suite via `skills` CLI

```bash
npx skills add Aydrz/ForDoc
```

### Option 2: Download the Release ZIP

Download `ForDoc-v0.2.0-Skill.zip` or `ForDoc-v0.2.0-Full-Suite.zip` (all 6 MIT skills + examples + tests) from [GitHub Releases (`v1.2.0`)](https://github.com/Aydrz/ForDoc/releases/latest) and extract into your assistant's skills directory.

### Option 3: Copy manually from source

Copy all six folders under `skills/` (`ForDoc`, `naskah-id`, `humanizer`, `antislop`, `antislop-copywriting`, `stop-slop`) into your assistant's skills directory:

- **Antigravity (Global):** `%USERPROFILE%\.gemini\config\skills\`
- **Project Workspace (`.agents`):** `<project-root>\.agents\skills\`
- **Claude Code / Cursor / Windsurf:** `<project-root>\.claude\skills\`

### Example prompts

- *"Use ForDoc to prepare a formal report on network asset management."* (Triggers the Academic vs. Office Category Intake Gate.)
- *"Use ForDoc to write an academic paper (`Makalah`) on Zero Trust networking with `akademik-id`, native TOC, and run `audit_docx.py`."*
- *"Use ForDoc to draft an office Handover Minute (`BAST`) on F4 paper with a double-rule letterhead and 2-column signatures."*
- *"Extract a reusable ForDoc preset from `campus-template.docx` with `inspect_docx.py`, then repair `draft.docx` without overwriting the original."*

## Repository layout

```text
ForDoc/
├── README.md
├── LICENSE
├── .gitignore
├── brand/
│   ├── BRAND.md                        # Colophon Rule v0.1 brand & usage guidelines
│   ├── svg/                            # Vector light/dark lockups & symbols
│   └── png/                            # High-DPI raster exports
├── docs/media/
│   ├── fordoc-preview.gif              # Animated README preview
│   └── fordoc-promo.mp4                # 1080p 30fps promo video with audio
├── examples/
│   ├── 01-tugas-kuliah.json
│   ├── 02-makalah-akademik.json
│   ├── 03-nota-dinas-kantor.json
│   ├── 04-bast-kantor.json
│   ├── 05-artikel-jurnal-id.json
│   └── 06-makalah-pascasarjana-b5-footnote.json
├── .github/workflows/
│   ├── publish-package.yml             # GitHub Packages publisher (@aydrz/fordoc)
│   └── sync-companion-skills.yml       # Weekly auto-sync for bundled MIT companion skills
├── tests/
│   └── test_fordoc_engine.py           # 17 stdlib unittest cases (incl. 6-skill bundle QA)
└── skills/
    ├── ForDoc/
    │   ├── SKILL.md
    │   ├── presets/                    # akademik-id, artikel-jurnal-id, pascasarjana-b5-id, kantor-dinas-id, kantor-f4-dinas, internasional-apa-ieee
    │   ├── references/                 # indonesian-academic-writing-rules.md, category-blueprints.md, qa-rubric-and-ooxml.md
    │   └── scripts/                    # ooxml_core, build_docx, inspect_docx, md_to_spec, audit_docx, repair_docx
    ├── naskah-id/                      # MIT upstream (nothinx/naskah-id, pure MIT core)
    ├── humanizer/                      # MIT upstream (blader/humanizer)
    ├── antislop/                       # MIT upstream (miqdadbadjuber/anti-slop)
    ├── antislop-copywriting/           # MIT upstream (miqdadbadjuber/anti-slop)
    └── stop-slop/                      # MIT upstream (hardikpandya/stop-slop)
```

## Customizing for your university or organization

ForDoc ships with no personal data, university names, or institutional logos. To match your local style guide:

1. Run `python skills/ForDoc/scripts/inspect_docx.py your-template.docx --export-preset local-preset.json`, or copy any JSON inside `skills/ForDoc/presets/`.
2. Pass `--preset path/to/local-preset.json` (or save it as `local-*.json` in your local `presets/` folder). Official guidelines you supply always override built-in presets.

## Credits and third-party attribution

Each bundled MIT companion skill keeps its original copyright notice and `LICENSE` file inside `skills/<name>/`:

- **Humanizer** by **Siqi Chen (`blader`)**: [blader/humanizer](https://github.com/blader/humanizer) (MIT License, Copyright (c) 2025 Siqi Chen).
- **Anti-Slop (`antislop` and `antislop-copywriting`)** by **Miqdad Badjuber**: [miqdadbadjuber/anti-slop](https://github.com/miqdadbadjuber/anti-slop) (MIT License, Copyright (c) 2026 Miqdad Badjuber).
- **Stop Slop (`stop-slop`)** by **Hardik Pandya**: [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) (MIT License, Copyright (c) 2025 Hardik Pandya).
- **Naskah-ID (`naskah-id`)** by **nothinx**: [nothinx/naskah-id](https://github.com/nothinx/naskah-id) (MIT License, Copyright (c) 2026 nothinx; only MIT-licensed core, references, and stdlib scripts are bundled, excluding the CC BY-SA 4.0 corpus).

## Brand identity and license

- **Visual identity:** *Colophon Rule* v0.1 vector mark and lockups in [`brand/BRAND.md`](brand/BRAND.md).
- **License:** ForDoc uses the **MIT License** ([LICENSE](LICENSE)); bundled companion skills remain under their respective upstream **MIT Licenses**.
