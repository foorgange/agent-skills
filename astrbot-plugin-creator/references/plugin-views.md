# 插件可视化视图（views / Bridge / Web API）

> **基线**：AstrBot 4.30.0（观察 2026-12-01）。接口取自 `astrbot/core/message/interactive_ui.py`、`astrbot/api/web.py`、`astrbot/core/star/register/star_handler.py`；官方文档在宿主 `docs/zh/dev/star/guides/plugin-views/`。

## 1. 先选形态

| 需求 | 用什么 |
|---|---|
| 一句话结果、纯文本够用 | 直接 `yield event.plain_result(...)`，不要上视图 |
| 少量固定选项，用户点一下 | 交互按钮 `ActionRow` + `@filter.button_action`，见 `handlers-filters-and-messages.md` §6 |
| 聊天流里要展示状态卡片并按需刷新 | `target: chat_message` + `event.view_result()` + `@filter.ui_action` |
| 插件要有自己的完整配置/管理界面 | `target: plugin_page`，纯前端 + 插件 Web API |
| 需要常驻右侧工作台（类 IDE 面板） | `target: chat_workbench` 或 `chat_workbench_with_launcher` |

视图是**静态资源**：每个视图就是 `views/<name>/index.html` 加它引用的 js/css，不需要 Python 侧渲染。Python 只负责数据（Web API）与交互回调（`ui_action`）。

## 2. 声明

```yaml
views:
  - name: dashboard          # 插件内唯一，只允许字母数字下划线连字符
    target: plugin_page
    title: 控制台
    description: 查看与调整运行状态
    version: 1
  - name: status
    target: chat_message
    title: 任务状态
    actions: [refresh, cancel]   # 消息实例允许调用的动作
```

```
views/
├── dashboard/index.html     # target=plugin_page 的入口
└── status/index.html        # target=chat_message 的入口
```

规则（加载期校验）：

- `name` 必须匹配 `^[a-zA-Z0-9_-]+$`，且插件内唯一；不能为空、`.`、`..`、以 `.` 开头、含 `/` 或 `\`。
- 入口固定是 `views/<name>/index.html`，无需声明路径；没有 `index.html` 的目录被忽略。
- `target` 取 `plugin_page`（默认）、`chat_message`、`chat_workbench`、`chat_workbench_with_launcher`。
- `plugin_page` 不能声明 `actions`（加载期报错）；独立页面走插件 Web API，不用交互动作。
- `version` 是该视图**数据与动作契约**的版本，默认 1。改了 `data` 结构或动作语义就升版本；旧卡片会回退成文字，不会自动迁移。
- `title` ≤200 字符、`description` ≤500 字符。
- 目录里有但未声明的视图，仍会被自动发现为独立页面。
- `views` 也可以写成字符串列表（等价于只有 `name`），但这样拿不到 `target` 与 `actions`，实际只适合独立页面。

## 3. 能力对照

| 能力 | plugin_page | chat_message | 由消息打开的 workbench | 由「＋」打开的 workbench |
|---|---|---|---|---|
| 主题 tokens、i18n、`ready()`/`getContext()`/`onContext()` | 有 | 有 | 有 | 有 |
| `view.subscribe()` / `view.action()` | — | 有 | 有 | — |
| `apiGet`/`apiPost`/`upload`/`download`/SSE | 有 | — | — | 有 |
| `chat.fill()` / `chat.send()` | — | — | — | 有 |
| `context.view` | 无 | 有 | 有 | 无 |
| `context.sessionId` | `null` | 有 | 有 | 有 |

调用不支持的能力会返回 `UNSUPPORTED_CAPABILITY`。由「＋」打开的工作台实例没有 `context.view`，数据要走插件 Web API 或 SSE。

## 4. 独立插件页面（`plugin_page`）

前端最小骨架：

```html
<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8" />
    <script type="module" src="./main.js"></script>
  </head>
  <body>
    <h1 id="title">控制台</h1>
    <button id="refresh">刷新</button>
    <pre id="out"></pre>
  </body>
</html>
```

```js
// main.js
const bridge = window.AstrBotPluginView;
await bridge.ready();
document.getElementById("title").textContent = bridge.t("views.dashboard.title", "控制台");

const status = await bridge.apiGet("/status");
document.getElementById("out").textContent = JSON.stringify(status, null, 2);

document.getElementById("refresh").addEventListener("click", async () => {
  const data = await bridge.apiPost("/refresh", { force: true });
  document.getElementById("out").textContent = JSON.stringify(data, null, 2);
});
```

后端：

```python
from astrbot.api import logger
from astrbot.api.web import PluginRequest, error_response, json_response


