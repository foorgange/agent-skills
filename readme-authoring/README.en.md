<h1 align="center">readme-authoring</h1>

<p align="center">A fact-first README beautification, refactoring, and audit Skill for cleaner, more professional repository homepages.</p>

<p align="center">
  <a href="README.md">简体中文</a> | <a href="README.en.md">English</a>
</p>

<p align="center">
  <img src="assets/logo.png" width="192" height="192" alt="readme-authoring logo">
</p>

<p align="center">
  <a href="https://github.com/foorgange/readme-authoring/releases/tag/v1.3.5"><img src="https://img.shields.io/badge/version-v1.3.5-2563eb?style=flat-square&labelColor=555" alt="Version: v1.3.5"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-22c55e?style=flat-square&labelColor=555" alt="License: MIT"></a>
  <a href="https://github.com/foorgange/readme-authoring/stargazers"><img src="https://img.shields.io/github/stars/foorgange/readme-authoring?style=flat-square&labelColor=555&color=181717" alt="GitHub Stars"></a>
  <a href="https://github.com/foorgange/readme-authoring/issues"><img src="https://img.shields.io/github/issues/foorgange/readme-authoring?style=flat-square&labelColor=555&color=16a34a" alt="Open Issues"></a>
</p>

<p align="center"><sub>This README was generated with the readme-authoring skill as a working example.</sub></p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#audit">Audit</a> ·
  <a href="#presets">Optional modules</a> ·
  <a href="#changelog">Changelog</a>
</p>

---

## Introduction

`readme-authoring` is a fact-first `SKILL.md` for writing, beautifying, refactoring, and auditing GitHub README files. It verifies versions, licenses, dependencies, commands, and repository constraints before organizing titles, summaries, badges, images, multilingual navigation, and changelogs.

It is not a template generator. It is a README maintenance and quality layer that uses the user's language, complements existing Agent workflows, and handles unanticipated requests without imposing structure, modules, or style.

## Core features

| Capability | What it does |
|---|---|
| **Fact-first** | Records sources for key claims and resolves conflicts across metadata, CI, tests, and docs |
| **Structural refactoring** | Uses minimal, standard, and rich tiers to remove repetition and empty copy |
| **Open orchestration** | Complements existing Agents and handles unanticipated requests without forcing a template |
| **Bilingual and assets** | Native-name language switching, local images, alt text, sizing, and dark-theme contrast |
| **Conditional modules** | Sponsors, FAQ, Star History, screenshots, and visual assets only when requested |
| **Audit and scoring** | Evidence ledger, hard gates, 0/1/2/N/A soft scoring, and read-only mechanical audit |
| **Engineering loop** | Bilingual consistency, CI, behavior evals, trigger evals, and releases |

## Input and output examples

| User request | What the skill reads | Output change |
|---|---|---|
| “This homepage is cluttered. Trim it down.” | README, metadata, license, and test constraints | Merges duplicate sections while keeping install, configuration, and license |
| “Add Chinese and English with a language switcher.” | Current language, file structure, links, and anchors | Creates an English README and a native-name switcher |
| “Review the README without changing files.” | README claims, repository evidence, and command output | Produces a claim-evidence drift table and repair suggestions |

<a id="workflow"></a>

## Workflow

1. **Inventory facts**: Verify versions, licenses, commands, constraints, and claim sources.
2. **Clarify ambiguity**: Ask only about decisions that change the result, with recommended defaults.
3. **Choose a structure**: Select a minimal, standard, or rich tier for the project type.
4. **Draft and handle assets**: Use templates and presets for images and conditional modules.
5. **Review and deliver**: Check links, fences, bilingual structure, privacy, and rendering.

## Open orchestration

> [!NOTE]
> Templates and presets are aids, not a whitelist. Unanticipated requests are accepted without forcing the default structure.

- When another Agent already handles the README, this skill adds facts, review, validation, and gap filling.
- Only facts, privacy, user intent, and executability are non-negotiable; headings, modules, and style remain flexible.

<a id="audit"></a>

## Audit and scoring

The skill separates **hard gates** from **soft scoring**. Hard gates protect facts, privacy, links, commands, and image integrity. Soft scoring diagnoses positioning, reader path, evidence, structure, maintenance status, and language consistency. Scores do not reject unanticipated requests.

```bash
python scripts/audit_readme.py README.md --json
```

See the [audit scorecard](references/audit-scorecard.md) and [before/after examples](references/before-after-examples.md). Repository-level optimization can also use the [metadata guide](references/repository-metadata.md) for Description, Topics, Homepage, and social preview suggestions.

<a id="install"></a>

## Install

For Claude Code, clone the repository into the user-level skills directory:

```bash
git clone https://github.com/foorgange/readme-authoring.git ~/.claude/skills/readme-authoring
```

