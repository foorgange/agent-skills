# 文转图与 HTML 渲染

> **基线**：AstrBot 4.30.0（观察 2026-12-01）。方法签名取自 `astrbot/core/star/base.py`，渲染器与模板管理在 `astrbot/core/utils/t2i/`。

## 1. 两个入口

`Star` 上就有，插件里直接调：

```python
@filter.command("report")
async def report(self, event: AstrMessageEvent):
    """把统计结果渲染成图片。"""
    text = self._build_text()
    image = await self.text_to_image(
        text, return_url=False, umo=event.unified_msg_origin
    )
    event.track_temporary_local_file(image)
    yield event.chain_result([Image.fromFileSystem(image)])
```

| 方法 | 用途 |
|---|---|
| `self.text_to_image(text, return_url=True, template_name=None, umo=None) -> str` | 用现成模板渲染纯文本。`template_name` 优先于配置里的 `t2i_active_template` |
| `self.html_render(tmpl, data, return_url=True, options=None, umo=None) -> str` | 用你传入的 Jinja2 模板串渲染，`data` 是模板上下文 |
| `self.context.html_renderer` | 底层渲染器，需要更细控制时用 |

底层渲染器（`HtmlRenderer`）：

- `await renderer.render_t2i(text, use_network=True, return_url=False, template_name=None, endpoint=None)`：默认先走远端渲染服务，失败自动回退本地渲染。
- `await renderer.render_custom_template(tmpl_str, tmpl_data, return_url=False, options=None, endpoint=None)`：只走远端服务。
- `return_url=True` 返回可访问的图片 URL，`False` 返回本地文件路径（远端服务不可用时只能拿本地路径）。
- `umo` 用来解析该会话绑定的配置文件里的模板与渲染端点，省略时用默认配置。

## 2. 模板

- 内置模板：`base.html`、`astrbot_powershell.html`、`astrbot_vitepress.html`。
- 用户模板目录：`<宿主>/data/t2i_templates/`，同名覆盖内置模板；框架更新不会动用户目录。
- WebUI「文转图」页可增删改模板、重置为内置版本；配置项可用 `_special: "t2i_template"` 把模板编辑器嵌进插件配置页。
- 模板里可用 Jinja2 语法，但内容会过一遍安全检查：命中 `__class__`/`__globals__`/`__subclasses__` 一类属性、`import`（`import url` 除外）、`os.`、`subprocess.`、`eval(`、`exec(`、Flask 上下文变量都会被拒（`ValueError`）。严格模式下模板变量还有白名单，只能用允许的变量名。

## 3. 发图片

| 来源 | 写法 |
|---|---|
| 本地文件 | `Image.fromFileSystem(path)` |
| URL | `Image(file=url)` |
| base64 | `Image(file="base64://...")` |

本地文件用完要么 `event.track_temporary_local_file(path)`（事件结束自动删），要么自己放进插件数据目录按策略清理。渲染结果是给用户看的中间产物，默认按临时文件处理。

## 4. 工程要点

- **渲染是重操作**：一次调用起浏览器或走远端服务，耗时以秒计。高频路径要加并发限制（`asyncio.Semaphore`）并缓存相同内容的渲染结果。
- **失败要降级**：远端服务不可用、模板报错、超时，都应回退成 `event.plain_result(...)` 的纯文本，而不是无声失败或把异常抛给用户。
- **输出尺寸**：超长文本先自行分页或截断，别指望模板自动排版；图片体积过大在部分平台会被拒。
- **配色与字体**：用模板内的 CSS 变量与系统可用的中文衬线/无衬线字体；深浅底色都要能读，不要把颜色写死在模板里再假设背景固定。
- **别在渲染里做业务**：模板只负责排版，数据先在 Python 侧算好、整理成扁平 dict 再传进去；模板里出现逻辑判断越多越难维护。
- **注入边界**：`html_render` 的模板串是代码，只能来自插件自身；`data` 里含用户输入时在模板里用 `{{ x }}`（自动转义），不要用 `{{ x|safe }}` 拼接用户内容。
