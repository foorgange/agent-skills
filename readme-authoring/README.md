<h1 align="center">readme-authoring</h1>

<p align="center">事实优先的 README 美化、重构与审计 Skill，让仓库首页更简洁、专业、易扫读。</p>

<p align="center">
  <a href="README.en.md">English</a> | <a href="README.md">简体中文</a>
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

<p align="center"><sub>本仓库的 README 由 readme-authoring 技能生成，作为输出示例展示。</sub></p>

<p align="center">
  <a href="#install">安装</a> ·
  <a href="#usage">使用</a> ·
  <a href="#audit">审计与评分</a> ·
  <a href="#presets">可选模块</a> ·
  <a href="#changelog">更新日志</a>
</p>

---

## 简介

`readme-authoring` 是一个事实优先的通用 `SKILL.md` 技能，用于撰写、美化、重构和审计 GitHub README。它先核对版本、许可证、依赖、命令和仓库约束，再组织标题、简介、徽章、图片、多语言和更新日志。

它不是模板生成器，而是 README 维护与质量策略层：默认使用用户当前语言，配合已有 Agent 工作流；未预设请求按用户意图处理，不强加结构、模块或风格。

## 核心功能

| 能力 | 说明 |
|---|---|
| **事实优先** | 记录关键声明来源，按包元数据、CI、测试和文档核对冲突 |
| **结构重构** | 按最小、标准、丰富三档组织章节，删除重复和空泛内容 |
| **开放编排** | 配合已有 Agent；未预设场景按意图处理，不强行套模板 |
| **双语与资源** | 原生语言名切换、本地图片、alt、尺寸和深色主题对比检查 |
| **条件模块** | 赞助商、FAQ、Star History、截图和视觉资产按需启用 |
| **审计与评分** | 证据 ledger、硬门槛、0/1/2/N/A 软评分和只读机械审计 |
| **工程闭环** | 双语一致性、CI、行为评测、触发评测和 Release |

## 输入与输出示例

| 用户请求 | 技能读取 | 输出变化 |
|---|---|---|
| “仓库首页太乱，精简一下。” | README、元数据、许可证、测试约束 | 合并重复章节，保留安装、配置和许可证 |
| “支持中英双语，顶部加切换。” | 当前语言、文件结构、链接和锚点 | 生成英文 README 和原生语言名切换栏 |
| “只审查，不要修改文件。” | README 声明、仓库证据、命令输出 | 输出声明—证据漂移表和修复建议 |

<a id="workflow"></a>

## 工作流

1. **盘点事实**：确认真实版本、许可证、命令、约束和声明来源。
2. **澄清歧义**：只询问会改变成稿的问题，并给出推荐默认值。
3. **选择结构**：按项目类型选择最小、标准或丰富档位。
4. **起草与资源处理**：使用模板，按预案处理图片和条件模块。
5. **自检与交付**：检查链接、围栏、双语、隐私和渲染结果。

## 开放编排

> [!NOTE]
> 模板和预案是辅助材料，不是需求白名单。未预设请求不会被拒绝，也不会被强行套入默认结构。

- 已有 Agent 处理 README 时，本技能默认补充事实、审查、校验和处理缺口。
- 只有事实、隐私、用户意图和可执行性不可妥协；标题、模块和风格保持灵活。

<a id="audit"></a>

## 审计与评分

技能把质量检查分成**硬门槛**和**软评分**：前者守护事实、隐私、链接、命令和图片完整性；后者按定位、读者路径、证据、结构、维护状态和语言一致性诊断短板。评分不用于否决未预设请求。

```bash
python scripts/audit_readme.py README.md --json
```

完整方法见 [审计评分卡](references/audit-scorecard.md) 和 [改写示例](references/before-after-examples.md)。仓库级优化还可按 [仓库元信息规范](references/repository-metadata.md) 提供 Description、Topics、Homepage 和社交预览建议。

<a id="install"></a>

## 安装

以 Claude Code 为例，把仓库克隆到用户级技能目录：

```bash
git clone https://github.com/foorgange/readme-authoring.git ~/.claude/skills/readme-authoring
```

| Harness | 技能目录 |
|---|---|
| 通用 Agents 目录 | `~/.agents/skills/` |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| Gemini | `~/.gemini/skills/` |
| OpenCode | `~/.config/opencode/skills/` |
| ZCode | `~/.zcode/skills/` |

路径可能随 harness 版本变化，请以官方文档为准。安装后重启 harness，或等待技能目录重新扫描。

<a id="usage"></a>

## 使用

技能会在以下场景自动触发：

- “帮我写一个 README。”
- “这个仓库首页太乱了，精简一下。”
- “支持中英双语，顶部加语言切换。”
- “只审查 README，不要修改文件。”
- “在现有 Agent 流程中补充 README 校验。”

如果 harness 支持斜杠命令，可以显式调用：

```text
/readme-authoring 为这个项目改写 README
```

不支持该语法时，直接说“使用 readme-authoring 改写这个仓库的 README”。完整规则见 [SKILL.md](SKILL.md)。

