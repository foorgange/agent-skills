---
name: astrbot-plugin-creator
description: 开发、修改或诊断 AstrBot（Star）插件时使用：metadata.yaml 与目录骨架、Star 生命周期、注册装饰器族与命令/事件/权限过滤器、_conf_schema.json 配置与 i18n、LLM 工具与 Agent、t2i 与 HTML 渲染、插件可视化视图（独立页面 / 消息卡片 / 工作台）与 Bridge、平台与消息适配、持久化与依赖、宿主内调试与 pytest，直到上架插件市场。触发词：AstrBot 插件、star 插件、astrbot_plugin_、metadata.yaml、_conf_schema.json、@filter.command、llm_tool、ui_action、view_result、AstrBotPluginView、render、cloud.astrbot.app、插件上架。
---

# astrbot-plugin-creator：AstrBot（Star）插件开发

本技能负责「插件怎么写、怎么调、怎么上架」，不涉及改写 AstrBot 本体与 WebUI。框架机制与实测口径在 `references/`，动手前按任务读对应篇，不要凭记忆写。

> **版本基线**：AstrBot 4.30.0（观察日期 2026-12-01，宿主要求 Python >= 3.12）。框架改动频繁，凡带版本号的 API 与字段，落笔前用宿主源码或 `references/dev-loop-and-testing.md` 的现查方法确认。官方文档与源码冲突时以源码为准，并把出入写回 references。

## 定位与范围

**管**：目录骨架与 `metadata.yaml`、Star 生命周期、注册装饰器族与过滤器、事件与消息收发（含交互按钮与视图交互）、`_conf_schema.json` 与 i18n、LLM 工具与 Agent、t2i/HTML 渲染、插件可视化视图（`views/`：独立插件页面、消息交互组件、工作台）、持久化、依赖声明、宿主内调试与 pytest、插件市场上架。

## 硬约束

1. **插件类继承 `astrbot.api.star.Star`，主文件命名 `main.py`**。加载器按「模块里有没有 `Star` 子类」判定（依赖 `Star.__init_subclass__` 登记）；旧式回退（类名以 `Plugin` 结尾或等于 `Main`）仅作兼容，新插件不要依赖。既没有 `main.py` 又没有 `<目录名>.py` 的目录会被静默跳过。
2. **注册只用注册装饰器族**：`from astrbot.api.event import filter, AstrMessageEvent`（必须显式导入 `filter`，否则与内置 `filter` 冲突）；Agent 与工具可用 `from astrbot.api import agent, llm_tool`。**不要用 `register` / `register_star`**：`astrbot/api/star/__init__.py` 里的 `register` 就是 `register_star` 的别名，该路径已标废弃，框架按 `Star.__init_subclass__` 自动识别。
3. **兄弟模块必须相对导入**（`from .utils import x`）。绝对导入会让宿主加载时报 `ModuleNotFoundError`，而本地 pytest 因 `PYTHONPATH` 掩盖常常是绿的，改完必须做一次宿主内模拟加载。
4. **持久化一律落 `data/`**：小数据用 `put_kv_data`/`get_kv_data`/`delete_kv_data`；文件落 `data/plugin_data/<插件名>/`，路径从 `astrbot.api.util.get_astrbot_plugin_data_path()` 拼。**不要写进插件目录**（更新或重装即丢）。
5. **不要用 `requests`**，用 `aiohttp`/`httpx` 等异步库；需要第三方库必须建 `requirements.txt`，否则用户装插件时报 `ModuleNotFoundError`。
6. **运行时配置不进仓库**：`data/`、`.venv/`、`__pycache__/`、本地配置文件都必须进 `.gitignore`。
7. **日志用宿主的记录器，不要 `import logging`**：插件实例自带 `self.logger`（按插件名独立的 `astrbot.plugin.<插件名>`，WebUI 可单独调等级），模块级用 `from astrbot.api import logger`（按调用者模块自动路由到本插件）。禁止 `logging.getLogger(__name__)` 或自建标准库 logger；上架审核扫整个仓库，`tests/` 里同样会被驳回。`scripts/check_plugin.py` 的 `logging.stdlib` 检查覆盖这一条。
8. **`_conf_schema.json` 的 `type` 必须在宿主渲染器支持的白名单内**（`string`、`text`、`int`、`float`、`bool`、`file`、`list`、`dict`、`object`、`template_list`）；`default` 禁用 `null`（用 `""`/`0`/`false`/`[]`/`{}`）；`labels` 与 `options` 按索引等长，`subtitles` 可短于 `options` 但不得更长。schema 变更时宿主会补默认、删旧键（旧值会丢），改 schema 前提醒用户备份。
9. **模型可见面纪律**：工具 `description` 不写死默认值（模型会照抄）；工具返回值与异常文案会被模型复述，成功只给确认短语、失败给固定短语、路径与异常原文只进日志；钩子里不要往 `req.system_prompt` 追加每轮变化的内容（破坏提示词缓存），动态内容用 `req.extra_user_content_parts`，只本轮生效的加 `.mark_as_temp()`。
10. **视图只声明不实现 Python 侧渲染**：界面是 `views/<name>/index.html` 的静态资源，`metadata.yaml` 用 `views` 声明 `name`/`target`，交互经 `@filter.ui_action` 或插件 Web API 回到 Python。不要在插件里拼 HTML 字符串塞给消息组件。
11. **提交前闸门**：`ruff format .`、`ruff check .`、pytest 全绿，再跑 `scripts/check_plugin.py <插件目录>`。ruff 版本跟随宿主 `pyproject.toml` 的 pin。

