# 可选模块预案

这些模块默认不启用。只有用户明确要求，或仓库已有对应文件和事实时才加入。预案不是白名单：未覆盖的场景按用户意图处理，不强行套用模块。模块越多，越要保持首屏简洁；详细内容优先折叠或链接到独立文档。

## 启用原则

| 情况 | 处理 |
|---|---|
| 用户没有提到 | 不加入 |
| 用户明确要求 | 加入对应模块 |
| 仓库已有 `SECURITY.md`、`CONTRIBUTING.md` 等 | 添加短链接，不复制全文 |
| 用户已要求该模块但关键事实不足 | 向用户提问；不编造 |
| 用户未要求且仓库没有明确事实 | 不加入 |
| 内容超过一屏 | 使用折叠块、表格或独立文档 |

## 图片类模块总览

| 模块 | 默认位置 | 加载方式 |
|---|---|---|
| Logo | `assets/logo.<ext>` | 本地相对路径 |
| 截图墙 | `assets/screenshots/` | 本地相对路径，统一宽度 |
| 演示 GIF / 视频 | `assets/demo.gif` 或 `assets/demo.mp4` | 本地相对路径，控制大小 |
| 赞助商 logo | `assets/sponsors/` | 本地相对路径，首屏外懒加载 |
| Star History | 第三方 SVG 服务 | 外链动态图表，仅用户明确要求时启用 |
| Shields 徽章 | Shields.io | 外链动态徽章，只展示可信数据 |

## 视觉预算与资产规格

视觉内容默认关闭。只有用户要求，或项目确有 UI、演示和品牌素材时才启用。

| 项目类型 | 默认预算 |
|---|---|
| 文档、库、CLI | 0–1 张，优先 logo 或真实截图 |
| UI、桌面应用、Web 项目 | 1–2 张，优先主界面和关键流程 |
| 用户明确要求丰富展示 | 按请求增加，但仍避免重复信息 |

规则：

- 一张图只表达一个重点；关键信息不能只存在于图片中。
- 横幅优先 16:9 WebP；截图统一宽度；GIF 控制时长和文件大小。
- 含文字的图片按语言提供变体，或保持语言中性。
- 生成后缩小检查可读性，重新打开文件确认没有损坏。
- 不强制使用 Image Gen、不固定电影感风格，也不把两张图当成交付门槛。

## Logo 与品牌图片

用户提供 logo 时，默认执行：

1. 标题和一句话简介在前，logo 在后；不要用 logo 替代标题。
2. 保存到项目专用目录，优先 `assets/logo.<ext>`，已有目录结构时沿用。
3. 使用原始高质量格式；网页展示优先 SVG、PNG 或 WebP。
4. 控制显示尺寸，并在 HTML 中写 `width` 和 `height`，避免布局跳动。
5. README 使用相对路径，例如 `assets/logo.svg`。
6. 压缩过大图片；不要用外链图床或临时路径。
7. 检查深色主题对比度。黑色或深色 logo 在深色背景上不可读时，把浅色底烘焙进 PNG，或提供明暗双版本；不要依赖行内 CSS。
8. 双语 README 共用同一张本地图片。

```html
<p align="center">
  <img src="assets/logo.svg" width="160" height="48" alt="Project Name">
</p>
```

没有 logo 时不要用 emoji、占位图或生成图片代替。

## 赞助商

仅在有真实赞助商时加入。logo 保存到 `assets/sponsors/` 或 `assets/partners/logos/`，README 使用相对路径。

```html
<h2 align="center">Sponsors</h2>
<p align="center">Supported by the following organizations.</p>

<table>
  <tr>
    <td align="center" width="160">
      <a href="SPONSOR_URL" rel="sponsored noopener noreferrer">
        <img src="assets/sponsors/example.svg" width="140" alt="Sponsor Name">
      </a>
    </td>
    <td>一句真实、克制的赞助说明。不要夸大服务或承诺折扣。</td>
  </tr>
</table>
```

规则：

- 赞助商超过 6 个时，默认放入 `<details>` 折叠块。
- 每个 logo 都要有链接和 `alt`。
- 使用 `loading="lazy"` 延迟加载首屏之外的图片。
- 默认不新增返利链接；用户提供时确认是否保留及披露方式，明确要求删除时移除，不要编造优惠。
- 没有赞助商时，不保留空区块。

## FAQ

用户要求常见提问时，优先使用逐项折叠，保持页面可扫描。

```html
<details>
<summary>问题标题</summary>

简短回答。需要时附命令、链接或最小示例。

</details>
```

规则：

- 问题超过 5 个时，按主题分组。
- 回答控制在 1–3 段，长篇教程链接到文档。
- 不在 FAQ 中重复安装和配置全文。
- 没有问题事实时，不生成“伪 FAQ”。

## Star History

用户明确要求更丰富的仓库展示时，可加入 Star History 图表。

```markdown
## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=OWNER/REPO&type=Date)](https://www.star-history.com/#OWNER/REPO&Date)
```

规则：

- 只用于公开仓库。
- 用户给出具体仓库时，直接使用其 `OWNER/REPO`，不要沿用示例 slug。
- 这是用户明确要求的第三方动态图表，属于图片本地化规则的例外。
- 默认放在更新日志之后、许可证之前。
- 不伪造趋势图，不把截图当作实时数据。
- 如果用户要求完全离线或隐私优先，则不使用第三方图表服务。

## 截图墙

用户提供多张截图时，保存到 `assets/screenshots/`，使用表格组成网格。

