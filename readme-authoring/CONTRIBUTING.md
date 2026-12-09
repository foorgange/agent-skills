# 贡献指南

感谢你参与改进 `readme-authoring`。本仓库维护的是通用 README 技能，不追求功能数量，优先保证规则清晰、默认克制、跨 harness 可用。

## 改进原则

- 默认行为保持简单：赞助商、FAQ、Star History 等展示模块不默认加入。
- 新规则必须能改变输出；无法证明价值的抽象和重复说明不要加入。
- 保持中文与英文 README 同步，章节、锚点和表格结构一致。
- 不使用 emoji，不写空泛宣传文案。
- 不引入私人路径、真实用户数据、密钥或服务器信息。

## 修改内容

| 文件 | 职责 |
|---|---|
| `SKILL.md` | 触发描述、工作流、硬性规则和交付标准 |
| `references/presets.md` | 可选模块、视觉预算与图片类模块预案 |
| `references/templates.md` | 可复制的 Markdown 模板 |
| `references/patterns.md` | 公开 README 的结构参考 |
| `references/audit-scorecard.md` | 证据 ledger、硬门槛和软评分 |
| `references/repository-metadata.md` | Description、Topics、Homepage 和社交预览 |
| `references/before-after-examples.md` | 常见改写场景的前后示例 |
| `evals/evals.json` | 行为用例与正负触发查询 |
| `README.md` / `README.en.md` | 技能介绍与使用示例 |
| `scripts/validate_skill.py` | 仓库结构、链接、双语、图片和评测数据校验 |
| `scripts/audit_readme.py` | 任意 README 的只读机械审计 |

## 验证

提交前运行：

```bash
python scripts/validate_skill.py
python scripts/audit_readme.py README.md --json
git diff --check
```

如果修改了规则，请同时检查：

- 默认行为是否仍然克制。
- 新规则是否在模板或预案中有对应示例。
- 中英文 README 是否同步。
- 是否引入了当前需求之外的配置、抽象或模块。

## 行为验证

修改规则后，至少用以下三类请求做一次人工验证，并同步检查 `evals/evals.json` 是否覆盖：

1. 新建：为一个虚构 CLI 生成标准 README，检查事实提取、安装和示例。
2. 精简：把一份冗长 README 改成标准结构，检查是否删除重复和空泛文案。
3. 条件模块：明确要求双语、logo 或 FAQ，检查切换、资源路径和折叠行为。
4. 开放编排：提出未预设请求，确认不会拒绝或强加模板。
5. 伴随与只读：确认不接管正文、不修改文件，只输出证据和校验结果。

## 发布

1. 更新中英文 README 的折叠更新日志。
2. 运行校验脚本和差异检查。
3. 提交改动并推送 `main`。
4. 创建与更新日志一致的版本标签。
5. 需要发布说明时，使用 GitHub Release。
