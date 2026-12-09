# 命令、过滤器与消息收发

> **基线**：AstrBot 4.30.0（观察 2026-12-01）。签名取自 `astrbot/core/star/register/star_handler.py`、`astrbot/core/platform/astr_message_event.py`。

## 1. 命令

```python
from astrbot.api.event import AstrMessageEvent, filter


class MyPlugin(Star):
    @filter.command("pic", alias={"图", "看图"})
    async def pic(self, event: AstrMessageEvent, count: int = 1) -> None:
        """按数量返回图片。

        Args:
            count: 张数，缺省 1。
        """
        yield event.plain_result(f"生成 {count} 张")
```

- `command_name` 是主名，`alias` 是 `set`，用于同一命令的多语言别名；都匹配后移除开头命令词再解析参数。
- **参数注入**：`event` 之后的形参由框架按签名解析——有注解的按类型转换（`int`、`float`、`str`、`bool`），有默认值的即缺省值（可省略）；参数个数不够时框架按 `validate_and_convert_params` 的规则给出本地化报错并终止本次调用，不会进入你的函数。前两个参数位固定是 `self` 与 `event`。
- 不注解也不给默认值的形参会被当作必填，缺失即报错；想拿原始整串就用 `event.get_message_str()` 自己切。
- `desc=` 覆盖 docstring 作为详情页说明。
- **必须写 docstring**：插件详情页「插件行为」展示它。

### 命令组

```python
@filter.command_group("note")
def note(self):
    """笔记管理。"""


@note.command("add")
async def note_add(self, event: AstrMessageEvent, text: str = ""):
    ...


@note.group("list")
def note_list(self):
    ...


@note_list.command("all")
async def note_all(self, event: AstrMessageEvent):
    ...
```

命令组本身不处理消息，只承载层级；`register_command` 收到子命令时会把子命令挂到父组上，父组在唤醒阶段接管匹配。

### 正则

```python
@filter.regex(r"^打卡$")
async def checkin(self, event: AstrMessageEvent):
    ...
```

正则匹配的是整条消息（唤醒后），与命令互斥使用；复杂抽取优先用命令 + 参数注入。

## 2. 过滤器

```python
from astrbot.api.event import filter
from astrbot.core.star.filter.event_message_type import EventMessageType
from astrbot.core.star.filter.permission import PermissionType
from astrbot.core.star.filter.platform_adapter_type import PlatformAdapterType


@filter.permission_type(PermissionType.ADMIN)
@filter.event_message_type(EventMessageType.GROUP_MESSAGE)
@filter.platform_adapter_type(PlatformAdapterType.AIOCQHTTP | PlatformAdapterType.TELEGRAM)
@filter.command("kick")
async def kick(self, event: AstrMessageEvent):
    ...
```

- `EventMessageType`：`GROUP_MESSAGE`、`PRIVATE_MESSAGE`、`OTHER_MESSAGE`、`ALL`。
- `PermissionType`：`ADMIN`（全局管理员）、`MEMBER`、`GROUP_ADMIN`（群内管理员或全局管理员）、`SHARED_GROUP_ADMIN`（群内管理员，或该会话已做会话隔离）。**没有 `ALL`**——不加 `permission_type` 就是所有人可用。`PermissionTypeFilter(permission_type, raise_error=True)`，`raise_error` 决定无权限时是否抛出提示并终止事件。
- `platform_adapter_type` 可按位或组合多个平台。
- `custom_filter`：自定义 `CustomFilter` 子类，`filter(event, cfg)` 返回 bool；命令组上可加组级过滤。

## 3. 平台标识

`support_platforms` 与 `platform_adapter_type` 用的是同一套平台名（`ADAPTER_NAME_2_TYPE` 的 key，共 20 个）：

`aiocqhttp`、`qq_official`、`qq_official_webhook`、`telegram`、`wecom`、`wecom_ai_bot`、`lark`、`dingtalk`、`discord`、`slack`、`kook`、`vocechat`、`weixin_official_account`、`weixin_oc`、`satori`、`misskey`、`line`、`matrix`、`mattermost`、`webchat`。

`support_platforms` 只影响详情页展示，不参与加载；写错不会报错，但会误导用户，取值必须来自上表。