class MyPlugin(Star):
    def __init__(self, context: Context, config: AstrBotConfig) -> None:
        super().__init__(context)
        self.context.register_web_api(
            "/status", self.api_status, ["GET"], "插件运行状态"
        )
        self.context.register_web_api(
            "/refresh", self.api_refresh, ["POST"], "触发一次刷新"
        )

    async def api_status(self, req: PluginRequest):
        """返回当前状态。"""
        return json_response({
            "status": "ok",
            "data": {"count": self._count, "updated_at": self._updated_at},
        })

    async def api_refresh(self, req: PluginRequest):
        """触发刷新；只允许面板已登录用户调用。"""
        body = await req.json(default={})
        if not req.username:
            return error_response("未登录", status_code=401)
        try:
            await self._refresh(force=bool(body.get("force")))
        except Exception as exc:
            self.logger.error("刷新失败：%s", exc)
            return error_response("刷新失败")
        return json_response({"status": "ok", "data": {"count": self._count}})
```

路由与请求：

- `register_web_api(route, handler, methods, desc)`：`route` 以 `/` 开头；同一 `route` + `methods` 重复注册会覆盖旧的。
- 动态路径用 `<name>` / `<path:name>`，取 `req.path_params["name"]`（路径参数是字符串，自己转类型）。
- `req` 是 `PluginRequest`：`method`、`path`、`plugin_name`、`username`（面板登录名，未登录为 `None`）、`headers`、`cookies`、`content_type`、`client_host`、`path_params`、`query`（`PluginMultiDict`，`get(k, default)`、`getlist(k)`）、`await req.body()`、`await req.json(default={})`、`await req.form()`、`await req.files()`。
- 上传：参数是 `PluginUploadFile`，`await file.save(Path(...), max_bytes=...)`，超限会删掉半截文件；文件名来自客户端，**必须自己清洗**（只取 basename、限扩展名）。
- 响应：`json_response(data, status_code=200, ...)`、`error_response(message, status_code=400, ...)`、`file_response(path, ...)`、`stream_response(content, ...)`。
- 前端 `bridge.apiGet("/status")` 的路径**不带插件名前缀**，面板会转发到 `/api/v1/plugins/extensions/<插件名>/<path>`。返回解包规则：响应体含非 `null` 的 `data` 字段时 resolve 该字段；没有 `data` 或为 `null` 时 resolve 整个响应；`{"status": "error"}` 或 HTTP 失败时 reject。

安全：

- 每个会改状态或读敏感数据的接口都要校验 `req.username`；不能只靠前端隐藏按钮。
- 面板侧还有一道会话归属校验（工作台场景尤其），但**不要在插件里假设别人已经校验过**。
- 返回给前端的错误只给可读文案，堆栈进 `self.logger`。

## 5. 聊天里的交互卡片（`chat_message`）

```python
class MyPlugin(Star):
    @filter.command("job")
    async def job(self, event: AstrMessageEvent):
        """启动一个任务并展示状态卡片。"""
        self._job = self._start()
        yield event.view_result(
            name="status",
            data={"state": "running", "progress": 0},
            text="任务已启动，进度 0%",
            title="任务状态",
        )

    @filter.ui_action("my_plugin:refresh")
    async def on_refresh(self, event: AstrMessageEvent):
        """刷新卡片。"""
        interaction = event.get_ui_interaction()
        if interaction is None:
            return
        self._check_job()
        yield event.view_result(
            data={"state": "running", "progress": self._job.progress},
            text=f"进度 {self._job.progress}%",
        )
```

规则：

- `event.view_result(*, data, name=None, text="", title="")`：给 `name` 是**新建**一张卡片（必须同时给非空 `text` 作文字回退）；不给 `name` 是**更新当前交互所属的卡片**（普通事件不能省略 `name`，也不能带 `text`/`title`）。
- `@filter.ui_action(action_id=None)`：`action_id` 省略时匹配本插件全部视图动作；建议写成 `<插件名>:<动作>` 形式避免撞车。动作还得在 `metadata.yaml` 对应视图的 `actions` 里声明。
- `event.get_ui_interaction()` 返回 `UIInteraction`：`action_id`、`interaction_id`、`data`、`source`（固定 `view`）、`source_message_id`，以及 `view`（`id`/`name`/`version`/`revision`/`data` 快照）。
- **数据上限**：卡片状态 `data` ≤ 1 MiB（JSON 序列化计），交互参数 ≤ 64 KiB。状态放的是「渲染所需」，大块内容走 Web API。
- **revision**：每次成功更新后自增；前端带着旧 revision 提交会收到 `REVISION_CONFLICT`（SDK 会先同步最新快照再报错）。插件侧不要自己维护版本号。
- **回调预算 120 秒**；一条处理器链最多更新原卡片一次、请求模型一次。
- 只有会话所有者能操作；卡片绑定在保存它的那条消息上，转投其它会话只显示文字回退；删会话会清理卡片与交互记录。
- 平台适配器未启用 `support_ui_interaction` 时，用户看到的就是 `text` 回退。所以 `text` 必须是一句完整可用的说明，不能写「见卡片」。
- 卡片里的前端同样能用 `view.subscribe()` 接收后续数据、`view.action(actionId, data)` 回传；`view.action()` 等回调执行完才返回，不等模型生成。

前端（`views/status/index.html` 里的脚本）：

```js
const bridge = window.AstrBotPluginView;
await bridge.ready();