| Harness | Skills directory |
|---|---|
| Generic Agents directory | `~/.agents/skills/` |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| Gemini | `~/.gemini/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| ZCode | `~/.zcode/skills/` |

Paths may vary by harness version. Check the official documentation, then restart the harness or wait for its skill scanner.

<a id="usage"></a>

## Usage

The skill triggers automatically for requests such as:

- “Write a README for this project.”
- “This repository homepage is cluttered. Trim it down.”
- “Add Chinese and English versions with a language switcher.”
- “Review the README without changing files.”
- “Add README validation to the existing Agent workflow.”

If your harness supports slash commands, invoke it explicitly:

```text
/readme-authoring Rewrite the README for this project
```

Otherwise, say “Use readme-authoring to rewrite this repository's README.” See [SKILL.md](SKILL.md) for the complete rules.

<a id="presets"></a>

## Optional modules

[references/presets.md](references/presets.md) contains conditional module and image patterns. Display modules stay off by default; policy links appear only when their files exist.

| Module | Trigger | Default treatment |
|---|---|---|
| Logo / visual assets | User provides assets or requests a UI showcase | Local paths, fixed dimensions, 0–2 image budget, reduced-size review |
| Sponsors | User provides real sponsors | Local logos, table layout, collapsed when the list is long |
| FAQ | User asks for common questions | One collapsed block per question |
| Star History | User asks for a richer page | Third-party SVG chart for the current repository |
| Screenshots / demo | User provides screenshots or demo media | Dedicated directory, normalized widths, constrained size |
| Roadmap / benchmarks | User asks for them | Status table or reproducible data without unconfirmed promises |
| Repository metadata | User asks for repository-level optimization | Description, Topics, Homepage, and social preview suggestions |
| Policy links | Corresponding files exist | Short links to `LICENSE`, `SECURITY.md`, and related files |

## Repository structure

<details>
<summary>Show full repository structure</summary>

```text
readme-authoring/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/
├── assets/
│   └── logo.png
├── evals/
│   └── evals.json
├── references/
│   ├── audit-scorecard.md
│   ├── before-after-examples.md
│   ├── presets.md
│   ├── patterns.md
│   ├── repository-metadata.md
│   └── templates.md
├── scripts/
│   ├── audit_readme.py
│   └── validate_skill.py
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── README.en.md
├── SECURITY.md
└── SKILL.md
```

Key entry points: [SKILL.md](SKILL.md) · [Templates](references/templates.md) · [Presets](references/presets.md) · [Scorecard](references/audit-scorecard.md) · [Evals](evals/evals.json)

</details>

<a id="validation"></a>

## Validation and maintenance

The repository includes two zero-dependency Python scripts:

```bash
python scripts/validate_skill.py
python scripts/audit_readme.py README.md --strict
python scripts/audit_readme.py README.en.md --strict
git diff --check
```

`validate_skill.py` checks skill structure, links, images, bilingual consistency, changelog versions, and eval data. `audit_readme.py` performs a read-only mechanical audit on any README. GitHub Actions runs the same checks on pushes and pull requests.

- Follow [CONTRIBUTING.md](CONTRIBUTING.md) for changes.
- Report security issues through [private vulnerability reporting](https://github.com/foorgange/readme-authoring/security/advisories/new).

## References

| Project | What was referenced |
|---|---|
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | Fact-source mapping, shortest reader path, link and image integrity checks |
| [samber/developer-relations-skills](https://github.com/samber/developer-relations-skills) | Evidence ledger, hard gates and soft scoring, read-only audit, behavior and trigger evals |
| [softaworks/agent-toolkit](https://github.com/softaworks/agent-toolkit) | Reader/task classification, minimal template endpoints, section checklist, limitations first |
| [geekjourneyx/readme-generator](https://github.com/geekjourneyx/readme-generator) | Visual budget, Description/Topics, asset specifications, soft scoring |

<a id="changelog"></a>

## Changelog

<details>
<summary>Show full changelog</summary>

| Version | Changes |
|---|---|
| v1.3.5 | Added brand-header alignment guidance: center short titles and taglines, left-align body and dense technical content |
| v1.3.4 | Deleted REFERENCES.md and removed it from the README tree and links |
| v1.3.3 | Removed the generic README-layout table, keeping only skill and engineering references |
| v1.3.2 | Added a references section; streamlined SKILL.md, unified hard-gate terminology, and added a reference routing table |
| v1.3.1 | Reduced README density, merged metadata and maintenance sections, compressed the optional-module table, and collapsed the full directory tree |
| v1.3.0 | Added fact-source mapping, evidence ledger, soft scorecard, repository metadata guidance, visual budget, GFM callouts, generic audit script, and behavior/trigger evals |
| v1.2.1 | Added open orchestration and companion mode; unanticipated requests follow user intent without forced templates or modules |
| v1.2.0 | Reorganized rule tiers, output contract, and completeness levels; deduplicated references; added validator, CI, contribution/security docs, and Issue/PR templates |
| v1.1.3 | Added Star History, an image-module overview, and a clearer README beautification focus |
| v1.1.2 | Fixed dark-theme logo contrast and header order; added cross-harness fallbacks and corrected templates |
| v1.1.1 | Added a local logo to both language versions of the README |
| v1.1.0 | Added optional module presets, local logo rules, sponsor/FAQ/Star History templates, and a bilingual README example |
| v1.0.0 | Initial release: fact inventory, clarification flow, header template, badge rules, collapsed changelog, and asset handling |

</details>

## Star History

Optional module example: this repository keeps Star History to demonstrate the supported external dynamic chart pattern.

[![Star History Chart](https://api.star-history.com/svg?repos=foorgange/readme-authoring&type=Date)](https://www.star-history.com/#foorgange/readme-authoring&Date)

## License

[MIT](LICENSE)

The logo was provided by the repository owner for this project.