## 4. 收到消息时能拿到什么

`AstrMessageEvent` 公开方法（`astr_message_event.py`）：

| 方法/属性 | 说明 |
|---|---|
| `get_message_str()` | 纯文本内容（已去命令词时是参数部分，取决于调用点） |
| `get_message_outline()` | 带 @、图片等占位的摘要串 |
| `get_messages()` | 消息链组件列表（要挑图片等组件就遍历它做 `isinstance` 判断） |
| `get_sender_id()` / `get_sender_name()` | 发送者 |
| `get_group_id()` | 群号，私聊为空串 |
| `get_self_id()` | 机器人自身 ID |
| `get_platform_name()` / `get_platform_id()` | 平台名与实例 ID |
| `unified_msg_origin`（属性） | 会话统一标识 `平台ID:消息类型:会话ID`，发消息、配置、等待器的通用键 |
| `session_id`（属性） | 会话 ID |
| `get_message_type()` | `MessageType.GROUP_MESSAGE` / `FRIEND_MESSAGE` / `OTHER_MESSAGE` |
| `is_private_chat()` / `is_admin()` / `is_wake_up()` | 快捷判定 |
| `set_extra(k, v)` / `get_extra(k=None, default=None)` / `clear_extra()` | 事件内跨处理器传值（同一次事件生命周期） |
| `track_temporary_local_file(path)` / `cleanup_temporary_local_files()` | 登记事件产生的临时文件，事件结束自动删 |
| `plain_result(text)` / `image_result(url_or_path)` / `chain_result(chain)` | 构造结果，`yield` 或 `return` 出去 |
| `send(MessageChain)` | 立即发送（不经过结果聚合） |
| `react(emoji)` | 加表情回应（仅部分平台） |
| `request_llm(prompt=..., ...)` | 请求走一遍 LLM，把结果作为本条事件的回复 |
| `stop_event()` / `continue_event()` / `is_stopped()` | 终止或放行事件传播到后续处理器 |
| `should_call_llm(bool)` | 是否触发默认 LLM 回复（命令默认不触发） |
| `get_group(group_id=None)` | 拉群信息对象（昵称、成员等） |
| `view_result(...)` / `get_ui_interaction()` / `get_button_interaction()` | 插件视图卡片与按钮交互，见 `plugin-views.md` |

## 5. 发消息

两种写法等价，`yield` 更适合多次输出：

```python
async def handler(self, event: AstrMessageEvent):
    yield event.plain_result("第一段")
    yield event.chain_result([At(qq=event.get_sender_id()), Plain("第二段")])
```

组件从 `astrbot.api.message_components` 导入，类名与 `ComponentType` 一一对应：`Plain`、`Image`、`At`、`AtAll`、`Face`、`Record`、`Video`、`File`、`Reply`、`Forward`、`Node`、`Nodes`、`Json`、`Poke`、`Music`、`Location`、`Share`、`Dice`、`RPS`、`Button`、`ActionRow`、`InteractiveView`、`UIInteraction`。`MessageChain` 从 `astrbot.api.event` 导入。

要点：

- **平台差异**：`At`/`AtAll`/`Face` 只在部分平台有效；微信类平台对主动消息、按钮、卡片有额外限制。不确定时就退化成 `Plain` 文本，配合 `fallback_text`（见 §6）。
- 图片优先给 URL 或绝对路径；本地文件用完登记 `track_temporary_local_file`，或放 `get_astrbot_plugin_data_path()` 下自行回收。
- 需要流式输出时用 `event.send_streaming(...)`，只对支持流式的 provider 有意义。
- 命令里默认不会自动触发 LLM 回复；想让命令结果再过一遍模型用 `event.request_llm(prompt=...)` 或 `event.should_call_llm(True)`。
- 一个处理器链里可以多次 `yield`，多条消息按顺序发；`event.stop_event()` 之后后续处理器不再执行。

## 6. 交互按钮

