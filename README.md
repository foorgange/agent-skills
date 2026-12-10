# Agent Skills

30 个通用 Agent Skills 的个人备份，按 `SKILL.md` 约定组织，可用于 ZCode、Qoder、Claude Code 等支持该格式的客户端。

[简体中文](README.md) | [English](README.en.md)

[![技能数量](https://img.shields.io/badge/技能数量-30-2f6f4e?style=flat-square)](#技能列表)
[![格式](https://img.shields.io/badge/格式-SKILL.md-4a5568?style=flat-square)](#目录约定)
[![许可证](https://img.shields.io/badge/许可证-各技能独立-8a6d3b?style=flat-square)](./NOTICE.md)

[技能列表](#技能列表) · [快速开始](#快速开始) · [安装](#安装) · [更新](#更新) · [许可证与致谢](#许可证与致谢)

## 简介

仓库收录工程流程、Figma 与界面设计、文档写作、演示文稿和 AstrBot 插件开发五类技能。每个技能都是独立目录，入口为 `SKILL.md`，参考文档、脚本和素材按需加载。

用途是跨客户端复用同一套技能：复制或链接到客户端读取的技能目录即可，不需要为每个客户端维护不同副本。仓库约 80 MB，体积主要来自 `ppt-master` 的模板与素材。

## 包含内容

| 类别 | 数量 | 覆盖内容 | 代表技能 |
| --- | ---: | --- | --- |
| 工程流程 | 12 | 代码审查、诊断、TDD、需求拆分、issue triage、验证规划 | `code-review`、`tdd`、`triage` |
| 设计与 Figma | 13 | Figma 读写与 Code Connect、设计系统、动效、图表、UI/UX 检索 | `figma-use`、`ui-ux-pro-max`、`drawio` |
| 文档与演示 | 2 | README 撰写与审计、可编辑 PPTX 生成 | `readme-authoring`、`ppt-master` |
| 元技能 | 2 | 技能发现与安装、技能写作规范 | `find-skills`、`writing-great-skills` |
| 领域开发 | 1 | AstrBot（Star）插件开发、调试与上架 | `astrbot-plugin-creator` |

未收录 ZCode 客户端自带的插件技能（`zcode-guide`、`documents`、`pdf` 等），它们依赖特定客户端机制。

## 技能列表

### 工程流程

| 技能 | 用途 |
| --- | --- |
| [`code-review`](./code-review/SKILL.md) | 从固定基点审查改动，覆盖规范符合度与需求实现情况。 |
| [`deepwork`](./deepwork/SKILL.md) | 面向大型、高风险、多阶段任务的高成本编排流程，含依赖与评审门禁。 |
| [`diagnosing-bugs`](./diagnosing-bugs/SKILL.md) | 针对难复现 bug 与性能回退的诊断循环。 |
| [`domain-modeling`](./domain-modeling/SKILL.md) | 梳理领域术语，维护统一语言与架构决策记录。 |
| [`grilling`](./grilling/SKILL.md) | 在动手前反复质询方案与设计，压测计划漏洞。 |
| [`setup-matt-pocock-skills`](./setup-matt-pocock-skills/SKILL.md) | 为仓库配置 issue tracker、triage 标签与领域文档布局。 |
| [`simplify`](./simplify/SKILL.md) | 在不改变行为的前提下简化代码，提升可读性。 |
| [`tdd`](./tdd/SKILL.md) | 测试先行的功能开发与缺陷修复流程。 |
| [`to-issues`](./to-issues/SKILL.md) | 把计划或 PRD 拆成可独立领取的垂直切片 issue。 |
| [`to-prd`](./to-prd/SKILL.md) | 将当前对话整理为 PRD 并发布到 issue tracker。 |
| [`triage`](./triage/SKILL.md) | 按状态机处理 issue 与外部 PR，产出可执行的 agent 简报。 |
| [`verification-planning`](./verification-planning/SKILL.md) | 为跨系统改动制定可执行的验证路径。 |

### 设计与 Figma

| 技能 | 用途 |
| --- | --- |
| [`drawio`](./drawio/SKILL.md) | 生成流程图、架构图、ER 图、时序图等 draw.io 图表。 |
| [`figma-code-connect`](./figma-code-connect/SKILL.md) | 创建与维护 Figma Code Connect 映射文件。 |
| [`figma-create-new-file`](./figma-create-new-file/SKILL.md) | 调用 `create_new_file` 前必须加载的前置技能。 |
| [`figma-design-to-code`](./figma-design-to-code/SKILL.md) | 将 Figma 设计实现为代码，`get_design_context` 的前置技能。 |
| [`figma-generate-design`](./figma-generate-design/SKILL.md) | 把页面或多区块布局转译到 Figma。 |
| [`figma-generate-diagram`](./figma-generate-diagram/SKILL.md) | 在 Figma 中生成图表，`generate_diagram` 的前置技能。 |
| [`figma-generate-library`](./figma-generate-library/SKILL.md) | 从代码库搭建或更新设计系统与组件库。 |
| [`figma-implement-motion`](./figma-implement-motion/SKILL.md) | 将 Figma 动效实现为生产代码。 |
| [`figma-use`](./figma-use/SKILL.md) | 操作 `use_figma` 工具的基础技能。 |
| [`figma-use-motion`](./figma-use-motion/SKILL.md) | `use_figma` 的动效、关键帧与时间线上下文。 |
| [`figma-use-slides`](./figma-use-slides/SKILL.md) | 在 Slides 场景使用 `use_figma`。 |
| [`frontend-design`](./frontend-design/SKILL.md) | 新界面或改版时的视觉方向、字体与风格指导。 |
| [`ui-ux-pro-max`](./ui-ux-pro-max/SKILL.md) | 可检索的 UI/UX 数据库，含风格、配色、字体、组件与图表建议。 |

### 文档与演示

| 技能 | 用途 |
| --- | --- |
| [`ppt-master`](./ppt-master/SKILL.md) | 生成与编辑可编辑 PPTX，支持模板填充、页面复刻与成品增强。 |
| [`readme-authoring`](./readme-authoring/SKILL.md) | 撰写、改写、美化与审计 README 和仓库首页。 |

### 元技能

| 技能 | 用途 |
| --- | --- |
| [`find-skills`](./find-skills/SKILL.md) | 发现并安装适合当前任务的 Agent Skills。 |
| [`writing-great-skills`](./writing-great-skills/SKILL.md) | 编写和编辑技能时的用词与可预测性指南。 |

### 领域开发

| 技能 | 用途 |
| --- | --- |
| [`astrbot-plugin-creator`](./astrbot-plugin-creator/SKILL.md) | AstrBot（Star）插件开发、调试与上架指南。 |

## 快速开始

克隆仓库，把需要的技能目录复制到客户端读取的位置。以 `tdd` 和 Qoder 的用户级目录为例：

```bash
git clone https://github.com/foorgange/agent-skills.git
cp -r agent-skills/tdd ~/.qoder/skills/
```

Windows 下可以用目录联接代替复制，后续 `git pull` 更新会直接生效：

```bat
git clone https://github.com/foorgange/agent-skills.git D:\agent-skills
if not exist "%USERPROFILE%\.qoder\skills" mkdir "%USERPROFILE%\.qoder\skills"
mklink /J "%USERPROFILE%\.qoder\skills\tdd" "D:\agent-skills\tdd"
```

完成后重启客户端或新开会话，在技能列表或 `/` 菜单中确认；也可以直接让 Agent 列出可用技能。

## 安装

| 客户端 | 用户级目录 | 项目级目录 |
| --- | --- | --- |
| ZCode | `~/.zcode/skills/` | `.zcode/skills/` |
| Qoder | `~/.qoder/skills/` | `.qoder/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| 通用 Agent | `~/.agents/skills/` | `.agents/skills/` |

技能目录名可以自定义，客户端按 `SKILL.md` frontmatter 中的 `name` 识别技能。

## 目录约定

```text
<skill-name>/
├── SKILL.md      必填，frontmatter 含 name 与 description
├── references/   可选，按需读取的参考文档
├── scripts/      可选，确定性脚本
└── assets/       可选，模板与素材
```

`SKILL.md` 的 `description` 决定技能何时被调用，应写清适用场景与触发条件。详细写法参考 `writing-great-skills`。

## 更新

```bash
git -C agent-skills pull
```

通过目录联接安装的技能会读取克隆目录中的最新内容；复制安装的技能需要重新复制对应目录。

## 许可证与致谢

本仓库是个人备份，不是这些技能的上游发布仓库。各技能的文字、代码、模板与素材版权归原作者所有；目录中已有的 LICENSE / NOTICE 文件原样保留，其余技能的授权状态请以上游说明为准。详见 [`NOTICE.md`](./NOTICE.md)。

如果某项技能的作者希望更正署名或移除内容，请提交 issue。
