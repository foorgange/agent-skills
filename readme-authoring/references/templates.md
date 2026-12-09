# README 模板

模板中的占位符必须替换为仓库事实，所有可见文案都要翻译成目标语言。模板只是起点：没有合适骨架时，按用户意图和仓库惯例自定义。徽章颜色只是建议，可以按项目气质调整。赞助商、FAQ、Star History、截图墙、政策入口等条件模块见 `presets.md`，默认不启用。

## 对齐规则

- 短项目名、一句话简介、徽章和快速导航适合居中，形成清晰品牌区。
- 正文、表格、代码块、长标题和密集技术说明保持左对齐。
- 标题很长、包含多个限定词，或仓库已有明显左对齐风格时，不强制居中。
- 极简工具文档、API 参考和内部运行手册可以全程左对齐。
- 只居中品牌区，不要把整篇 README 设为居中。

## 0. 最小可用骨架

适合小工具、内部脚本和单文件项目。只有真实文件存在时才保留许可证链接。

````markdown
# Project Name

一句话说明项目做什么，以及给谁使用。

## 安装

```bash
# 最短安装命令
```

## 使用

```bash
# 一个可运行示例
```

预期结果：

```text
简短、真实的输出
```

## 许可证

[LICENSE_NAME](LICENSE)
````

丰富档不是把所有模块塞进一个模板，而是“标准骨架 + 用户明确要求的 `presets.md` 模块”。

## 1. 首屏品牌区

```markdown
<h1 align="center">Project Name</h1>

<p align="center">一句话说明项目做什么，以及给谁使用。</p>

<p align="center">
  <img src="assets/logo.svg" width="160" height="48" alt="Project Name">
</p>

<p align="center">
  <a href="RELEASES_URL"><img src="https://img.shields.io/badge/version-1.2.3-2563eb?style=flat-square&labelColor=555" alt="Version: 1.2.3"></a>
  <a href="DOCS_URL"><img src="https://img.shields.io/badge/docs-online-16a34a?style=flat-square&labelColor=555" alt="Documentation"></a>
  <a href="LICENSE_URL"><img src="https://img.shields.io/badge/license-MIT-22c55e?style=flat-square&labelColor=555" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="QUICKSTART_ANCHOR">Quick start</a> ·
  <a href="CONFIG_ANCHOR">Configuration</a> ·
  <a href="CHANGELOG_ANCHOR">Changelog</a>
</p>
```

深色主题下对比不足时，优先把浅色底烘焙进 logo 文件，不使用可能被过滤的行内样式。

如果仓库测试要求第一行必须是 Markdown H1 或包含版本号，保留该约束，例如：

```markdown
# Project Name · v1.2.3
```

不要为了居中效果破坏仓库已有测试。

### 1.1 多语言切换

默认只生成用户当前常用语言的 README。用户明确要求多语言时，在主 README 顶部添加原生语言名链接，并为每种语言创建独立文件：

```markdown
[English](README.en.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Türkçe](README.tr.md) | [Русский](README.ru.md) | [Deutsch](README.de.md)
```

规则：

- 语言名使用该语言的自称，不翻译成当前界面语言。
- 不使用 emoji、地球图标或图片按钮。
- 主 README 使用用户指定或确认的默认语言。
- 语言切换放在标题和一句话简介之后、logo 之前。
- 各语言文件保持相同章节、命令、链接和锚点。
- 每种语言都要单独检查版本、许可证、路径和可执行性。

## 2. 紧凑徽章

适合插件、工具和中小型项目：

```markdown
<a href="RELEASES_URL"><img src="https://img.shields.io/badge/version-1.2.3-2563eb?style=flat-square&labelColor=555" alt="Version: 1.2.3"></a>
<a href="COMPAT_URL"><img src="https://img.shields.io/badge/runtime-%3E%3D1.2-0ea5e9?style=flat-square&labelColor=555" alt="Runtime: >=1.2"></a>
<a href="LICENSE_URL"><img src="https://img.shields.io/badge/license-MIT-22c55e?style=flat-square&labelColor=555" alt="License: MIT"></a>
```

适合大型项目或需要强调状态的经典样式：