```python
from astrbot.api.message_components import ActionRow, Button, Plain
from astrbot.core.message.components import ButtonInteraction


@filter.command("vote")
async def vote(self, event: AstrMessageEvent):
    yield event.chain_result([
        Plain("请选择："),
        ActionRow(
            buttons=[
                Button(
                    id="my_plugin_vote_yes",
                    label="赞成",
                    action=Button.CallbackAction(data={"vote": "yes"}),
                ),
                Button(
                    id="my_plugin_vote_no",
                    label="反对",
                    action=Button.CallbackAction(data={"vote": "no"}),
                ),
            ],
            fallback_text="请回复「赞成」或「反对」",
            action_timeout=600,
        ),
    ])


@filter.button_action("my_plugin_vote_yes")
async def on_yes(self, event: AstrMessageEvent):
    """投票：赞成。"""
    interaction: ButtonInteraction | None = event.get_button_interaction()
    if interaction:
        self._record(event.get_sender_id(), interaction.data)
    yield event.plain_result("已记录赞成票")
```

- `Button` 必填 `id`、`label`、`action`：`action=Button.CallbackAction(data=...)` 表示回调（`data` 必须是可 JSON 序列化的值），`action=Button.UrlAction(url=...)` 表示跳转链接。`style` 取 `Button.Style` 里的枚举值。
- `ActionRow(fallback_text=...)` 给不支持按钮的平台（或超时后）用的文字回退，务必写；`action_timeout` 是回调有效期（秒），从首次渲染开始计。
- 按钮 ID 加插件名前缀，避免与其他插件撞车；`button_action` 不传 ID 时匹配本插件全部按钮。
- 收到按钮事件时 `event.is_button_interaction()` 为真，`get_button_interaction()` 给出 `action_id`/`data`/`interaction_id`/`source_message_id`。
- 按钮回调与插件视图的 `@filter.ui_action` 是两套独立机制，不要混用同一个 ID。

## 7. 会话等待（多轮对话）

```python
from astrbot.core.utils.session_waiter import SessionController, session_waiter


@filter.command("form")
async def form(self, event: AstrMessageEvent):
    @session_waiter(timeout=60)
    async def waiter(controller: SessionController, ev: AstrMessageEvent):
        text = ev.get_message_str()
        if text == "退出":
            controller.stop()
            await ev.send(ev.chain_result([Plain("已取消")]))
            return
        self._save(text)
        controller.keep(timeout=60, reset_timeout=True)

    try:
        await waiter(event)
    except TimeoutError:
        yield event.plain_result("超时，已取消")
    except Exception as exc:            # 等待器内抛出的异常会传到这里
        self.logger.error("表单中断：%s", exc)
        yield event.plain_result("已中断")
```

- `session_waiter(timeout=30, record_history_chains=False)` 装饰的 `async def(controller, event)` 变成等待器；`await waiter(event)` 即进入等待，超时抛 `TimeoutError("等待超时")`。
- 会话标识默认取 `event.unified_msg_origin`。要自定义匹配范围，调用时传第二个参数：`await waiter(event, MySessionFilter())`，`MySessionFilter` 继承 `SessionFilter` 并实现 `filter(event) -> str`。
- `controller.keep(timeout, reset_timeout=True)`：重置计时继续等；`reset_timeout=False` 时在剩余时间上累加（可传负值缩短）。`timeout <= 0` 立即结束。
- `controller.stop(error=None)`：结束等待；带 `error` 时 `await waiter(...)` 处收到该异常。
- `controller.get_history_chains()` 取等待期间的历史消息链（需 `record_history_chains=True`，深拷贝）。
- 同一 `session_id` 同时只允许一个等待器（内部有锁与 `USER_SESSIONS` 表）；插件 `terminate()` 时要停掉残留等待器，否则重载后旧等待器仍挂在表里。

## 8. 常见坑

- **唤醒前缀**：WebUI 里配了唤醒前缀时，命令必须先带前缀；测试时命令没反应先查这里。
- `event.get_message_str()` 在不同阶段含义不同（命令处理器里已剥掉命令词），要原始整条用 `event.message_obj.message_str`（非公开）或 `get_messages()` 自行拼——优先依赖公开方法。
- `set_extra` 只在同一次事件内有效，跨事件用 KV 存储。
- 私聊 `get_group_id()` 返回空串而非 `None`，判空即可。
- 多个处理器匹配同一消息时都会执行，注意幂等；需要唯一响应时用 `stop_event()`。