<a id="presets"></a>

## 可选模块

[references/presets.md](references/presets.md) 提供条件模块和图片预案。展示模块默认关闭；政策入口只在对应文件存在时添加。

| 模块 | 触发条件 | 默认处理 |
|---|---|---|
| Logo / 视觉资产 | 用户提供素材或要求 UI 展示 | 本地化、固定尺寸、0–2 张预算、缩小后检查 |
| 赞助商 | 用户提供真实赞助商 | logo 本地化，表格展示，过多时折叠 |
| FAQ | 用户要求常见提问 | 每个问题单独折叠 |
| Star History | 用户要求丰富展示 | 使用当前仓库的第三方 SVG 图表 |
| 截图 / 演示 | 用户提供截图或演示素材 | 保存到专用目录，统一宽度并控制大小 |
| 路线图 / 基准 | 用户要求 | 状态表格或可复现数据，不写未确认承诺 |
| 仓库元信息 | 用户要求仓库级优化 | 输出 Description、Topics、Homepage 和社交预览建议 |
| 政策入口 | 对应文件存在 | 只添加 `LICENSE`、`SECURITY.md` 等短链接 |

## 目录结构

<details>
<summary>展开完整目录结构</summary>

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

关键入口：[SKILL.md](SKILL.md) · [模板](references/templates.md) · [预案](references/presets.md) · [评分卡](references/audit-scorecard.md) · [评测](evals/evals.json)

</details>

<a id="validation"></a>

## 验证与维护

仓库自带两个零依赖 Python 脚本：

```bash
python scripts/validate_skill.py
python scripts/audit_readme.py README.md --strict
python scripts/audit_readme.py README.en.md --strict
git diff --check
```

`validate_skill.py` 检查技能结构、链接、图片、双语一致性、更新日志版本和评测数据；`audit_readme.py` 对任意 README 做只读机械审计。GitHub Actions 会在推送和 Pull Request 时自动运行同一套检查。

- 改进流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。
- 安全问题请通过 [私有漏洞报告](https://github.com/foorgange/readme-authoring/security/advisories/new) 提交。

## 参考项目

| 项目 | 具体参考内容 |
|---|---|
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | 事实来源映射、最短读者路径、链接与图片完整性检查 |
| [samber/developer-relations-skills](https://github.com/samber/developer-relations-skills) | 证据 ledger、硬门槛与软评分、只读审计、行为与触发评测 |
| [softaworks/agent-toolkit](https://github.com/softaworks/agent-toolkit) | 读者与任务分类、最小模板端点、章节检查表、限制前置 |
| [geekjourneyx/readme-generator](https://github.com/geekjourneyx/readme-generator) | 视觉预算、Description/Topics、资产规格、软评分 |

<a id="changelog"></a>

## 更新日志

<details>
<summary>展开完整更新日志</summary>

| 版本 | 主要变化 |
|---|---|
| v1.3.5 | 新增品牌区对齐规则：短标题与简介可居中，正文和密集技术内容保持左对齐 |
| v1.3.4 | 删除 REFERENCES.md，并清理 README 目录树和链接 |
| v1.3.3 | 移除 README 中的通用布局参考表，只保留技能与工程方法参考 |
| v1.3.2 | README 增加参考项目章节；精简 SKILL.md 规则、统一硬门槛术语并增加参考文件路由 |
| v1.3.1 | 精简 README 信息密度，合并元信息与维护章节，压缩可选模块表并折叠完整目录树 |
| v1.3.0 | 新增事实来源映射、证据 ledger、软评分卡、仓库元信息规范、视觉预算、GFM 提示块、通用审计脚本和行为/触发评测 |
| v1.2.1 | 增加开放编排与伴随模式；未预设请求按用户意图处理，不强加模板或模块 |
| v1.2.0 | 重构规则分层、输出契约与三档完整度；去重 references；新增校验脚本、CI、贡献/安全文档和 Issue/PR 模板 |
| v1.1.3 | 新增 Star History 展示；完善图片类模块总览；仓库定位调整为 README 美化与改写 |
| v1.1.2 | 修复深色主题 logo 对比度；调整标题、语言切换与 logo 顺序；补充跨 harness 降级规则并修正模板 |
| v1.1.1 | 新增本地 logo，并在中英文 README 首屏展示 |
| v1.1.0 | 新增可选模块预案、logo 本地化规则、赞助商/FAQ/Star History 等模板；README 增加中英双语示例 |
| v1.0.0 | 首个版本：事实盘点、澄清流程、首屏模板、徽章规范、折叠更新日志与资源管理 |

</details>

## Star History

可选模块示例：本仓库保留 Star History，展示技能支持的外链动态图表模式。

[![Star History Chart](https://api.star-history.com/svg?repos=foorgange/readme-authoring&type=Date)](https://www.star-history.com/#foorgange/readme-authoring&Date)

## 许可证

[MIT](LICENSE)

Logo 由仓库所有者提供，仅用于本项目展示。
