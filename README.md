# Agent Skills

个人使用的通用 AI Agent Skills 备份。所有技能遵循 `SKILL.md` + 可选资源目录的通用格式，可在 ZCode、Qoder、Claude Code 等支持 Agent Skills 的客户端中使用。

> 本仓库仅为个人备份，技能内容版权归各原作者所有；已保留原目录中的 LICENSE 文件。如果你是作者并希望移除某项内容，请提交 issue。

## 技能列表

| 技能 | 说明 |
| --- | --- |
| [`astrbot-plugin-creator`](./astrbot-plugin-creator/SKILL.md) | 开发、修改或诊断 AstrBot（Star）插件时使用：metadata.yaml 与目录骨架、Star 生命周期、注册装饰器族与命令/事件/权限过滤器、_conf_schema.json 配置与 i18n、LLM 工具与 Agent、t2i 与 HTML 渲染、插件可视化视图（独立页面 / 消息卡片 / 工作台... |
| [`code-review`](./code-review/SKILL.md) | Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes — Standards (does the code follow this repo's documented coding st... |
| [`deepwork`](./deepwork/SKILL.md) | High-cost orchestrator workflow for large, high-risk, multi-phase coding efforts with meaningful dependencies and review gates. Do not activate for routine m... |
| [`diagnosing-bugs`](./diagnosing-bugs/SKILL.md) | Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug this", or reports something broken/throwing/failing/slow. |
| [`domain-modeling`](./domain-modeling/SKILL.md) | Build and sharpen a project's domain model. Use when the user wants to pin down domain terminology or a ubiquitous language, record an architectural decision... |
| [`drawio`](./drawio/SKILL.md) | Always use when user asks to create, generate, draw, or design a diagram, flowchart, architecture diagram, ER diagram, sequence diagram, class diagram, netwo... |
| [`figma-code-connect`](./figma-code-connect/SKILL.md) | Creates and maintains Figma Code Connect template files that map Figma components to code snippets. Use when the user mentions Code Connect, Figma component... |
| [`figma-create-new-file`](./figma-create-new-file/SKILL.md) | **MANDATORY prerequisite** — you MUST invoke this skill BEFORE every `create_new_file` tool call. NEVER call `create_new_file` directly without loading this... |
| [`figma-design-to-code`](./figma-design-to-code/SKILL.md) | **MANDATORY prerequisite** — you MUST invoke this skill BEFORE calling the `get_design_context` Figma MCP tool. You MUST trigger this skill whenever the user... |
| [`figma-generate-design`](./figma-generate-design/SKILL.md) | Use this skill alongside figma-use when the task involves translating an application page, view, or multi-section layout into Figma. Triggers: 'write to Figm... |
| [`figma-generate-diagram`](./figma-generate-diagram/SKILL.md) | MANDATORY prerequisite — load this skill BEFORE every `generate_diagram` tool call. NEVER call `generate_diagram` directly without loading this skill first.... |
| [`figma-generate-library`](./figma-generate-library/SKILL.md) | Build or update a professional-grade design system in Figma from a codebase. Use when the user wants to create variables/tokens, build component libraries, c... |
| [`figma-implement-motion`](./figma-implement-motion/SKILL.md) | Translates Figma motion and animations into production-ready application code. Use when implementing animation/motion from a Figma design — user mentions "im... |
| [`figma-use`](./figma-use/SKILL.md) | **MANDATORY prerequisite** — you MUST invoke this skill BEFORE every `use_figma` tool call. NEVER call `use_figma` directly without loading this skill first.... |
| [`figma-use-motion`](./figma-use-motion/SKILL.md) | Motion / animation context for the `use_figma` MCP tool — animating Figma nodes via manual keyframes, animation styles, easing, and timeline duration. Load a... |
| [`figma-use-slides`](./figma-use-slides/SKILL.md) | This skill helps agents use Figma's use_figma MCP tool in the Slides context. Can be used alongside figma-use which has foundational context for using the us... |
| [`find-skills`](./find-skills/SKILL.md) | Helps users discover and install agent skills when they ask questions like "how do I do X", "find a skill for X", "is there a skill that can...", or express... |
| [`frontend-design`](./frontend-design/SKILL.md) | Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, typography, and making... |
| [`grilling`](./grilling/SKILL.md) | Interview the user relentlessly about a plan or design. Use when the user wants to stress-test a plan before building, or uses any 'grill' trigger phrases. |
| [`ppt-master`](./ppt-master/SKILL.md) | AI-driven presentation workflow: 生成与编辑可编辑 PPTX、复刻页面、模板填充、品牌/风格工作区与成品增强（来自 hugohe3/ppt-master） |
| [`readme-authoring`](./readme-authoring/SKILL.md) | 撰写、改写、美化、重构或审计 GitHub README 与仓库首页，包括标题、徽章、多语言、图片、可选模块和仓库元信息。Use when the user asks to write, rewrite, beautify, refactor, audit, or optimize a README or rep... |
| [`setup-matt-pocock-skills`](./setup-matt-pocock-skills/SKILL.md) | Configure this repo for the engineering skills — set up its issue tracker, triage label vocabulary, and domain doc layout. Run once before first use of the o... |
| [`simplify`](./simplify/SKILL.md) | Simplifies code for clarity without changing behavior. Use for readability, maintainability, and complexity reduction after behavior is understood. |
| [`tdd`](./tdd/SKILL.md) | Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integration tests. |
| [`to-issues`](./to-issues/SKILL.md) | Break a plan, spec, or PRD into independently-grabbable issues on the project issue tracker using tracer-bullet vertical slices. |
| [`to-prd`](./to-prd/SKILL.md) | Turn the current conversation into a PRD and publish it to the project issue tracker — no interview, just synthesis of what you've already discussed. |
| [`triage`](./triage/SKILL.md) | Move issues and external PRs through a state machine of triage roles — categorise, verify, grill if needed, and write agent-ready briefs. |
| [`ui-ux-pro-max`](./ui-ux-pro-max/SKILL.md) | UI/UX design intelligence for web and mobile. Searchable local database with 84 styles, 192 color palettes, 74 font pairings, 192 product types, 98 UX guidel... |
| [`verification-planning`](./verification-planning/SKILL.md) | Verification planning for non-trivial coding work. Use before implementing a feature, bug fix, refactor, cross-system change, or high-confidence behavior cha... |
| [`writing-great-skills`](./writing-great-skills/SKILL.md) | Reference for writing and editing skills well — the vocabulary and principles that make a skill predictable. |

## 安装

把需要的技能目录复制到客户端的用户级技能目录，或项目内的技能目录：

| 客户端 | 用户级 | 项目级 |
| --- | --- | --- |
| ZCode | `~/.zcode/skills/` | `.zcode/skills/` |
| Qoder | `~/.qoder/skills/` | `.qoder/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| 通用 Agent | `~/.agents/skills/` | `.agents/skills/` |

Windows 下也可以用目录联接避免复制，例如：

```bat
mklink /J %USERPROFILE%\.qoder\skills	dd D:\path	ogent-skills	dd
```

## 目录约定

- `SKILL.md`：技能入口，frontmatter 中 `name` 与 `description` 必填。
- `references/`、`scripts/`、`assets/`：按需加载的参考文档、脚本与模板。
