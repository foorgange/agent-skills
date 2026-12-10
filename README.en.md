# Agent Skills

A personal backup of 30 general-purpose Agent Skills, organized according to the `SKILL.md` convention and usable in ZCode, Qoder, Claude Code, and other clients that support the format.

[简体中文](README.md) | [English](README.en.md)

[![Skill count](https://img.shields.io/badge/Skills-30-2f6f4e?style=flat-square)](#skill-list)
[![Format](https://img.shields.io/badge/Format-SKILL.md-4a5568?style=flat-square)](#directory-conventions)
[![License](https://img.shields.io/badge/License-Per%20skill-8a6d3b?style=flat-square)](./NOTICE.md)

[Skill list](#skill-list) · [Quick start](#quick-start) · [Installation](#installation) · [Updating](#updating) · [License and acknowledgements](#license-and-acknowledgements)

## Overview

The repository collects five categories of skills: engineering workflow, Figma and interface design, documentation writing, presentations, and AstrBot plugin development. Each skill is a standalone directory whose entry point is `SKILL.md`; reference docs, scripts, and assets load on demand.

Its purpose is to reuse one skill set across clients: copy or link it into the directory a client reads, without maintaining separate copies per client. The repository is about 80 MB, mostly templates and assets in `ppt-master`.

## What's included

| Category | Count | Coverage | Representative skills |
| --- | ---: | --- | --- |
| Engineering workflow | 12 | Code review, diagnosis, TDD, requirement breakdown, issue triage, verification planning | `code-review`, `tdd`, `triage` |
| Design and Figma | 13 | Figma read/write and Code Connect, design systems, motion, diagrams, UI/UX search | `figma-use`, `ui-ux-pro-max`, `drawio` |
| Docs and presentations | 2 | README authoring and auditing, editable PPTX generation | `readme-authoring`, `ppt-master` |
| Meta skills | 2 | Skill discovery and installation, skill writing conventions | `find-skills`, `writing-great-skills` |
| Domain development | 1 | AstrBot (Star) plugin development, debugging, and publishing | `astrbot-plugin-creator` |

Bundled ZCode client plugin skills (`zcode-guide`, `documents`, `pdf`, etc.) are not included, as they depend on client-specific mechanisms.

## Skill list

### Engineering workflow

| Skill | Purpose |
| --- | --- |
| [`code-review`](./code-review/SKILL.md) | Review changes from a fixed baseline, covering standards compliance and requirement implementation. |
| [`deepwork`](./deepwork/SKILL.md) | A high-cost orchestration workflow for large, high-risk, multi-phase tasks, with dependencies and review gates. |
| [`diagnosing-bugs`](./diagnosing-bugs/SKILL.md) | A diagnosis loop for hard-to-reproduce bugs and performance regressions. |
| [`domain-modeling`](./domain-modeling/SKILL.md) | Clarify domain terminology and maintain a ubiquitous language and architecture decision records. |
| [`grilling`](./grilling/SKILL.md) | Repeatedly interrogate a plan or design before building to stress-test its gaps. |
| [`setup-matt-pocock-skills`](./setup-matt-pocock-skills/SKILL.md) | Configure a repository's issue tracker, triage labels, and domain documentation layout. |
| [`simplify`](./simplify/SKILL.md) | Simplify code without changing behavior to improve readability. |
| [`tdd`](./tdd/SKILL.md) | Test-first feature development and bug-fixing workflow. |
| [`to-issues`](./to-issues/SKILL.md) | Break a plan or PRD into independently grabbable vertical-slice issues. |
| [`to-prd`](./to-prd/SKILL.md) | Turn the current conversation into a PRD and publish it to the issue tracker. |
| [`triage`](./triage/SKILL.md) | Move issues and external PRs through a state machine and produce agent-ready briefs. |
| [`verification-planning`](./verification-planning/SKILL.md) | Build an actionable verification path for cross-system changes. |

### Design and Figma

| Skill | Purpose |
| --- | --- |
| [`drawio`](./drawio/SKILL.md) | Generate flowcharts, architecture diagrams, ER diagrams, sequence diagrams, and other draw.io charts. |
| [`figma-code-connect`](./figma-code-connect/SKILL.md) | Create and maintain Figma Code Connect mapping files. |
| [`figma-create-new-file`](./figma-create-new-file/SKILL.md) | A prerequisite skill that must be loaded before calling `create_new_file`. |
| [`figma-design-to-code`](./figma-design-to-code/SKILL.md) | Implement Figma designs as code; a prerequisite for `get_design_context`. |
| [`figma-generate-design`](./figma-generate-design/SKILL.md) | Translate a page or multi-section layout into Figma. |
| [`figma-generate-diagram`](./figma-generate-diagram/SKILL.md) | Generate diagrams in Figma; a prerequisite for `generate_diagram`. |
| [`figma-generate-library`](./figma-generate-library/SKILL.md) | Build or update a design system and component library from a codebase. |
| [`figma-implement-motion`](./figma-implement-motion/SKILL.md) | Implement Figma motion as production code. |
| [`figma-use`](./figma-use/SKILL.md) | Foundational skill for operating the `use_figma` tool. |
| [`figma-use-motion`](./figma-use-motion/SKILL.md) | Motion, keyframe, and timeline context for `use_figma`. |
| [`figma-use-slides`](./figma-use-slides/SKILL.md) | Use `use_figma` in the Slides context. |
| [`frontend-design`](./frontend-design/SKILL.md) | Visual direction, typography, and style guidance for new or redesigned interfaces. |
| [`ui-ux-pro-max`](./ui-ux-pro-max/SKILL.md) | A searchable UI/UX database with style, palette, typography, component, and chart suggestions. |

### Docs and presentations

| Skill | Purpose |
| --- | --- |
| [`ppt-master`](./ppt-master/SKILL.md) | Generate and edit editable PPTX files, with template filling, page recreation, and finished-deck enhancement. |
| [`readme-authoring`](./readme-authoring/SKILL.md) | Write, rewrite, beautify, and audit READMEs and repository homepages. |

### Meta skills

| Skill | Purpose |
| --- | --- |
| [`find-skills`](./find-skills/SKILL.md) | Discover and install Agent Skills suited to the current task. |
| [`writing-great-skills`](./writing-great-skills/SKILL.md) | Vocabulary and predictability guidance for writing and editing skills. |

### Domain development

| Skill | Purpose |
| --- | --- |
| [`astrbot-plugin-creator`](./astrbot-plugin-creator/SKILL.md) | A guide to developing, debugging, and publishing AstrBot (Star) plugins. |

## Quick start

Clone the repository and copy the skill directories you need into the location your client reads. Using `tdd` and Qoder's user-level directory as an example:

```bash
git clone https://github.com/foorgange/agent-skills.git
cp -r agent-skills/tdd ~/.qoder/skills/
```

On Windows, you can use a directory junction instead of copying, so later `git pull` updates take effect directly:

```bat
git clone https://github.com/foorgange/agent-skills.git D:\agent-skills
if not exist "%USERPROFILE%\.qoder\skills" mkdir "%USERPROFILE%\.qoder\skills"
mklink /J "%USERPROFILE%\.qoder\skills\tdd" "D:\agent-skills\tdd"
```

Afterward, restart the client or start a new session and confirm in the skill list or the `/` menu; you can also ask the Agent to list the available skills.

## Installation

| Client | User-level directory | Project-level directory |
| --- | --- | --- |
| ZCode | `~/.zcode/skills/` | `.zcode/skills/` |
| Qoder | `~/.qoder/skills/` | `.qoder/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Generic Agent | `~/.agents/skills/` | `.agents/skills/` |

Skill directory names are customizable; clients identify skills by the `name` field in the `SKILL.md` frontmatter.

## Directory conventions

```text
<skill-name>/
├── SKILL.md      Required; frontmatter contains name and description
├── references/   Optional; reference docs loaded on demand
├── scripts/      Optional; deterministic scripts
└── assets/       Optional; templates and media
```

The `description` in `SKILL.md` determines when the skill is invoked; state the applicable scenarios and trigger conditions clearly. See `writing-great-skills` for detailed guidance.

## Updating

```bash
git -C agent-skills pull
```

Skills installed via a directory junction read the latest content from the cloned directory; skills installed by copying must be copied again.

## License and acknowledgements

This repository is a personal backup, not the upstream release repository for these skills. Copyright of each skill's text, code, templates, and media belongs to its original author; existing LICENSE / NOTICE files in the directories are kept as-is, and the licensing status of other skills follows their upstream documentation. See [`NOTICE.md`](./NOTICE.md) for details.

If the author of a skill wants to correct attribution or remove content, please open an issue.