## 按任务找章节

| 你要做的事 | 读 |
|---|---|
| 新建插件（目录骨架、`metadata.yaml` 全字段、`logo.png`、生命周期、注册装饰器全表、代码风格） | `references/skeleton-and-lifecycle.md` |
| 建开发环境、挂进宿主调试、跑 pytest、核对框架版本与文档 | `references/dev-loop-and-testing.md` |
| 写命令（含中英别名/命令组）、过滤器、收消息、发消息、交互按钮、会话等待、平台差异与消息坑 | `references/handlers-filters-and-messages.md` |
| 给 LLM 加工具、写 Agent、挂 LLM/Agent 钩子、在现有会话里跑一次 Agent turn、用决策模型做结构化选择 | `references/llm-tools-and-agent.md` |
| 加配置项、写 `_conf_schema.json`、做 i18n、KV 与大文件存储 | `references/config-schema-and-i18n.md` |
| 给插件加 HTML 界面：独立插件页面、聊天里的交互卡片、右侧工作台、Bridge、插件 Web API | `references/plugin-views.md` |
| 把结果渲染成图片（t2i / HTML+Jinja2） | `references/rendering-and-t2i.md` |
| 上架、更新插件市场记录、被 CI 拒收、包体积超限 | `references/publishing-to-market.md` |
| 交付前机器自检 | `scripts/check_plugin.py`（用法见该文件头部） |
| 从零起一个能跑的骨架 | 拷 `assets/plugin-skeleton/` 改名（见下节） |

## 最短工作流

1. **选骨架**：把 `assets/plugin-skeleton/` 整个拷成你的插件目录（名如 `astrbot_plugin_xxx`），改 `metadata.yaml` 的 `name`/`desc`/`version`/`author`/`repo`。也可以从官方模板仓 `github.com/Soulter/helloworld` 起（Use this template）。
2. **建回路**：宿主 clone 加 venv，把插件目录挂进 `<宿主根>/data/plugins/`（Windows `mklink /J`，类 Unix `ln -s`），启动宿主后用 WebUI 插件页的刷新图标热重载。细节与坑见 `references/dev-loop-and-testing.md`。
3. **定注册面**：先定用哪些注册方式（命令 / 消息监听 / 钩子 / LLM 工具 / 按钮与视图回调），给每个处理器写一行中文 docstring，这段文字就是插件详情页「插件行为」的内容；需要用 `desc=` 覆盖时才写装饰器参数。
4. **写配置与 i18n**：`_conf_schema.json` 的字段类型对照 `references/config-schema-and-i18n.md` 的类型表；中文文案同时写进 `.astrbot-plugin/i18n/zh-CN.json` 与 `en-US.json`，键集合保持一致。
5. **自检**：`python scripts/check_plugin.py <插件目录> [--host-root <宿主根>]`，error 清零；再做一次宿主内模拟加载（导入 `data.plugins.<目录>.main`），确认没有绝对导入、装饰器参数类型之类的隐性错误。
6. **上架**：推 GitHub 仓，到 `cloud.astrbot.app/publish`（需 AstrBot Cloud 账号）登记，包不超过 16 MB。规范与校验规则见 `references/publishing-to-market.md`。

