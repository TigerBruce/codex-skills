---
name: repo-native-docs-as-code
description: Build editor-agnostic docs-as-code systems and documents using Markdown, Mermaid/D2 diagram sources, ADRs, lightweight render/check scripts, and GitHub-friendly structure. Use when the user wants elegant long-lived documentation, architecture docs, technical comparison docs, video explainers, repo-native documentation workflows, or documentation that should work equally well in Zed, Cursor, VS Code, GitHub, and browsers.
---

# Repo-Native Docs as Code

## Core Rule

Treat documentation as a small repo-native application: source files, diagrams, render scripts, checks, and repeatable outputs. Do not depend on editor plugins. Prefer formats that GitHub can preview and command-line tools can build.

## Default Structure

```text
README.md
CONTRIBUTING.md
package.json
.editorconfig
.markdownlint-cli2.jsonc
mise.toml
.devcontainer/
  devcontainer.json
.github/
  workflows/
    docs.yml
docs/
  index.md
  topic.md
  editor-compatibility.md
  diagrams/
    topic-overview.mmd
    topic-system.d2
  adr/
    0001-docs-as-code.md
tools/
  check-docs.mjs
  check-links.mjs
  render-docs.mjs
  check-docs.cmd
  render-docs.cmd
```

Use Markdown for the canonical document. Use Mermaid for GitHub-native diagrams. Use D2 for polished architecture diagrams when a local CLI is available.

## Workflow

1. Define the document job:
   - Explain a system, compare options, record a decision, or prepare a video walkthrough.
   - Pick the canonical target: Markdown, docs site, slides, or PDF.

2. Choose source formats:
   - Markdown for prose.
   - Mermaid for flowcharts, sequence diagrams, state diagrams, and decision trees.
   - D2 for polished system architecture and comparison diagrams.
   - ADR Markdown for durable decisions.
   - Node scripts and `npm run` commands for cross-platform checks and rendering.
   - Dev Container, GitHub Actions, and optional mise configuration for open-source reproducibility.

3. Write as a runnable documentation unit:
   - Keep source diagrams in `docs/diagrams/`.
   - Embed Mermaid directly when GitHub preview is enough.
   - Add scripts that render or validate without assuming a specific editor.
   - Prefer `package.json` scripts as the public command surface.
   - Keep generated outputs separate from source when possible.

4. Validate:
   - Check Markdown image/diagram references.
   - Check links when possible.
   - Check required scripts are documented.
   - Avoid hidden editor-specific dependencies.

## Document Pattern

Use this section rhythm:

~~~md
# Title

> Goal.

## 1. Executive Map

```mermaid
flowchart LR
```

Conclusions:

- **Decision**: reason.
- **Tradeoff**: reason.

## 2. Details

Tables, commands, protocols, formulas, references.
~~~

## Application Boundary

This skill is not a GUI app. It becomes application-like when it creates a repo folder with:

- source docs
- diagram sources
- render scripts
- check scripts
- `package.json` scripts for open-source and cross-platform use
- Dev Container and CI configuration
- optional Windows `.cmd` wrappers that call Node scripts
- optional generated outputs

That bundle can be run from npm, opened in any editor, previewed on GitHub, used in Codespaces, and validated in CI.

## References

Read `references/toolchain.md` when choosing tools or explaining why this workflow is editor-agnostic.
