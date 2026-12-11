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
    <img src="https://img.shields.io/badge/Download-ForDoc%20v1.0.0%20Skill%20ZIP-1e6bf1?style=for-the-badge" alt="Download ForDoc v1.0.0 Skill ZIP" />
  </a>
  &nbsp;
  <a href="docs/media/fordoc-promo.mp4">
    <img src="https://img.shields.io/badge/Watch-Promo%20Video%20(25s)-141619?style=for-the-badge" alt="Watch ForDoc Promo Video" />
  </a>
</p>

**ForDoc** is an open-source agent skill for producing native formal and academic documents (`.docx` and `.pdf`) alongside coursework coding and PRD execution workflows.

It is built to be universal and configurable for students, researchers, and professionals at any university or organization. It ships with no personal data, no institutional logos or templates, strict zero-fabrication rules, and a 5-tier QA checklist.

## Promo Video

<p align="center">
  <a href="https://github.com/Aydrz/ForDoc/releases/download/v1.0.0/fordoc-promo.mp4">
    <img src="docs/media/fordoc-preview.gif" alt="ForDoc 25-Second Promo Video Preview" width="100%" />
  </a>
</p>

<p align="center">
  <sub>Auto-playing animated preview. Click the preview to watch or download the full 1080p HD MP4 with audio (<a href="https://github.com/Aydrz/ForDoc/releases/download/v1.0.0/fordoc-promo.mp4">Direct HD MP4</a> | <a href="docs/media/fordoc-promo.mp4">Repository MP4</a>).</sub>
</p>

## Capabilities

- **Native `.docx` and `.pdf` document generation:** Handles papers, proposals, lab reports, internship reports, theses, essays, case studies, and official institutional memos using real Word XML structures (native Heading styles, section breaks, `w:titlePg`, native TOC, automatic captions, and hanging indents).
- **Configurable formatting defaults:** Starts with a common Indonesian academic preset (`A4`, `4-4-3-3 cm` margins, Times New Roman `12 pt`, double-spaced body, `1.5` spacing for tables of contents, single-spaced Courier New `11 pt` code listings), while always deferring to any official institutional guide or rubric you provide.
- **Coursework PRD and execution workflow:** Drafts a concise 7-section `PRD.md` before large coding tasks, implements changes milestone by milestone without `TODO` stubs, and verifies every acceptance criterion against real runs.
- **Strict anti-fabrication (`SOURCE_LOCK`):** Forbids invented citations, DOIs, journal references, statistics, advisor names, letter numbers, or test results. Missing values are marked explicitly with placeholders (`[DIISI PENGGUNA: ...]`).
- **5-tier QA audit:** Checks structure (OOXML, `w:titlePg`, TOC), formatting, content accuracy, source consistency between in-text citations and bibliography, and rendered visual layout.

## Repository layout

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
│       └── fordoc-promo.mp4
└── skills/
    └── ForDoc/
        ├── SKILL.md
        └── references/
            ├── document-types-and-qa.md
            ├── domain-protocols.md
            └── prd-template.md
```

## Installation

### Option 1: Download the release ZIP

Download `ForDoc-v1.0.0-Skill.zip` from the [latest release](https://github.com/Aydrz/ForDoc/releases/latest) and extract the `ForDoc/` folder directly into your assistant's skills directory.

### Option 2: Install via `skills` CLI

```bash
npx skills add Aydrz/ForDoc
```

### Option 3: Copy manually from source

Copy `skills/ForDoc` to the skills directory of your AI coding assistant:

- **Antigravity (Global):** `%USERPROFILE%\.gemini\config\skills\ForDoc`
- **Project workspace (`.agents`):** `<project-root>\.agents\skills\ForDoc`
- **Claude Code / Cursor / Windsurf:** `<project-root>\.claude\skills\ForDoc` or point your workspace rules to `skills/ForDoc/SKILL.md`

## Example prompts

Mention `ForDoc` or describe the document or assignment you are working on:

- *"Use ForDoc to write a `.docx` paper on microservices architecture with 4-4-3-3 cm margins and a native Word table of contents."*
- *"Use ForDoc to draft a 7-section PRD for a web-based inventory management coursework app, then build it milestone by milestone."*
- *"Audit `report.docx` with ForDoc's 5-tier QA and fix chapter-opening page numbers (bottom center) versus continuation pages (top right)."*

## Customizing for your university or organization

ForDoc intentionally includes no university names, faculty lists, or logos. To match your local guidelines:

1. Attach your official style guide or specify your rules (margins, cover logo dimensions, APA or IEEE citation format, chapter layout) in your prompt.
2. User-provided official guidelines always take priority over ForDoc's default preset.

## License

Released under the **MIT License**. See [LICENSE](LICENSE).