## 交付前检查清单

- [ ] `metadata.yaml`：`name` 是合法 Python 标识符（推荐 `astrbot_plugin_` 前缀、全小写、无空格）、`desc`/`version`/`author` 齐全，`repo` 是 HTTPS GitHub 仓库 URL。**版本只认这一处**，市场更新检测与详情页都读它。
- [ ] `category` 若填写，取值是官方推荐 ID（`utility`/`ai_context`/`entertainment`/`game`/`media`/`productivity`/`integration`/`platform_adapter`/`provider_adapter`/`other`）。它只影响市场索引归类，不影响运行；不填就不写。
- [ ] `astrbot_version` 与 `support_platforms` 默认都不写。`astrbot_version` 是硬门禁（加载、重载、安装三处都校验，空值放行），只想要软提示就在运行时 `self.logger.warning`；`support_platforms` 只进插件详情页展示、不参与加载。用户没明确要求时不声明；声明时取值必须是 `ADAPTER_NAME_2_TYPE` 的 key（见 `references/handlers-filters-and-messages.md` §3）。
- [ ] 钩子与指令都有可读的 `__doc__`（或装饰器 `desc=`），插件详情页「插件行为」不出现「无描述」。
- [ ] 插件 logo 可选：放 `logo.png` 在插件根，1:1 比例，推荐 256×256（`star_manager.py` 固定文件名）。
- [ ] 交互按钮与视图卡片：按钮 ID、视图 action ID 加插件名前缀；回调数据可 JSON 序列化；不支持按钮的平台设置 `fallback_text`；声明了 `views` 就必须有 `views/<name>/index.html`（任何 target 都一样）。
- [ ] 依赖：第三方顶层 import 都有 `requirements.txt` 条目；没有 `requests`。
- [ ] 配置：`_conf_schema.json` 的 `type` 在白名单内、无 `null` 默认值；`labels` 与 `options` 等长，`subtitles` 不超过 `options`；每个 `description`/`hint` 都能被 i18n 覆盖。
- [ ] i18n：`.astrbot-plugin/i18n/<locale>.json` 为嵌套 JSON object（不支持点号扁平 key），各 locale 键集合一致；有 `views` 时 `views.<name>` 与 metadata 声明同名；改完重载插件才生效。
- [ ] 持久化：所有写入落在 `data/` 下；插件目录只读。
- [ ] 错误处理：不让插件因单个错误崩溃；失败路径有日志或用户可见反馈，判断类逻辑 fail-closed。

## 事实基线与沉淀回写

- **现查优先**：宿主版本看 `<宿主根>/astrbot/__init__.py` 的 `__version__`；字段与行为看 `astrbot/core/star/`（`base.py` 的 `Star`、`star.py` 的 `StarMetadata`、`star_manager.py` 的 `_load_plugin_metadata`、`register/star_handler.py` 的装饰器签名）、`astrbot/core/message/interactive_ui.py`（`ViewSpec`/`ViewResult`）、`astrbot/api/web.py`（插件 Web API 的请求与响应）、`astrbot/core/config/astrbot_config.py`（`AstrBotConfig`）、`astrbot/core/star/context.py`（`Context` 公开方法）。
- **文档入口**：官方文档源码在仓库 `docs/zh/dev/star/`——`plugin-new.md` 为新手指南，`plugin-publish.md` 为发布页，`guides/` 为专题（`plugin-config.md`、`plugin-i18n.md`、`plugin-views/` 六篇、`ai/` 五篇、`storage.md`、`session-control.md`）；市场源规范在 `docs/zh/dev/plugin-market/<日期>.md`，按最新日期取。`plugin.md` 标题自标旧版，只作历史参考。取正文用 GitHub raw 或已 clone 的仓库，别依赖文档站的可用性。
- **沉淀回写**：实测得到的新框架事实、新坑、版本变更写回对应 reference，并在该篇顶部更新「基线版本 / 观察日期」。写回的是规则与修法，不写会话过程；纯结构推论要标注是推论。