function render(view) {
  document.getElementById("progress").textContent = `${view.data.progress}%`;
}
render(bridge.getContext().view);
bridge.view.subscribe(render);            // 立即给一次快照，之后每次更新回调

document.getElementById("refresh").addEventListener("click", () => {
  bridge.view.action("refresh", { manual: true });
});
```

## 6. 工作台

- `chat_workbench`：由命令/工具 `event.view_result()` 打开，出现在右侧工作台面板；同一会话可开多个不同视图。
- `chat_workbench_with_launcher`：额外允许用户从输入框「＋」直接打开，同一视图每会话只保留一个标签。
- 由「＋」打开的实例没有 `context.view`，改为 HTTP：`bridge.apiGet`/`apiPost`/`bridge.subscribeSSE`，并读取 `context.sessionId`。会话没打开时 `sessionId` 为 `null`。
- **后端必须用 `req.username` 校验会话归属**，不能信前端传来的 `sessionId`；异步响应回来时还要防旧会话的数据覆盖新会话。
- 只有带 `chat.fill`/`chat.send` 的实例（由「＋」打开）能操作输入框：`bridge.chat.fill(text)` 把文本放进草稿并聚焦，`bridge.chat.send(text)` 直接发到当前会话（保留草稿与附件）；返回 `{sessionId}`。要求会话已打开且当前没有正在生成的回复，文本非空且 ≤ 100000 个 UTF-16 单元。
- 标签顺序、展开状态等本地偏好按会话存在浏览器里；业务数据必须插件自己持久化。

## 7. Bridge API

| 成员 | 说明 |
|---|---|
| `ready()` | 等宿主握手完成，**所有操作之前先 await** |
| `getContext()` | 同步取上下文（`target`、`pageName`、`view`、`sessionId`、`locale`、`themeColors` …） |
| `onContext(cb)` | 上下文变化（主题、语言、view 快照）时回调；已有上下文时立即回调一次；返回取消函数 |
| `t(key, fallback)` | 取当前语言文案，回退 `zh-CN` → `en-US` → fallback |
| `getLocale()` | 当前语言，默认 `zh-CN` |
| `view.subscribe(cb)` | 订阅卡片数据；立即给一次快照；返回取消函数（取消不关闭视图） |
| `view.action(actionId, data)` | 触发插件动作，等回调 + 状态保存完成后 resolve |
| `apiGet(endpoint, params?)` | 插件 Web API GET |
| `apiPost(endpoint, body?)` | 插件 Web API POST |
| `upload(endpoint, file, fieldName="file")` | 上传，字段名固定 `file` |
| `download(endpoint, params?, filename?)` | 下载，解析为 `{filename}` |
| `subscribeSSE(endpoint, handlers, params?)` | 订阅 SSE，返回 `Promise<subscriptionId>`；**不自动重连** |
| `unsubscribeSSE(id)` | 取消订阅，不触发 `onClose`/`onError` |
| `chat.fill(text)` / `chat.send(text)` | 见 §6 |

`endpoint` 必须是插件内相对路径：不能含 `\`、协议、查询串、`#`、空段或 `..`；开头 `/` 会被容错去掉。

主题：自动注入 CSS 变量 `--astrbot-color-primary`、`--astrbot-color-secondary`、`--astrbot-color-on-primary`、`--astrbot-color-text`、`--astrbot-color-text-secondary`、`--astrbot-color-background`、`--astrbot-color-surface`、`--astrbot-color-border`、`--astrbot-color-error`，`<html>` 上挂 `data-theme="light|dark"`。用这些变量配色，明暗主题自动跟着面板走；自己写死颜色会在暗色下变砖。

## 8. 静态资源与安全边界

- 视图运行在面板内的 iframe：`sandbox="allow-scripts allow-forms allow-downloads"`，响应头含 `X-Frame-Options: SAMEORIGIN`、`Content-Security-Policy: frame-ancestors 'self'; object-src 'none'; base-uri 'self'`、`Cache-Control: no-store`。
- 资源路径带一次性令牌（形如 `/api/v1/plugins/<插件>/views/<视图>/_t/<令牌>/`），令牌与面板会话同寿命、只对应该插件该视图。**用相对路径引用资源**即可，不要手工拼 URL、不要追加 `asset_token`、不要用 `..` 跳出目录。
- 单页应用用 hash 路由（`#/page`），不要用 history 路由：刷新会打到面板服务器而 404。
- 不要在视图里放第三方 CDN 脚本；内置库有限，需要框架请自带构建产物。
