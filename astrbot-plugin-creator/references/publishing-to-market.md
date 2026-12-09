# 上架插件市场

> **基线**：AstrBot 4.30.0（观察 2026-12-01）。发布页与市场源规范见宿主 `docs/zh/dev/star/plugin-publish.md` 与 `docs/zh/dev/plugin-market/2026-11-25.md`。

## 1. 上架前

- 仓库在 GitHub，公开可读；`metadata.yaml` 的 `name`/`desc`/`version`/`author`/`repo` 齐全且 `repo` 指向该仓库。
- 依赖都写进 `requirements.txt`；没有 `requests`；没有 `import logging`。
- 仓库里不含 `data/`、`.venv/`、`__pycache__/`、密钥与本地配置。
- 有一个能说明用途的 `logo.png`（1:1，推荐 256×256）；没有的话市场卡片会很难看。
- 至少在一个真实平台上跑通一遍：命令能触发、配置能生效、卸载重装不炸。

## 2. 发布

1. 用 AstrBot Cloud 账号登录 `https://cloud.astrbot.app/publish`（没有账号先注册）。
2. 填仓库地址，提交审核/发布。
3. 市场会拉取仓库并校验：元数据字段、版本、仓库可访问性、包体积。
4. **压缩包不得超过 16 MB**，超限会被 CI 直接拒。控制手段：不放演示视频与截图原图到仓库根、构建产物不进仓、大模型文件走运行时下载。

## 3. 更新

发新版只做两件事：改 `metadata.yaml` 的 `version`，推一个新 tag 或提交。市场的版本检测以 `metadata.yaml` 的 `version` 为准，用户端据此提示更新。

**版本只在这一个文件里维护**。代码里再写一份 `__version__`、文档里再写一份版本号，迟早对不上；运行时确实需要读取版本时用 `importlib.metadata` 或让 `main.py` 从 `metadata.yaml` 读。

想让 WebUI 的插件更新对话框展示更新说明，就在市场记录里给 `changelog_url`（见 §4）。

## 4. 市场记录（`registry.json`）

自己维护私有市场源、或想理解市场条目字段时用得上。规范版本 `2026-11-25`，`$meta.schema_version` 必须是整数 `1`。

```json
{
  "$meta": {
    "schema_version": 1,
    "name": "示例市场",
    "version": "1.0.0",
    "categories": [
      { "id": "utility", "display_name": "实用工具" }
    ]
  },
  "your_name/astrbot_plugin_xxx": {
    "author": "your_name",
    "name": "astrbot_plugin_xxx",
    "version": "0.1.0",
    "repo": "https://github.com/your_name/astrbot_plugin_xxx",
    "desc": "一句话说明",
    "short_desc": "更短的一句",
    "display_name": "示例插件",
    "logo": "https://.../logo.png",
    "tags": ["工具"],
    "category": "utility",
    "support_platforms": ["aiocqhttp", "telegram"],
    "astrbot_version": ">=4.30.0",
    "changelog_url": "https://raw.githubusercontent.com/your_name/astrbot_plugin_xxx/main/CHANGELOG.md",
    "contributors": [{ "name": "your_name", "contact": { "homepage": "https://..." } }],
    "links": { "文档": "https://..." },
    "updated_at": "2026-12-01T00:00:00Z",
    "i18n": { "en-US": { "display_name": "Example Plugin", "short_desc": "One line" } }
  }
}
```

校验要点：

- 记录 key 必须精确等于 `"<author>/<name>"`；小写归一化后不得重复。
- 必填 `author`、`name`、`version`、`repo`、`desc`。
- `repo` 只接受 `https://github.com/{owner}/{repo}`、`.git` 结尾、或 `/tree/{branch}` 三种形态，三段都需匹配 `[A-Za-z0-9_-]+`。
- 分类 `id` 匹配 `[a-z0-9][a-z0-9_]*` 且在源内唯一；`display_name` 必填；`i18n` 每个 locale 的 `display_name` 非空。
- `changelog_url` 必须绝对 HTTPS，匿名 GET 返回 UTF-8 Markdown，`Content-Type` 为 `text/markdown` 或 `text/plain`，且允许面板跨源读取；内容须与同一记录的 `version` 对应。
- `plugin_id`、`market_plugin_id`、`registry_url`、`install_method` 等是保留字段，不要自己写。
- `support_platform`/`platform` 是旧键，改用 `support_platforms`。
- 装包时市场会核对包内 `metadata.yaml` 的 `author`/`name`/`version` 与记录逐项相等，不一致直接安装失败。

## 5. 站点跳转安装（v4.30.0 起）

文档站、官网想放「安装到 AstrBot」按钮时，链接形如：

```
https://bot.example/#/extension/plugins?market_plugin_id=your_name%2Fastrbot_plugin_xxx&registry_url=https%3A%2F%2Fmarket.example%2Fplugins.json
```

两个参数都要 URL 编码；`registry_url` 指向市场源 JSON。这两个参数不能写进插件记录本身，也不要与旧的 `install_url` 混用。用户在面板里确认后才安装，链接本身不携带凭据。

## 6. 被拒收的常见原因

| 原因 | 处理 |
|---|---|
| 包超过 16 MB | 清掉仓库里的构建产物、演示素材；大文件运行时下载 |
| 缺必填元数据 | `metadata.yaml` 补 `name`/`desc`/`version`/`author`/`repo` |
| 版本与 tag 不一致 | 市场按 `metadata.yaml` 的 `version` 判重，改版本再提 |
| 仓库不可访问或私有 | 转公开，或确认市场访问令牌有效 |
| `repo` 格式不规范 | 用 `https://github.com/<owner>/<repo>` |
| 分类 id 不合法 | 用官方推荐 ID：`utility`/`ai_context`/`entertainment`/`game`/`media`/`productivity`/`integration`/`platform_adapter`/`provider_adapter`/`other` |