```html
<table>
  <tr>
    <td align="center"><img src="assets/screenshots/main.png" width="420" alt="Main interface"><br>Main interface</td>
    <td align="center"><img src="assets/screenshots/settings.png" width="420" alt="Settings"><br>Settings</td>
  </tr>
</table>
```

规则：

- 每张截图写清用途和 `alt`。
- 宽度统一，避免超大原图。
- 敏感信息必须在入仓前遮挡或脱敏。
- 截图超过 6 张时，默认折叠。

## 演示 GIF 与视频

用户提供演示动画时，保存到 `assets/demo.gif` 或 `assets/demo.mp4`。

```html
<p align="center">
  <img src="assets/demo.gif" width="720" alt="Demo: complete the main workflow">
</p>
```

规则：

- GIF 控制在 5–10 秒，优先裁剪核心操作。
- 过大时转 MP4 或 WebM，并提供封面图。
- 不在首屏自动加载多个大文件。
- 没有演示素材时，不添加空区块。

## 文档与手册

有独立文档站时，README 只保留入口和最短示例。

```markdown
## Documentation

- [Quick start](https://docs.example.com/start)
- [Configuration](https://docs.example.com/config)
- [User manual](https://docs.example.com/manual)
```

没有文档站时，可以在仓库内创建 `docs/`，按语言或主题拆分。README 不复制整本手册。

## 路线图

用户要求路线图时，使用表格，不写模糊承诺。

```markdown
## Roadmap

| Status | Item | Notes |
|---|---|---|
| Planned | Feature A | Target version not decided |
| In progress | Feature B | Scope may change |
| Done | Feature C | Available since v1.2.0 |
```

规则：

- 状态必须来自维护者确认。
- 不写具体日期，除非已经确认。
- 不把路线图当作公开承诺。

## 基准测试

用户要求性能展示时，必须提供可复现信息。

```markdown
## Benchmarks

| Workload | Before | After | Environment |
|---|---:|---:|---|
| Case A | 10 ms | 4 ms | CPU, OS, runtime version |
```

规则：

- 写清日期、硬件、版本和命令。
- 链接到基准脚本或原始结果。
- 不使用挑选过的截图替代完整方法。
- 没有可复现数据时，不加入性能数字。

## 安全说明

仓库已有 `SECURITY.md` 时，添加短链接：

```markdown
## Security

Please report vulnerabilities privately according to [SECURITY.md](SECURITY.md).
```

不要公开漏洞细节、密钥或攻击步骤。

## 贡献与行为规范

仓库已有 `CONTRIBUTING.md` 或 `CODE_OF_CONDUCT.md` 时，只添加入口：

```markdown
## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Please follow our [Code of Conduct](CODE_OF_CONDUCT.md).
```

没有文件时，不生成空链接。

## 发布与下载

用户要求展示下载入口时，使用真实 Releases 页面。

```markdown
## Download

Get the latest build from [Releases](https://github.com/OWNER/REPO/releases/latest).
```

规则：

- 不写死尚未发布的版本号。
- 多平台安装按平台分组，不罗列所有等价命令。
- 签名、校验和和安装说明链接到 Release 页面。

## 兼容性矩阵

用户要求展示兼容范围时，使用表格。

```markdown
## Compatibility

| Platform | Runtime | Status |
|---|---|---|
| Windows | 10+ | Supported |
| macOS | 12+ | Supported |
| Linux | glibc 2.35+ | Experimental |
```

状态必须来自测试或维护者确认，不把“未测试”写成“支持”。

## 故障排查

用户要求故障排查时，使用“现象 → 原因 → 处理”表格。

```markdown
## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Command not found | PATH not updated | Restart the terminal |
```

复杂排查链接到独立文档，不把 README 变成支持工单系统。

## 引用与学术信息

学术项目可添加 BibTeX 或 DOI；普通项目不加入。

```markdown
## Citation

If you use this project in research, please cite the paper listed in [CITATION.cff](CITATION.cff).
```

## 维护状态

项目状态会影响读者是否采用。只有仓库证据明确时添加入口：

```markdown
> 项目状态： actively maintained / maintenance-only / deprecated。
> 依据：最新发布、维护者声明或仓库公告。
```

不写未确认的“长期维护”承诺；停止维护时说明替代项目或迁移建议。

## 定位与替代方案

用户要求突出差异化或项目已有明确比较材料时，可加入简短定位：

```markdown
## 适用场景

适合：...
不适合：...
替代方案：...（在...情况下）
```

比较必须基于事实和来源，不贬低其他项目，不写无法验证的性能排名。

## 仓库元信息

用户要求仓库级优化时，读取 `repository-metadata.md`，按需提供 Description、Topics、Homepage 和社交预览建议。更新远程元信息前必须确认。

## 模块组合建议

| 仓库类型 | 默认模块 | 用户要求后可加 |
|---|---|---|
| 库 / SDK | 简介、功能、安装、示例、配置、文档、许可证 | 基准测试、兼容矩阵、引用 |
| CLI / 桌面应用 | 简介、功能、安装、快速开始、配置、许可证 | 截图墙、演示 GIF、故障排查、下载 |
| 插件 | 简介、功能、安装、配置、命令、更新日志 | Logo、截图、FAQ |
| 热门开源项目 | 标准结构 | 赞助商、Star History、路线图、社区链接 |
| 内部工具 | 简介、安装、使用、维护者、许可证 | 安全说明、部署文档 |
