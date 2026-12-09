# 开发回路与测试

> **基线**：AstrBot 4.30.0（观察 2026-12-01）。宿主只支持 Python >= 3.12，`main.py` 启动时低于 3.12 会直接 `SystemExit`。

## 1. 搭一个宿主

插件不能脱离宿主调试。克隆一份 AstrBot 作为开发宿主：

```bash
git clone https://github.com/AstrBotDevs/AstrBot.git
cd AstrBot
uv sync
uv run main.py
```

宿主起在 `http://localhost:6185`（API 与 WebUI 同端口，6185 是框架默认值），首次启动在 WebUI 里配置模型与平台。宿主目录里与插件相关的几个位置： <!-- portable:ignore-line -->

| 路径 | 用途 |
|---|---|
| `<宿主>/data/plugins/<插件目录>/` | 插件安装位置，加载器只扫这一层 |
| `<宿主>/data/plugin_data/<插件名>/` | 插件自己的数据目录（运行时 `get_astrbot_plugin_data_path()` 指向这里） |
| `<宿主>/data/config/<插件目录名>_config.json` | 插件的配置文件由这里落盘 |
| `<宿主>/astrbot/` | 框架源码，查 API 与行为就看这里 |
| `<宿主>/docs/zh/dev/star/` | 官方文档源码（`plugin-new.md` 新手指南、`guides/` 专题、`plugin-market/` 市场规范） |

## 2. 把插件挂进宿主

不要每次改完手动拷。用目录链接把插件仓挂进 `data/plugins/`，改代码即时可见：

```powershell
# Windows（管理员或已开启开发者模式）
New-Item -ItemType Junction `
  -Path "<宿主根>\data\plugins\astrbot_plugin_xxx" `
  -Target "<插件仓库根>"
```

```bash
# 类 Unix
ln -s <插件仓库根> <宿主根>/data/plugins/astrbot_plugin_xxx
```

宿主里改完代码：WebUI「插件」页点该插件卡片的刷新图标热重载（重跑 `terminate` → 重新导入模块 → `initialize`）。改了 `metadata.yaml`、`_conf_schema.json`、i18n 文件、`views/` 静态资源后同样要重载才生效；i18n 与视图资源不会自动刷新。改框架本身才需要重启宿主。

## 3. 现查版本与 API

不要凭记忆写 API。确认版本与字段的最短路径：

```powershell
# 宿主版本
Select-String -Path <宿主>\astrbot\__init__.py -Pattern '__version__'
Select-String -Path <宿主>\pyproject.toml -Pattern '^version|requires-python'

# 某个装饰器/字段是否还在
Select-String -Path <宿主>\astrbot\core\star\register\star_handler.py -Pattern 'def register_'
Select-String -Path <宿主>\astrbot\core\star\star.py -Pattern '^\s+\w+: '   # StarMetadata 字段
```

阅读顺序：`astrbot/core/star/base.py`（`Star` 本体）→ `star_manager.py`（加载、元数据校验、生命周期调用）→ `register/star_handler.py`（全部装饰器签名）→ `star/context.py`（`Context` 公开方法）→ `api/`（插件可导入的稳定出口）。官方文档看仓库里的 Markdown 原文，与源码冲突时以源码为准。

## 4. 单元测试

插件仓自带 `tests/`，pytest 直跑，不依赖宿主启动：

```
tests/
├── conftest.py       # 造事件桩、临时目录、把插件根加进 sys.path
└── test_handlers.py
```

要点：

- `pytest.ini`/`pyproject.toml` 里设 `asyncio_mode = "auto"`，处理器都是 `async def`，不需要逐条 `@pytest.mark.asyncio`。
- 插件模块用 `importlib.util.spec_from_file_location` 按路径加载，或把插件根的父目录加进 `sys.path` 后用包名导入——**但这样会掩盖绝对导入错误**，所以宿主内模拟加载（§5）不能省。
- `AstrMessageEvent` 用桩对象代替：只需实现被测代码真正调用的方法（`get_message_str`、`plain_result`、`chain_result`、`get_sender_id`、`is_admin`…），用 `SimpleNamespace` + 少量 `async def` 即可；不要在单测里连真实平台。
- 对外部 HTTP 与模型调用打桩，测试断言返回的图片/文本/异常文案，不联网。
- 纯逻辑（参数解析、配置归一化、路径拼接、模板渲染）优先抽成不依赖 `event` 的函数再测——这是能被单测覆盖的部分，也是回归最值钱的部分。

## 5. 宿主内模拟加载

单测绿了不代表宿主能加载。用一个脚本按宿主的模块路径导入一次，能在秒级发现四类致命错误：绝对导入、装饰器参数类型不符、模块级副作用（连网/读文件）、`metadata.yaml` 与类不匹配。

```python
import importlib
import sys

sys.path.insert(0, "<宿主根>")  # 宿主根，如 AstrBot 仓库根
module = importlib.import_module("data.plugins.astrbot_plugin_xxx.main")

from astrbot.api.star import Star          # noqa: E402
from astrbot.core.star.star import star_map  # noqa: E402

plugin_cls = next(
    (v.star_cls for v in star_map.values() if v.module_path == module.__name__),
    None,
)
assert plugin_cls is not None and issubclass(plugin_cls, Star), "没有 Star 子类"
print("loaded:", plugin_cls, "log logger:", plugin_cls.logger)
```

插件目录名里的点、连字符会破坏模块路径，这也是「目录名与 `name` 建议全小写下划线」的实际原因。

`scripts/check_plugin.py` 覆盖静态部分（元数据字段与 `category`、schema 类型白名单、禁用 `requests` 与 `import logging`、相对导入、`.gitignore`、交互与视图 ID 前缀、视图声明与 `views/<name>/index.html` 入口、i18n 视图键交叉核对等）；模拟加载与真实收发属于人工验收，仍要做一遍。

## 6. 常见故障对照

| 现象 | 原因与处理 |
|---|---|
| 插件列表里没有 | 目录缺 `main.py` 且无同名 `.py`（加载器直接跳过）；或模块里没有 `Star` 子类；看宿主日志里的 `skipping it` / 导入异常 |
| 加载报 `ModuleNotFoundError` | 用了绝对导入（`from utils import x`），改成 `from .utils import x` |
| 加载报装饰器 `TypeError` | 装饰器参数与宿主签名不符，逐条对照 `register/star_handler.py` |
| 插件显示但命令无响应 | 命令没被唤醒（WebUI 的唤醒前缀/`wake_prefix` 配置）；或被 `permission_type` 过滤掉；或处理器抛错被 `on_plugin_error` 吞掉，查日志 |
| 提示版本不支持 | `metadata.yaml` 的 `astrbot_version` 是硬门禁，宿主会抛 `PluginVersionUnsupportedError` 并拒绝加载 |
| 配置项不显示 | `_conf_schema.json` 的 `type` 不在白名单（`string`/`text`/`int`/`float`/`bool`/`file`/`list`/`dict`/`object`/`template_list`）；或 `invisible: true` |
| 配置改了不生效 | 需热重载插件；schema 键名与代码里读的键名不一致 |
| 中文界面还是英文 | i18n 文件结构不是嵌套 object（禁点号扁平 key），或键名层级不对；改完要重载 |
| logo 不显示 | 文件名必须是 `logo.png` 放在插件根，1:1 比例 |
| 插件视图打不开 | `views/<name>/index.html` 不存在；`name` 含非法字符；`views` 声明与目录名不一致（见 `plugin-views.md`） |
| 依赖缺失 | 有第三方 import 但没有 `requirements.txt`，或没在宿主 venv 里装 |
