# 骨架、metadata 与生命周期

> **基线**：AstrBot 4.30.0（观察 2026-12-01）。字段与行为取自宿主源码；框架改动后先按 `dev-loop-and-testing.md` 的现查方法复核。

## 1. 目录骨架

`assets/plugin-skeleton/` 是本技能维护的最小可跑骨架，拷成 `<插件目录名>` 后逐项改名：

```
astrbot_plugin_xxx/
├── metadata.yaml            # 唯一权威元数据，市场与加载器都读它
├── main.py                  # 入口，必须叫 main.py（或与目录同名的 .py）
├── _conf_schema.json        # 配置 schema，可省略
├── requirements.txt         # 有第三方依赖才建
├── .gitignore               # data/ .venv/ __pycache__/
├── logo.png                 # 可选，1:1，推荐 256×256，文件名固定
├── .astrbot-plugin/i18n/
│   ├── zh-CN.json
│   └── en-US.json
├── views/                   # 可选，插件可视化界面，见 plugin-views.md
│   └── <视图名>/index.html
└── skills/                  # 可选，随插件分发的技能，见 §6
```

加载器只在 `<data>/plugins/<目录>/` 这一层找插件：既没有 `main.py` 又没有 `<目录名>.py` 的目录被静默跳过（`astrbot/core/star/star_manager.py` 的 `_get_plugin_module_path`）。插件目录名建议 `astrbot_plugin_` 前缀、全小写、无空格，与 `metadata.yaml` 的 `name` 一致，便于用户识别。

## 2. metadata.yaml

```yaml
name: astrbot_plugin_xxx        # 必填，合法 Python 标识符，市场主键之一
display_name: 示例插件           # 可选，WebUI 与市场展示名，缺省用 name
author: your_name               # 必填
desc: 一句话说明插件做什么        # 必填，插件卡片副标题
short_desc: 更短的一句           # 可选，市场卡片用
version: 0.1.0                  # 必填，语义化版本
repo: https://github.com/you/astrbot_plugin_xxx   # 上架必填，HTTPS GitHub 仓库
logo: logo.png                  # 可选；也支持 <插件目录>/logo.png 自动识别
```

| 字段 | 必需 | 加载器行为 |
|---|---|---|
| `name` | 是 | 与 `author` 组成 `plugin_id`（`f"{author}/{name}"` 小写）；须是合法 Python 标识符，否则重名/导入都有麻烦 |
| `desc` | 是 | 缺失时回退读 `description`；新插件只写 `desc` |
| `version` | 是 | 市场版本检测、更新提示、详情页都读它。**不要在其他文件再维护一份版本号** |
| `author` | 是 | 市场主键之一，须与市场记录一致 |
| `repo` | 上架必需 | 懒加载用，用于「未安装插件」详情与市场校验 |
| `display_name` | 否 | WebUI 显示名，支持 i18n 覆盖 |
| `short_desc` | 否 | 市场卡片短描述 |
| `logo` | 否 | 相对插件根的文件名；插件根下名为 `logo.png` 时无需声明 |
| `category` | 否 | 市场归类，取值 `utility`/`ai_context`/`entertainment`/`game`/`media`/`productivity`/`integration`/`platform_adapter`/`provider_adapter`/`other`。源码里 loader 不读它，运行时零效果；不填就不写 |
| `support_platforms` | 否 | 只进详情页展示、不参与加载。取值必须是 `ADAPTER_NAME_2_TYPE` 的 key，见 `handlers-filters-and-messages.md` §3 |
| `astrbot_version` | 否 | 硬门禁：PEP 440 区间字符串（如 `">=4.30.0"`、`"~=4.30"`、`">=4.16,<5"`），不加 `v` 前缀。加载、重载、安装三处都校验，不满足即拒绝加载并给用户提示；空值放行。只想提醒用户时不要用它，改用运行时 `self.logger.warning` |
| `contributors` | 否 | 列表，每项 `{name: ..., contact: {email: ..., homepage: ...}}`；`contact` 只认这两个键 |
| `links` | 否 | 任意 `键: URL` 映射，展示在详情页；代码不校验协议 |
| `funding` | 否 | 放在 `links` 下：`funding: {github: user, afdian: ..., custom: [{name, url}]}`；平台键只认 `github`/`afdian`/`open_collective`/`buy_me_a_coffee`/`patreon`/`ko_fi` + `custom` 列表 |
| `views` | 否 | 插件可视化界面声明，见 `plugin-views.md` |

