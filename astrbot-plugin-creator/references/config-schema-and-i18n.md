# 配置 schema、i18n 与存储

> **基线**：AstrBot 4.30.0（观察 2026-12-01）。渲染行为取自 `dashboard/src/components/shared/`，校验取自 `astrbot/dashboard/services/config_service.py`。

## 1. `_conf_schema.json`

放在插件根，WebUI 据它渲染配置页；没有它插件就没有配置页。配置文件落在 `<宿主>/data/config/<插件目录名>_config.json`。

```json
{
  "api_key": {
    "description": "服务密钥",
    "type": "string",
    "default": "",
    "secret": true
  },
  "interval": {
    "description": "轮询间隔（秒）",
    "type": "int",
    "default": 60,
    "slider": { "min": 10, "max": 600, "step": 10 }
  },
  "targets": {
    "description": "目标会话",
    "type": "list",
    "default": [],
    "_special": "umo"
  }
}
```

### 控件类型

| `type` | 渲染 | 值类型 |
|---|---|---|
| `string` | 单行输入；配 `options` 变下拉 | `str` |
| `text` | 多行文本；`editor_mode: true` 且给 `editor_language` 时变代码编辑器（`editor_theme` 取 `vs-light`/`vs-dark`） | `str` |
| `int` / `float` | 数字输入（`float` 允许小数） | `int` / `float` |
| `bool` | 开关 | `bool` |
| `list` | 列表；配 `options` 变多选下拉，配 `render_type: "checkbox"` 变复选框组 | `list` |
| `file` | 文件选择，`file_types: ["pdf", "txt"]` 限扩展名；**保存的是路径列表** | `list[str]` |
| `dict` | 键值对编辑，`template_schema` 给出常用键的类型与默认值 | `dict` |
| `object` | 分组，子项放 `items`（同结构的 schema）；`collapsed: true` 把该组收进折叠区，最外层不可折叠 | `dict` |
| `template_list` | 可增删的条目列表 | `list[dict]` |

### 通用字段

| 字段 | 作用 |
|---|---|
| `description` | 项标题，i18n 覆盖点 |
| `default` | 默认值。**不要用 `null`**，用 `""`/`0`/`false`/`[]`/`{}` |
| `hint` | 说明文字（问号提示） |
| `obvious_hint: true` | 直接把 `hint` 常态显示在项下方 |
| `invisible: true` | 不在 WebUI 显示（仍存在于配置文件，可用于内部状态） |
| `secret: true` | `string` 或字符串 `list` 遮罩显示。**只是遮罩，不加密存储** |
| `options` + `labels` | 按索引一一对应：`options` 是值，`labels` 是显示文案 |
| `subtitles` | 下拉项的副标题，可短于 `options`，不能更长 |
| `slider: {min, max, step}` | `int`/`float` 的滑条 |
| `full_width` | 该项占满整行 |
| `readonly` | 只读展示（`_special` 选择器同样支持） |

`labels` 与 `options` 一旦错位，界面显示的值和实际存的值就错开了——这是最难自查的一类配置 bug。

### `_special` 特殊选择器（源码全集）

`dashboard/src/components/shared/ConfigItemRenderer.vue` 里按 `_special` 分派，取值只有这些：

| `_special` | 选择器 | 期望 `type` |
|---|---|---|
| `umo` | 会话（多选由 `type: "list"` 决定） | `string` / `list` |
| `sender_id` | 发送者 | `string` |
| `select_provider` | 对话模型提供商 | `string` |
| `select_provider_stt` | 语音转文字提供商 | `string` |
| `select_provider_tts` | 文字转语音提供商 | `string` |
| `select_providers` | 多个对话模型提供商 | `list` |
| `provider_pool` | 提供商池 | `list` |
| `select_agent_configs` | Agent 配置 | `list` |
| `select_persona` | 人格 | `string` |
| `persona_pool` | 人格池 | `list` |
| `select_knowledgebase` | 知识库 | `list` |
| `select_plugin_set` | 插件集 | `list` |
| `t2i_template` | 文转图模板编辑器 | — |
| `dashboard_totp_manager` | 面板二次验证管理 | `bool` |
| `local_permission_matrix` | 本地权限矩阵 | `object` |
| `get_embedding_dim` | 取嵌入维度 | `int` |

后四项是面板自身配置专用，插件基本用不到。

### 校验与变更

