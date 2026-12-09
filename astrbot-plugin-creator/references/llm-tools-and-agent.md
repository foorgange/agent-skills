# LLM 工具、钩子与 Agent

> **基线**：AstrBot 4.30.0（观察 2026-12-01）。工具与 Agent 的公开出口已迁到 `astrbot.api` 与 `astrbot.api.agents`，示例取自宿主 `docs/zh/dev/star/guides/ai/`。

## 1. 给模型加工具：三种方式

### 方式一：`@filter.llm_tool` 装饰方法（推荐）

```python
@filter.llm_tool(name="get_weather")   # 不填 name 时用函数名
async def get_weather(self, event: AstrMessageEvent, location: str):
    """获取指定地点的天气。

    Args:
        location(string): 地点名称，例如「福州」
    """
    yield event.plain_result(f"{location}：晴，25℃")
```

规则由框架从 **docstring** 解析，不读函数签名：

- `Args:` 段是必需的，每条写成 `参数名(类型): 描述`；缺 `Args:` 或格式不符时参数 schema 为空，模型传入的实参会被静默丢弃，函数随后因缺参报错。
- 类型限 `string`、`number`、`object`、`boolean`、`array`；`array` 可指定子类型 `array[string]`。
- 不支持 `parameters=` 显式传 schema（会被忽略）。要精确控制 schema 就用方式二。
- 返回用 `yield event.plain_result(...)` 或 `return` 字符串；返回内容会被模型看到并可能复述。

### 方式二：`FunctionTool` 子类 + `add_llm_tools`

```python
from pydantic import Field
from pydantic.dataclasses import dataclass

from astrbot.api import FunctionTool, ToolExecResult
from astrbot.api.agents import AstrAgentContext, ContextWrapper


@dataclass
class BilibiliTool(FunctionTool[AstrAgentContext]):
    name: str = "bilibili_videos"
    description: str = "搜索 B 站视频。"
    parameters: dict = Field(
        default_factory=lambda: {
            "type": "object",
            "properties": {
                "keywords": {"type": "string", "description": "搜索关键词"},
            },
            "required": ["keywords"],
        },
    )

    async def call(
        self, context: ContextWrapper[AstrAgentContext], **kwargs
    ) -> ToolExecResult:
        return "1. 视频标题：…"
```

注册：在 `__init__` 里 `self.context.add_llm_tools(BilibiliTool(), ...)`。运行时开关用 `self.context.activate_llm_tool(name)` / `deactivate_llm_tool(name)`，异步场景用对应的 `_async` 版本。

`ToolExecResult` 是 `str | MessageChain | ...` 的联合类型：返回字符串最省事；要让工具直接给用户发图/文件时返回消息链。

不要用已弃用的 `context.register_llm_tool()`（`func_args` 必须是字典列表，传字符串列表会 `AttributeError`）。

### 方式三：MCP 服务

接入 MCP 服务后工具自动进工具表，工具名为 `mcp__<服务名>__<工具名>`。插件里按这个名字 `activate_llm_tool` / 引用。

## 2. 工具的工程纪律

- **描述里不写死默认值**：写「数量，缺省 20」模型会给你传 20，即使上下文里是别的。默认值放代码里。
- **返回值只放模型需要的东西**：模型会复述返回值。成功给一句确认短语，失败给固定短语；路径、堆栈、原始 JSON 只进 `self.logger`。
- **异常自己接住**：工具抛异常会中断这一轮 turn，用户看到的是框架的通用错误。`try/except` 后返回可读的成功/失败文案，细节进日志。
- **耗时操作设超时**：`tool_loop_agent(tool_call_timeout=...)` 控制单次工具调用上限；自己的 HTTP 请求也要带超时。
- **幂等**：模型可能用相同参数重试，写操作要能识别重复。

## 3. 钩子

```python
from astrbot.core.agent.message import TextPart
from astrbot.core.provider.entities import ProviderRequest


@filter.on_llm_request()
async def add_context(self, event: AstrMessageEvent, req: ProviderRequest):
    """在用户消息后追加一段本轮有效的情境提醒。"""
    req.extra_user_content_parts.append(TextPart(text="当前时间：…").mark_as_temp())
```

`ProviderRequest` 关键字段（`astrbot/core/provider/entities.py:197`）：

| 字段 | 说明 |
|---|---|
| `prompt` | 本轮用户提示词 |
| `system_prompt` | 系统提示词（人格等），可改 |
| `contexts` | OpenAI 格式历史消息列表，可直接增删 |
| `extra_user_content_parts` | 追加在用户消息后的内容块列表，每项是 `ContentPart`（`TextPart`/`ImagePart`…），`.mark_as_temp()` 表示只本轮生效 |
| `func_tool` | 本轮可用工具集（`ToolSet`），可增删工具 |
| `session_id` / `conversation` / `model` | 会话标识、对话对象、模型名 |
| `image_urls` / `audio_urls` | 附图与音频 |

纪律：

- **不要在 `system_prompt` 里追加每轮变化的内容**（时间戳、随机数、用户昵称）：系统提示词是提示词缓存的前缀，一变整段缓存失效，成本和延迟都会上去。动态内容用 `extra_user_content_parts`。
- 只本轮有效的内容块加 `.mark_as_temp()`，否则会进历史。
- 修改 `contexts` 要遵守 OpenAI 消息格式（`role` + `content`），别插入自定义键。

其余钩子：