`updater.py` 侧另有一套硬校验：`PLUGIN_METADATA_REQUIRED_FIELDS = ("name", "desc", "version", "author")`，元数据文件上限 1 MiB。CI 拒收通常就卡在这几条。

## 3. 插件类与生命周期

```python
from astrbot.api import logger            # 可选：模块级日志
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Context, Star


class MyPlugin(Star):
    def __init__(self, context: Context, config: dict | None = None) -> None:
        super().__init__(context)
        self.config = config or {}

    async def initialize(self) -> None:
        """插件被启用时执行一次：读配置、建连接、注册定时任务。"""

    async def terminate(self) -> None:
        """插件被禁用、重载或宿主退出时执行：关闭连接、保存状态。"""
```

- **必须有 `Star` 子类**。`Star.__init_subclass__` 把子类登记进 `star_map`/`star_registry`，加载器据此判定「这是插件」。旧式回退（类名以 `Plugin` 结尾、或类名等于 `Main`）只在没有 `Star` 子类时生效，新插件不要依赖。
- `__init__` 接收 `(context, config)`；`config` 是 `AstrBotConfig`（dict 子类，带 `save_config()`），无 `_conf_schema.json` 时为 `{}`。
- `initialize()` 在插件启用时调用，`terminate()` 在禁用/重载/退出时调用。两者都是可选钩子，签名固定无参。
- **不要定义 `__del__`**。`star_manager.py` 的 `_terminate_plugin` 是 `if "__del__" in star_cls.__dict__: ... elif "terminate" in star_cls.__dict__: await terminate()`——自定义 `__del__` 会顶掉 `terminate()`，清理逻辑失效。
- `self.context` 是 `Context`，公开方法表见 `llm-tools-and-agent.md` 与 `handlers-filters-and-messages.md`。
- `self.name` 是 loader 写入的插件名；`self.logger` 是按插件名独立的 logger（前缀 `astrbot.plugin.<插件名>`），WebUI 插件配置弹窗可单独调等级。
- `self.config` 不是框架自动赋值的属性，要在 `__init__` 里自己接。

## 4. 注册装饰器全表

全部从 `from astrbot.api.event import filter` 取，`@filter.xxx` 装饰插件类的方法：

| 装饰器 | 用途 | 关键参数 |
|---|---|---|
| `command` | 注册命令 | `command_name`、`sub_command`、`alias`（`set`，同一命令的多语言别名）、`desc`（覆盖 docstring） |
| `command_group` | 命令组分隔 | `group_name`、`desc` |
| `regex` | 正则匹配整条消息 | `regex`、`desc` |
| `event_message_type` | 按消息类型过滤 | `EventMessageType.GROUP_MESSAGE`/`PRIVATE_MESSAGE`/`ALL` |
| `permission_type` | 按权限过滤 | `PermissionType.ADMIN`/`MEMBER`/`GROUP_ADMIN`/`SHARED_GROUP_ADMIN` |
| `platform_adapter_type` | 按平台过滤 | `PlatformAdapterType` 成员，可位或组合 |
| `custom_filter` | 自定义过滤 | 自己写 `CustomFilter` 子类 |
| `llm_tool` | 注册 LLM 可调用工具 | `name`（省略时取函数名）、`desc` |
| `on_llm_request` | 请求模型前钩子（可改 prompt/上下文） | 无参 |
| `on_llm_response` | 模型返回后钩子 | 无参 |
| `on_decorating_result` | 发送前改结果（可加工消息链） | 无参 |
| `after_message_sent` | 消息发出后钩子 | 无参 |
| `on_waiting_llm_request` | 进入等待模型状态时钩子 | 无参 |
| `on_using_llm_tool` | 框架要调用某个工具时钩子 | 无参 |
| `on_llm_tool_respond` | 工具返回后钩子 | 无参 |
| `on_agent_begin` / `on_agent_done` | Agent 开始/结束钩子 | 无参 |
| `on_astrbot_loaded` | 宿主启动完成 | 无参 |
| `on_platform_loaded` | 平台适配器加载完成 | 无参 |
| `on_plugin_loaded` / `on_plugin_unloaded` | 其他插件加载/卸载 | 无参 |
| `on_plugin_error` | 插件处理器抛错 | 无参 |
| `button_action` | 交互按钮回调 | 按钮 ID 过滤 |
| `ui_action` | 插件视图卡片交互回调 | `action_id`，省略则匹配本插件全部视图动作 |

