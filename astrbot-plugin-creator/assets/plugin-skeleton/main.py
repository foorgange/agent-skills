"""示例插件：最小可跑骨架。

拷走后请把类名、指令名与配置项换成自己的。约定：
- 插件类必须继承 Star，主文件必须叫 main.py。
- 兄弟模块必须相对导入（from .utils import x），否则宿主加载会 ModuleNotFoundError。
- 持久化一律落 data/ 目录，不要写进插件目录。
- 日志用 self.logger：它是本插件专属 logger，面板里能单独调等级。
"""

from astrbot.api import AstrBotConfig
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.provider import ProviderRequest
from astrbot.api.star import Context, Star


class ExamplePlugin(Star):
    def __init__(self, context: Context, config: AstrBotConfig):
        # config 是 AstrBotConfig（dict 子类），来自 _conf_schema.json 生成的配置文件
        super().__init__(context)
        self.config = config

    async def initialize(self):
        """插件被激活时调用（可选实现）。"""
        self.logger.info("astrbot_plugin_example 已激活")

    @filter.on_llm_request()
    async def add_hint(self, event: AstrMessageEvent, req: ProviderRequest):
        """向每轮模型请求追加一行固定提示（钩子的 docstring 会显示在插件详情页「插件行为」）。"""
        # 固定文本放 system_prompt 安全；每轮变化的内容要走 extra_user_content_parts
        suffix = "回答保持简洁。"
        if suffix not in (req.system_prompt or ""):
            req.system_prompt = f"{req.system_prompt}\n\n{suffix}".strip()

    @filter.command("example_button")
    async def example_button(self, event: AstrMessageEvent):
        """发送一条带交互按钮的消息（按钮 id 建议带插件前缀）。"""
        from astrbot.api import message_components as Comp

        row = Comp.ActionRow(
            buttons=[
                Comp.Button(
                    id="astrbot_plugin_example:confirm",
                    label="确认",
                    action=Comp.Button.CallbackAction(data={"item_id": 42}),
                    style=Comp.Button.Style.PRIMARY,
                )
            ],
            fallback_text="请回复「确认」",
        )
        yield event.chain_result([Comp.Plain("要点哪个按钮？"), row])

    @filter.button_action("astrbot_plugin_example:confirm")
    async def on_confirm(self, event: AstrMessageEvent):
        """处理按钮回调。"""
        yield event.plain_result("已确认。")

    @filter.command("example", alias={"示例"})
    async def example(self, event: AstrMessageEvent, text: str = ""):
        """最简指令：/example [文本]（别名 /示例）"""
        if not self.config.get("enable", True):
            yield event.plain_result("插件已在配置中关闭。")
            return

        # 指令别名会原样进入 message_str，需要自己剥掉前缀
        body = event.message_str
        for prefix in ("/example", "/示例"):
            if body.startswith(prefix):
                body = body[len(prefix) :].strip()
                break

        await self.put_kv_data("last_input", body or text)
        recalled = await self.get_kv_data("last_input", "")
        mode = self.config.get("mode", "echo")
        yield event.plain_result(f"[{mode}] 收到：{body or text}（上次：{recalled}）")

    @filter.command("example_status")
    async def example_status(self, event: AstrMessageEvent):
        """查看插件运行状态。"""
        stars = self.context.get_all_stars()
        yield event.plain_result(
            f"已加载 {len(stars)} 个插件，当前插件配置项：{sorted(self.config.keys())}"
        )

    async def terminate(self):
        """插件被禁用、重载或卸载时调用（可选实现）。"""
        self.logger.info("astrbot_plugin_example 已停用")
