# Before / After 示例

示例只演示写法，不代表真实项目能力。不要复制其中的命令、数字或链接。

## 1. 开头从空泛变具体

Before：

```markdown
## 项目介绍

本项目是一个强大的一站式解决方案，致力于为用户提供极致体验。
```

After：

```markdown
## 简介

`project-name` 是一个将 Markdown 笔记同步到对象存储的 CLI。它适合需要跨设备备份笔记的用户，不上传笔记内容到第三方服务。

默认保留本地文件；只有配置远程端点后才会同步。
```

## 2. 图片从外链变本地

Before：

```markdown
![Logo](https://example.com/temp-logo.png)
```

After：

```html
<p align="center">
  <img src="assets/logo.png" width="160" height="48" alt="Project Name">
</p>
```

如果 logo 是深色主体，检查深色主题对比度；必要时把浅色底烘焙进 PNG，而不是依赖行内 CSS。

## 3. 可选模块默认关闭

Before：

```markdown
## Sponsors

Thanks to everyone who supports the project.
```

After：

不添加 Sponsors 章节。只有用户提供真实赞助商或明确要求展示赞助入口时，才使用 `presets.md` 的赞助商预案。

## 4. 无法执行命令时诚实标注

Before：

```markdown
运行以下命令即可安装：
```

After：

````markdown
在 Python 3.12+ 环境中运行：

```bash
python -m pip install project-name
```

本次仅静态核对安装命令，未在干净环境执行；请以实际安装结果为准。
````

有 shell 且用户允许时，在临时副本中执行非破坏性 smoke test，并记录真实输出。

## 5. 伴随模式不接管

Before：

```markdown
我会重写整个 README，并加入完整功能表、FAQ 和 Star History。
```

After：

```text
现有 Agent 已负责重写。我只补充事实核对、图片路径和链接校验，不修改正文结构。
```

## 6. 未预设请求不套模板

Before：

```text
这个请求不在预案内，无法处理。
```

After：

```text
该请求没有现成预案。我会按用户意图保留现有结构，只修改相关段落，并检查事实、链接和渲染。
```