`agent` 不在 `filter` 里：`from astrbot.api import agent` 后用 `@agent(...)`，见 `llm-tools-and-agent.md`。

处理器签名：命令、正则、消息类处理器为 `async def h(self, event: AstrMessageEvent, ...)`；钩子按各自的约定签名（如 `on_llm_request(self, event, req: ProviderRequest)`）。参数名与框架注入的键名对齐，详见各专题篇。

**处理器方法必须有 docstring**：插件详情页「插件行为」直接展示它，缺了会显示「无描述」。需要覆盖时用装饰器的 `desc=`。

## 5. 代码风格与硬边界

- **相对导入**：`from .utils import x`。绝对导入在宿主里会 `ModuleNotFoundError`（插件不是包级顶层模块），而本地 pytest 常因 `sys.path` 设置掩盖这个错误。
- **异步优先**：HTTP 用 `aiohttp`/`httpx`，禁止 `requests`（阻塞事件循环）。第三方依赖写进 `requirements.txt`。
- **持久化落 `data/`**：KV 用 `put_kv_data`/`get_kv_data`/`delete_kv_data`；文件用 `astrbot.api.util.get_astrbot_plugin_data_path()` 下的目录。插件目录只读。
- **日志**：`self.logger` 或 `from astrbot.api import logger`，禁止 `import logging`、`logging.getLogger(__name__)`。
- **格式化**：`ruff format .` + `ruff check .`，配置跟随宿主 `pyproject.toml`；Google 风格 docstring（`Args:`/`Returns:`/`Raises:`）。
- **`.gitignore`**：至少 `data/`、`.venv/`、`__pycache__/`、`*.pyc`、本地配置文件。

## 6. 随插件分发的技能（`skills/`）

插件可在根目录放 `skills/`，把能力说明作为「技能」暴露在 WebUI 的「插件 → 技能」里（只读展示，可启用/禁用，不能编辑删除）：

- 单个技能：`skills/SKILL.md`，技能名取插件目录名。
- 多个技能：`skills/<技能名>/SKILL.md`，每个子目录一个技能。
- 宿主启动时扫描并挂到 Agent 的工具提示里；改了要重载插件。

## 7. 平台适配器

新增消息平台适配器时，继承 `astrbot.core.platform.platform.Platform`，用装饰器声明类型：

```python
from astrbot.core.star.filter.platform_adapter_type import PlatformAdapterType
from astrbot.core.star.register import register_platform_adapter_type


class MyPlatformAdapter(Platform):
    @register_platform_adapter_type(PlatformAdapterType.XXX)
    async def my_adapter(self, event: AstrMessageEvent) -> None:
        ...
```

`register_platform_adapter_type(platform_adapter_type: PlatformAdapterType, **kwargs)` 是装饰器，不是 `Context` 方法；适配器能力位（如是否支持交互卡片 `support_ui_interaction`）决定插件的高级消息能不能下发到该平台。