```markdown
<a href="RELEASES_URL"><img src="https://img.shields.io/badge/Latest_Version-v1.2.3-blue?style=for-the-badge" alt="Latest Version: v1.2.3"></a>
<a href="REPO_URL"><img src="https://img.shields.io/github/stars/OWNER/REPO?style=for-the-badge&color=181717" alt="GitHub Stars"></a>
<a href="REPO_URL/issues"><img src="https://img.shields.io/github/issues/OWNER/REPO?style=for-the-badge&color=22c55e" alt="Open Issues"></a>
```

Stars 和 Issues 只用于公开仓库，且必须能通过 GitHub 查询到。

## 3. 简介

```markdown
## 简介

**Project Name** 是一个用于 [目标场景] 的 [项目类型]。它帮助 [目标用户] 完成 [具体任务]，不改变 [重要边界]。

适合 [场景 A]、[场景 B] 和 [场景 C]。项目不依赖 [关键限制]，数据保存在 [本地/远端/双方]。
```

控制在一到两段。第二段只写边界、隐私或兼容信息，不重复功能。

## 4. 核心功能

```markdown
## 核心功能

| 能力 | 说明 |
|---|---|
| **能力 A** | 用户能感知到的结果 |
| **能力 B** | 输入、输出或性能边界 |
| **能力 C** | 与同类工具的实际差异 |
| **能力 D** | 稳定性、隐私或兼容特性 |
```

只保留 4–7 行。内部模块名、类名和实现细节放到文档或源码说明中。

## 5. 快速开始

````markdown
## 快速开始

### 环境要求

| 项目 | 要求 |
|---|---|
| Runtime | 实际最低版本 |
| Dependency | 必要依赖 |
| Data | 本地文件 / 数据库 / 无状态 |

### 安装

```bash
# 最短安装命令
```

### 第一个示例

```bash
# 一个可运行示例
```

预期结果：

```text
简短、真实的输出
```
````

命令必须来自真实脚本或包管理器。不要放置多个等价安装方式，除非项目确实需要。

## 6. 配置

```markdown
## 配置

| 配置项 | 说明 | 默认值 |
|---|---|---|
| `option_a` | 只写使用场景和影响 | `default` |
| `option_b` | 说明留空或关闭时的行为 | `default` |
```

只列使用者需要修改的项。完整字段链接到配置文档。

## 7. 更新日志

```markdown
## 更新日志

<details>
<summary>展开完整更新日志</summary>

| 版本 | 主要变化 |
|---|---|
| v1.2.3 | 新增能力；修复问题；调整默认行为 |
| v1.2.2 | 用户可见的修复或改进 |
| v1.2.1 | 用户可见的修复或改进 |

</details>
```

规则：

- 新版本只新增一行，放在表格顶部。
- 不写“优化体验”“增强稳定性”等无法验证的描述。
- 不写内部琐事、个人部署信息或测试数量。
- 不再嵌套 `<details>`。

## 8. GFM 提示块

GitHub Flavored Markdown 支持以下提示块。只在内容确实需要强调时使用，不堆叠。

```markdown
> [!NOTE]
> 补充信息，不影响安装或使用。

> [!WARNING]
> 可能影响数据或兼容性的限制。
```

## 9. 读者问题检查表

用于审查缺口，不自动添加章节。

| 读者问题 | 可选章节 | 启用条件 |
|---|---|---|
| 这是什么，给谁用 | 简介、适用场景 | 始终考虑 |
| 是否适合我 | 限制、替代方案、维护状态 | 有真实证据时 |
| 如何安装 | 环境要求、安装 | 项目需要安装 |
| 如何成功运行 | 快速开始、预期输出 | 有可运行示例 |
| 如何配置或扩展 | 配置、插件、API | 存在相关能力 |
| 如何求助或贡献 | Issue、讨论、贡献指南 | 有真实入口 |
| 许可证和状态 | 许可证、维护状态 | 有对应文件或声明 |

## 10. 政策入口

`LICENSE`、`CONTRIBUTING.md`、`SECURITY.md`、`CITATION.cff` 等短链接模板统一见 `presets.md`。只有对应文件真实存在时才添加入口，不在模板中重复维护。