- 后端校验覆盖 `int`/`float`/`bool`/`string`/`text`/`list`/`object`/`template_list`/`file`；`dict`、`slider`、`editor_mode` 等纯前端渲染项不参与后端校验，值类型要自己保证。
- **改 schema 会丢旧值**：宿主按新 schema 补默认值、丢弃已不存在的键。加/删/改键前提醒用户备份 `data/config/<插件目录名>_config.json`。
- 插件里的读写：

```python
class MyPlugin(Star):
    def __init__(self, context: Context, config: AstrBotConfig) -> None:
        super().__init__(context)
        self.config = config

    @filter.command("set_interval")
    async def set_interval(self, event: AstrMessageEvent, seconds: int):
        """设置轮询间隔。"""
        self.config["interval"] = seconds
        self.config.save_config()
        yield event.plain_result(f"已设为 {seconds} 秒")
```

`AstrBotConfig` 是 dict 子类，支持 `.get()`/`[]`/`.update()`；**改完必须 `save_config()`** 才落盘。取嵌套值用 `.get("a", {}).get("b", default)`，别假设键一定存在。

## 2. i18n

目录：`<插件根>/.astrbot-plugin/i18n/<locale>.json`（如 `zh-CN.json`、`en-US.json`）。必须是**嵌套 JSON object**，不支持 `"config.x.description"` 这种点号扁平 key。

键的层级：

```json
{
  "metadata": {
    "display_name": "示例插件",
    "short_desc": "一句话",
    "desc": "完整说明"
  },
  "config": {
    "api_key": { "description": "服务密钥", "hint": "在控制台获取" },
    "targets": { "description": "目标会话", "labels": ["A", "B"] },
    "advanced": {
      "description": "高级",
      "items": { "timeout": { "description": "超时（秒）" } }
    }
  },
  "views": {
    "settings": { "title": "设置", "description": "插件设置页" }
  }
}
```

- `object` 分组的子项按 schema 层级继续嵌套；`template_list` 的模板名走 `config.<项>.templates.<模板名>.name`。
- 配置项的 `labels`/`subtitles` 也可翻译，数组逐项对应。
- 有视图时 `views.<name>` 与 `metadata.yaml` 的 `views[].name` 同名（兼容旧键 `pages`）。
- 各 locale 的键集合保持一致，缺键时回退链是「当前语言 → `zh-CN` → `en-US`」。

### 运行时取语言

```python
@filter.command("hello")
async def hello(self, event: AstrMessageEvent):
    """打个招呼。"""
    locale = await self.context.get_locale(event.unified_msg_origin)
    text = "你好" if locale == "zh-CN" else "Hello"
    yield event.plain_result(text)
```

- `get_locale(umo=None)` 是**异步**方法，返回 `zh-CN`/`en-US` 等；省略 `umo` 时取当前消息所在会话，没有消息时取默认配置。旧写法 `self.context.locale(...)` 已改为异步。
- 语言来自会话实际生效的配置（配置文件路由、会话覆盖、消息配置快照），用户在 WebUI「平台与消息 → 系统语言」设置（配置键 `platform_settings.locale`），缺失或不支持时回退 `zh-CN`，与面板界面语言独立。
- 框架只提供语言查询，**回复文案的翻译由插件自己维护**：常用做法是每个 locale 一个 Python 模块或一份 dict，按 `get_locale()` 取用，别在业务代码里堆 `if locale == ...`。
- 视图内文案用 `window.AstrBotPluginView.t("views.settings.save", "Save")`，语言切换时 `bridge.onContext(cb)` 会回调。
- 改完 i18n 文件要**重载插件**才生效。

## 3. 存储

| 需求 | 做法 |
|---|---|
| 少量键值（状态、开关、计数） | `await self.put_kv_data(key, value)` / `await self.get_kv_data(key, default)` / `await self.delete_kv_data(key)`（`Star` 自带 `PluginKVStoreMixin`）。落 SQLite，容量小 |
| 插件自有文件（缓存、导出、下载） | `path = get_astrbot_plugin_data_path()`（`from astrbot.api.util import get_astrbot_plugin_data_path`），在其下建子目录；用 `pathlib.Path` |
| 大量结构化数据 | 自建 SQLite 文件放插件数据目录，或复用 KV 存索引 |
| 配置项 | `_conf_schema.json` + `AstrBotConfig`，见 §1 |

纪律：

- **不要写进插件目录**：插件更新/重装会清空该目录，用户数据随之丢失。
- KV 值要可序列化；二进制大对象不要走 KV，落文件。
- 路径一律 `pathlib.Path` 拼接，不要手拼字符串（Windows 反斜杠与跨平台差异）。
- 卸载插件时框架会删插件数据目录，需要长期保留的数据应提示用户自行导出。
