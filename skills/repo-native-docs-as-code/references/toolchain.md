# Toolchain Reference

## Recommended Stack

| Need | Preferred Tool | Why |
|---|---|---|
| Canonical prose | Markdown | GitHub-native, editor-neutral, easy to diff |
| Built-in GitHub diagrams | Mermaid | Works in GitHub Markdown without custom rendering |
| Polished architecture diagrams | D2 | Text source, good layout, exports SVG/PNG/PDF |
| Long-lived architecture model | Structurizr DSL / C4 | Model-driven architecture views |
| Documentation site | MkDocs Material | Markdown-first, mature, fast to set up |
| Slides | Marp or Slidev | Markdown-based presentations |
| PDF reports | Typst | Modern PDF-first authoring |
| Style checks | Vale | Prose linting |
| Markdown checks | markdownlint | Markdown structure and style |
| Link checks | lychee | Fast link checker |
| Reproducible cloud/local environment | Dev Container / Codespaces | Same toolchain across editors |
| Local tool version management | mise | Pins Node and optional CLI versions |

## Editor-Agnostic Rules

- Do not require Zed, Cursor, VS Code, or a plugin to understand the source.
- Prefer GitHub-rendered Mermaid for diagrams that must preview everywhere.
- Put optional renderers behind scripts that degrade gracefully.
- Use `package.json` scripts as the public command surface.
- Keep implementation scripts in `tools/`.
- Use Dev Container or mise for automatic tool setup instead of editor-specific installers.
- Avoid generated-only documents; keep source as the source of truth.

## When to Use Mermaid

Use Mermaid for:

- flowcharts
- sequence diagrams
- state diagrams
- class-like relationship sketches
- decision trees

Mermaid is the default for portability.

## When to Use D2

Use D2 for:

- architecture maps
- system boundaries
- layered diagrams
- comparison diagrams
- polished diagrams intended for slides or documents

D2 is optional unless the repo has the CLI installed.

## When to Add Scripts

Add `tools/render-docs.mjs` when diagrams or exports need repeatable generation.

Add `tools/check-docs.mjs` and `tools/check-links.mjs` when the repo should validate:

- Markdown files exist
- diagram sources exist
- required links or relative paths are valid
- optional tools are installed

Scripts should print clear next steps instead of failing cryptically when optional tools are absent.

## References

- GitHub Mermaid diagrams: https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams
- Mermaid: https://github.com/mermaid-js/mermaid
- D2: https://github.com/terrastruct/d2
- MkDocs Material: https://github.com/squidfunk/mkdocs-material
- Marp CLI: https://github.com/marp-team/marp-cli
- Slidev: https://github.com/slidevjs/slidev
- Typst: https://github.com/typst/typst
- Vale: https://github.com/vale-cli/vale
- lychee: https://github.com/lycheeverse/lychee