| 钩子 | 时机 | 能做什么 |
|---|---|---|
| `@filter.on_llm_response()` | 模型返回后 | 改 `resp.completion_text`、撤销结果 |
| `@filter.on_decorating_result()` | 结果即将下发 | 拿到 `event.get_result()` 改消息链（加头像、加水印、做 t2i） |
| `@filter.after_message_sent()` | 消息已发出 | 记录、统计、后续动作 |
| `@filter.on_waiting_llm_request()` | 进入等待模型状态 | 打「正在思考」提示等 |
| `@filter.on_using_llm_tool()` / `on_llm_tool_respond()` | 工具调用前后 | 审计、注入参数、拦改结果 |
| `@filter.on_agent_begin()` / `on_agent_done()` | Agent 一轮开始/结束 | 会话级状态管理 |

钩子不是过滤器：它们不拦消息，按注册顺序对每次请求/结果执行。

## 4. 在现有会话里跑一轮 Agent（4.30 起）

```python
from astrbot.api.agents import PlainInput, TurnStatus, chain_from_content

run = await self.context.agent.run_turn(
    umo=event.unified_msg_origin,
    input_message=[PlainInput(text="视频分析已完成，请向用户简要说明结果。")],
)
result = await run.result()
if result.status == TurnStatus.COMPLETED:
    self.logger.info("turn 完成，步数 %s", result.metrics.steps)
```

- `run_turn()` 提交即返回，不阻塞；`await run.result()` 等待执行、历史保存与输出处理完成。**框架默认会把回复发给用户**，插件不要再发 `result.text`。
- 沿用该会话的人格、历史、工具、skills 与 Agent hooks，不必自己构造事件或 runner。用 `conversation_id=` 指定该 `umo` 下的一段已有对话，省略则用当前对话。
- 同一 session 的 turn 串行执行；`await run.cancel()` 取消，取消「等待结果」不会停止 turn。
- `metadata={...}` 把业务标记传给已有钩子，钩子里用 `event.get_extra("agent_metadata", {})` 读；键要用插件自己的命名空间、值要 JSON 兼容；metadata 不进提示词与历史，默认 `{}`，不继承。
- 不想让它自动发消息：`send_to_user=False`，然后 `async for ev in run.events()` 收 `output.ready`（payload 含 `target_umo`、`source`（`tool`/`reply`）、`content` 有序组件元组），自己处理后用 `self.context.send_message(output.target_umo, chain_from_content(output.content))` 发送。
- `run.events()` 可多读者重放，事件类型：`text.delta`、`reasoning.delta`、`message.completed`、`output.ready`、`tool.started/progress/finished/rejected`、`request.started/finished`、`usage.updated`（累计值，替换不累加）、`turn.started/prepared/finished`。
- `run.follow_up(input_message=[...])` 在该对话里排队下一轮并继承输出策略；`run.steer(input_message=[...])` 给正在跑的 turn 追加输入（拒绝返回 `None`，接受返回 `InputReceipt`，`await` 回执得到是否已消费）。
- `session = await run.get_session()` 取最新会话快照（`state` 为 `idle`/`queued`/`running`/`closed`，另有 `ref`、`pending_turn_count`、`active_turn_id`）。
- 权限：框架按 `source_event` 或当前活跃的同 UMO 事件判定；没有来源事件的后台调用按 member 权限处理；来源事件与目标 UMO 不一致会报错。
- 不要在某个 turn 的工具里等待同 session 的排队 turn，会互相等待。

## 5. 自建 Agent 流程

自己配模型、提示词、工具时用 `tool_loop_agent()`：

```python
prov_id = await self.context.get_current_chat_provider_id(event.unified_msg_origin)
resp = await self.context.tool_loop_agent(
    event=event,
    chat_provider_id=prov_id,
    prompt="搜索一下 B 站上关于 AstrBot 的视频。",
    system_prompt="你是检索助手，只返回结构化结果。",
    tools=ToolSet([BilibiliTool()]),
    max_steps=30,
    tool_call_timeout=60,
)
yield event.plain_result(resp.completion_text)
```

多 Agent 用 agent-as-tool：定义若干 `FunctionTool` 子类，各自的 `call()` 里再调 `ctx.tool_loop_agent(...)` 跑子任务，主 Agent 的工具集里放一个「分派」工具决定调用谁。参考实现见宿主 `docs/zh/dev/star/guides/ai/agent.md` 的 `SubAgent1`/`AssignAgentTool` 例子。

## 6. 用决策模型做结构化选择

不需要完整对话，只要「从 N 个选项里挑一个」时，直接问模型并解析：

```python
prov = self.context.get_using_provider()
resp = await prov.text_chat(
    system_prompt="你只输出编号，不要解释。",
    prompt=f"候选：{options}\n用户输入：{text}\n选出最匹配的编号。",
)
choice = resp.completion_text.strip()
```

- 异步场景用 `await self.context.get_using_provider_async()`（或按会话 `get_using_provider_async(umo)`）。
- 输出不可靠：加格式约束 + 解析失败兜底（退回关键词匹配或默认项），不要把模型输出直接当索引。
- 这类判断应当 fail-closed：解析不出来就走保守分支。

## 7. 导入路径

| 需要 | 从哪导入 |
|---|---|
| `FunctionTool`、`ToolSet`、`ToolExecResult`、`logger` | `from astrbot.api import ...` |
| `AstrAgentContext`、`ContextWrapper`、`PlainInput`、`TurnStatus`、`chain_from_content`、`RuntimeEvent` 等 Agent 类型 | `from astrbot.api.agents import ...` |
| `ProviderRequest`、`Provider` 等 provider 类型 | `astrbot.core.provider.entities` / `astrbot.api.provider` |
| `TextPart` 等消息内容块 | `astrbot.core.agent.message` |

4.30 之前的 `astrbot.core.agent.tool`、`astrbot.core.agent.run_context`、`astrbot.core.astr_agent_context` 仍可用，新代码走上表的新出口。
