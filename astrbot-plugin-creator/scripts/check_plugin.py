#!/usr/bin/env python3
"""AstrBot 插件离线自检（零第三方依赖、不联网）。

用法：
    python check_plugin.py <插件目录> [--host-root <宿主根>] [--json]

结果分三级：
    [error] 一定有问题，退出码 1；
    [warn]  很可能是问题，需要人看一眼；
    [info]  提示性信息，不影响退出码。

检查项：metadata（必填字段、1 MiB 上限、name 合法性、category 取值）/ 目录结构 /
导入卫生 / _conf_schema.json / i18n / 持久化 / 插件 logo / 处理器 docstring 与
按钮、视图交互 ID / 视图声明与入口文件。脚本只读，不会修改任何文件。
"""

from __future__ import annotations

import argparse
import ast
import json
import keyword
import os
import re
import sys
from pathlib import Path

SUPPORTED_PLATFORMS = {
    "aiocqhttp",
    "qq_official",
    "qq_official_webhook",
    "telegram",
    "wecom",
    "wecom_ai_bot",
    "lark",
    "dingtalk",
    "discord",
    "slack",
    "kook",
    "vocechat",
    "weixin_official_account",
    "weixin_oc",
    "satori",
    "misskey",
    "line",
    "matrix",
    "mattermost",
    "webchat",
}

REQUIRED_METADATA_FIELDS = ("name", "desc", "version", "author")

METADATA_MAX_BYTES = 1024 * 1024

LOGO_FNAME = "logo.png"

SUPPORTED_SCHEMA_TYPES = {
    "string",
    "text",
    "int",
    "float",
    "bool",
    "object",
    "list",
    "dict",
    "template_list",
    "file",
}

I18N_DIR = Path(".astrbot-plugin") / "i18n"
I18N_MAX_BYTES = 1024 * 1024

SEMVER_RE = re.compile(r"^\d+\.\d+(\.\d+)?([-+.][0-9A-Za-z.\-]+)?$")
SPECIFIER_SANE_RE = re.compile(r"^\s*(==|!=|<=|>=|<|>|~=|===)?\s*\d")

# 宿主 ViewSpec.name 的正则与 target 取值（astrbot/core/message/interactive_ui.py）
VIEW_NAME_RE = re.compile(r"^[a-zA-Z0-9_-]+$")
VIEW_TARGETS = {
    "plugin_page",
    "chat_message",
    "chat_workbench",
    "chat_workbench_with_launcher",
}
# 市场规范推荐的分类 ID 全集
MARKET_CATEGORIES = {
    "utility",
    "ai_context",
    "entertainment",
    "game",
    "media",
    "productivity",
    "integration",
    "platform_adapter",
    "provider_adapter",
    "other",
}


class Report:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, level: str, code: str, message: str, path: str | None = None) -> None:
        entry = {"level": level, "code": code, "message": message}
        if path:
            entry["path"] = path
        self.items.append(entry)

    def error(self, code: str, message: str, path: str | None = None) -> None:
        self.add("error", code, message, path)

    def warn(self, code: str, message: str, path: str | None = None) -> None:
        self.add("warn", code, message, path)

    def info(self, code: str, message: str, path: str | None = None) -> None:
        self.add("info", code, message, path)

    def count(self, level: str) -> int:
        return sum(1 for item in self.items if item["level"] == level)


# --------------------------------------------------------------------------
# 极简 YAML 读取：优先 PyYAML，缺失时用内置子集解析器
# --------------------------------------------------------------------------


def parse_metadata_text(text: str) -> tuple[dict, str]:
    """返回 (数据, 使用的解析器名)。"""
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(text)
        if not isinstance(data, dict):
            raise ValueError("metadata 的顶层不是映射（key: value）")
        return data, "PyYAML"
    except ImportError:
        return _mini_yaml(text), "内置解析器"
    except Exception:
        raise


def _strip_comment(line: str) -> str:
    out = []
    quote = None
    for ch in line:
        if quote:
            out.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            out.append(ch)
            continue
        if ch == "#":
            break
        out.append(ch)
    return "".join(out)


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _mini_yaml(text: str) -> dict:
    """支持子集：顶层 key: value、缩进嵌套映射、`- item` 列表、`|`/`>` 块标量。"""
    raw_lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    data: dict = {}
    i = 0
    while i < len(raw_lines):
        line = raw_lines[i]
        content = _strip_comment(line).rstrip()
        if not content.strip():
            i += 1
            continue
        indent = len(content) - len(content.lstrip(" "))
        if indent != 0:
            i += 1
            continue
        if ":" not in content:
            i += 1
            continue
        key, _, value = content.partition(":")
        key = key.strip()
        value = value.strip()
        if value in ("|", ">") or value == "":
            block: list[str] = []
            j = i + 1
            while j < len(raw_lines):
                nxt = raw_lines[j]
                if not nxt.strip():
                    block.append("")
                    j += 1
                    continue
                nxt_indent = len(nxt) - len(nxt.lstrip(" "))
                if nxt_indent <= indent:
                    break
                block.append(nxt.strip())
                j += 1
            while block and block[-1] == "":
                block.pop()
            if block and all(item.startswith("- ") or item == "-" for item in block):
                data[key] = [_unquote(item[1:].strip()) for item in block]
            elif value in ("|", ">"):
                joiner = "\n" if value == "|" else " "
                data[key] = joiner.join(block)
            else:
                nested: dict = {}
                for item in block:
                    if ":" in item:
                        nk, _, nv = item.partition(":")
                        nested[nk.strip()] = _unquote(nv.strip())
                data[key] = nested if nested else "\n".join(block)
            i = j
            continue
        data[key] = _unquote(value)
        i += 1
    return data


def find_metadata_file(root: Path) -> Path | None:
    for name in ("metadata.yaml", "metadata.yml"):
        candidate = root / name
        if candidate.is_file():
            return candidate
    for entry in sorted(root.iterdir()) if root.is_dir() else []:
        if entry.is_file() and entry.name.lower() in ("metadata.yaml", "metadata.yml"):
            return entry
    return None


# --------------------------------------------------------------------------
# 通用小工具
# --------------------------------------------------------------------------


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def _normalize_dist(name: str) -> str:
    """把发行名与模块名按 PEP 503 归一，便于粗匹配（markdown_it ≈ markdown-it-py）。"""
    return re.sub(r"[-_.]+", "-", name.strip().lower())


def iter_python_files(root: Path) -> list[Path]:
    skip = {"__pycache__", ".venv", "venv", ".git", "data", "node_modules"}
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip and not d.startswith(".")]
        for name in filenames:
            if name.endswith(".py"):
                files.append(Path(dirpath) / name)
    return sorted(files)


def gitignore_covers(root: Path, token: str) -> bool:
    gitignore = root / ".gitignore"
    if not gitignore.is_file():
        return False
    normalized = token.replace("\\", "/").strip("/")
    for raw in read_text(gitignore).splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("!"):
            continue
        line = line.replace("\\", "/").strip("/")
        if (
            line == normalized
            or line == f"{normalized}/"
            or line.rstrip("/") == normalized
        ):
            return True
        if line.endswith("/") and normalized.startswith(line.rstrip("/")):
            return True
        if line in ("*", "**"):
            return True
        if Path(normalized).match(line):
            return True
    return False


STDLIB = set(getattr(sys, "stdlib_module_names", ())) or {
    "os",
    "sys",
    "re",
    "json",
    "time",
    "asyncio",
    "pathlib",
    "typing",
    "logging",
    "dataclasses",
    "collections",
    "datetime",
    "random",
    "base64",
    "hashlib",
    "itertools",
    "functools",
    "shutil",
    "subprocess",
    "tempfile",
    "traceback",
    "uuid",
    "math",
    "io",
    "copy",
    "enum",
    "abc",
    "contextlib",
    "html",
    "urllib",
    "sqlite3",
    "threading",
    "queue",
    "warnings",
    "importlib",
    "inspect",
    "textwrap",
    "string",
    "statistics",
    "unicodedata",
    "zipfile",
    "csv",
    "glob",
    "struct",
}


def module_root(name: str | None) -> str | None:
    if not name:
        return None
    return name.split(".")[0]


SKIP_DIRS = {
    "data",
    ".venv",
    "venv",
    "__pycache__",
    ".git",
    "node_modules",
    "tests",
    "docs",
}


def local_module_names(root: Path) -> set[str]:
    """插件自带的顶层模块名：根目录 *.py 之外，还包括插件内部的包目录（含 __init__.py）。"""
    names = {path.stem for path in root.glob("*.py")}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")
        ]
        if Path(dirpath) == root:
            continue
        if "__init__.py" in filenames:
            try:
                names.add(Path(dirpath).relative_to(root).parts[0])
            except ValueError:
                pass
    return names


def collect_imports(tree: ast.AST) -> list[tuple[str, int, bool]]:
    """返回 [(模块名, 行号, 是否相对导入)]。"""
    found: list[tuple[str, int, bool]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found.append((alias.name, node.lineno, False))
        elif isinstance(node, ast.ImportFrom):
            found.append((node.module or "", node.lineno, node.level > 0))
    return found


# --------------------------------------------------------------------------
# 各项检查
# --------------------------------------------------------------------------


def check_metadata(root: Path, report: Report, host_root: Path | None) -> dict:
    meta_path = find_metadata_file(root)
    data: dict = {}
    if meta_path is None:
        report.error(
            "metadata.missing",
            "插件目录下没有 metadata.yaml（或 .yml），宿主无法识别插件",
        )
        return data
    try:
        data, parser = parse_metadata_text(read_text(meta_path))
        size = meta_path.stat().st_size
        if size > METADATA_MAX_BYTES:
            report.error(
                "metadata.size",
                f"{meta_path.name} 有 {size} 字节，超过 1 MiB 上限，宿主会拒绝解析",
                meta_path.name,
            )
        report.info("metadata.parser", f"用 {parser} 解析 {meta_path.name}")
    except Exception as exc:  # noqa: BLE001 - 解析失败要如实报告
        report.error(
            "metadata.parse", f"解析 {meta_path.name} 失败：{exc}", meta_path.name
        )
        return {}

    for field in REQUIRED_METADATA_FIELDS:
        value = data.get(field)
        if field == "desc" and not value:
            value = data.get("description")
        if not isinstance(value, str) or not value.strip():
            report.error(
                "metadata.required",
                f"必填字段 {field} 缺失或不是非空字符串（`description` 可替代 `desc`）",
                meta_path.name,
            )

    name = data.get("name")
    if isinstance(name, str) and name.strip():
        if name != name.strip():
            report.warn(
                "metadata.name",
                "name 首尾有空白，宿主按模块名导入可能失败",
                meta_path.name,
            )
        if not name.isidentifier():
            report.error(
                "metadata.name",
                f"name={name!r} 不是合法 Python 标识符（宿主会按模块名导入）",
                meta_path.name,
            )
        elif keyword.iskeyword(name):
            report.error(
                "metadata.name", f"name={name!r} 是 Python 关键字", meta_path.name
            )
        if "/" in name or "\\" in name:
            report.error("metadata.name", "name 不能包含路径分隔符", meta_path.name)
        if " " in name:
            report.error("metadata.name", "name 不能包含空格", meta_path.name)
        if not name.startswith("astrbot_plugin_"):
            report.info(
                "metadata.name", "建议以 astrbot_plugin_ 开头、全小写", meta_path.name
            )

    version = data.get("version")
    if isinstance(version, str) and version.strip():
        if not SEMVER_RE.match(version.strip()):
            report.warn(
                "metadata.version",
                f"version={version!r} 不像语义化版本（市场记录按字符串比对，建议 x.y.z）",
                meta_path.name,
            )

    platforms = data.get("support_platforms")
    if platforms is not None:
        if not isinstance(platforms, list) or not all(
            isinstance(item, str) for item in platforms
        ):
            report.error(
                "metadata.platforms",
                "support_platforms 必须是字符串列表",
                meta_path.name,
            )
        else:
            unknown = [item for item in platforms if item not in SUPPORTED_PLATFORMS]
            if unknown:
                report.warn(
                    "metadata.platforms",
                    "support_platforms 里有不在已知平台白名单中的值："
                    + ", ".join(unknown),
                    meta_path.name,
                )

    repo = data.get("repo")
    if repo is None:
        report.info(
            "metadata.repo",
            "未声明 repo；上架插件市场需要 HTTPS GitHub 仓库地址",
            meta_path.name,
        )
    elif isinstance(repo, str):
        if not re.match(
            r"^https://github\.com/[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+(\.git|/tree/[A-Za-z0-9_\-]+)?$",
            repo.strip(),
        ):
            report.warn(
                "metadata.repo",
                "repo 不是市场规范接受的形态（https://github.com/{owner}/{repo}[.git|/tree/{branch}]）",
                meta_path.name,
            )

    category = data.get("category")
    if isinstance(category, str) and category.strip():
        if category.strip() not in MARKET_CATEGORIES:
            report.warn(
                "metadata.category",
                f"category={category!r} 不在市场推荐分类里："
                + ", ".join(sorted(MARKET_CATEGORIES)),
                meta_path.name,
            )

    for optional in ("display_name", "short_desc"):
        if not data.get(optional):
            report.info(
                "metadata.optional", f"未提供可选字段 {optional}", meta_path.name
            )

    spec_text = data.get("astrbot_version")
    if isinstance(spec_text, str) and spec_text.strip():
        check_astrbot_version(spec_text.strip(), report, meta_path.name, host_root)
    return data


def check_astrbot_version(
    spec_text: str, report: Report, where: str, host_root: Path | None
) -> None:
    spec = None
    try:
        from packaging.specifiers import SpecifierSet  # type: ignore

        try:
            spec = SpecifierSet(spec_text)
        except Exception as exc:  # noqa: BLE001
            report.error(
                "metadata.astrbot_version",
                f"astrbot_version={spec_text!r} 无法解析：{exc}",
                where,
            )
            return
    except ImportError:
        if not SPECIFIER_SANE_RE.match(spec_text):
            report.warn(
                "metadata.astrbot_version",
                f"astrbot_version={spec_text!r} 看起来不像版本区间（未安装 packaging，只做粗查）；"
                "写错会导致插件在宿主里被判定不兼容",
                where,
            )
        else:
            report.info(
                "metadata.astrbot_version", "未安装 packaging，跳过严格解析", where
            )

    if host_root is None:
        return
    init_file = host_root / "astrbot" / "__init__.py"
    if not init_file.is_file():
        report.warn(
            "host.version",
            f"在 {host_root} 下找不到 astrbot/__init__.py，无法比对宿主版本",
            str(host_root),
        )
        return
    match = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', read_text(init_file))
    if not match:
        report.warn(
            "host.version",
            "宿主 astrbot/__init__.py 里没有 __version__，无法比对",
            str(init_file),
        )
        return
    host_version = match.group(1)
    report.info("host.version", f"宿主版本 {host_version}", str(init_file))
    if spec is not None:
        try:
            if host_version not in spec:
                report.warn(
                    "metadata.astrbot_version",
                    f"当前宿主 {host_version} 不满足 astrbot_version={spec_text!r}：插件会被宿主阻止加载",
                    where,
                )
        except Exception:  # noqa: BLE001 - 版本串不合法时上面已报
            pass


def _parse_views_block(text: str) -> list[dict]:
    """从 metadata 原文里拆出 `views:` 列表。

    内置解析器只能把缩进块压成一层映射，视图声明是「列表里套映射、映射里还可能套
    列表」，所以这里单独扫一遍原文。装了 PyYAML 时上层已拿到结构化数据，不走这里。

    Args:
        text: metadata 文件全文。

    Returns:
        视图声明列表，每项是 `{字段名: 值}`；原文里没有 `views:` 时返回空列表。
    """
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    start = None
    for index, line in enumerate(lines):
        stripped = _strip_comment(line).strip()
        if stripped in ("views:", "pages:"):
            start = index + 1
            break
    if start is None:
        return []

    items: list[dict] = []
    current: dict | None = None
    pending: str | None = None
    pending_indent = -1
    for line in lines[start:]:
        stripped = _strip_comment(line).strip()
        if not stripped:
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            break
        if stripped.startswith("- "):
            body = stripped[2:].strip()
            if pending is not None and current is not None and indent > pending_indent:
                bucket = current.get(pending)
                if isinstance(bucket, list):
                    bucket.append(_unquote(body))
                continue
            current = {}
            items.append(current)
            pending = None
            if ":" in body:
                key, _, value = body.partition(":")
                key = key.strip()
                value = value.strip()
                if value:
                    current[key] = _unquote(value)
                else:
                    current[key] = []
                    pending = key
                    pending_indent = indent
            elif body:
                current["name"] = _unquote(body)
            continue
        if ":" in stripped and current is not None:
            key, _, value = stripped.partition(":")
            key = key.strip()
            value = value.strip()
            if value:
                current[key] = _unquote(value)
                pending = None
            elif pending != key:
                current[key] = []
                pending = key
                pending_indent = indent
    return items


def check_views(
    root: Path, report: Report, meta: dict, meta_text: str | None
) -> None:
    """核对 metadata 的视图声明与 `views/<name>/index.html` 入口。

    Args:
        root: 插件目录。
        report: 结果收集器。
        meta: 已解析的 metadata 数据。
        meta_text: metadata 原文，内置解析器拿不到结构化列表时用它兜底。
    """
    raw = meta.get("views")
    if raw is None:
        raw = meta.get("pages")
    if not isinstance(raw, list):
        if isinstance(raw, dict) or (raw is not None and meta_text):
            report.info(
                "views.parser",
                "视图声明不是结构化的列表，按原文重新扫描；建议装 PyYAML 以精确解析",
            )
        raw = _parse_views_block(meta_text or "")
    if not raw:
        stale = root / "views"
        if stale.is_dir() and any(child.is_dir() for child in stale.iterdir()):
            report.info(
                "views.undeclared",
                "有 views/ 目录但没有在 metadata 里声明：宿主会把每个含 index.html 的目录"
                "自动当成独立插件页",
            )
        return

    declared: list[str] = []
    for offset, entry in enumerate(raw, start=1):
        if isinstance(entry, str):
            entry = {"name": entry}
        if not isinstance(entry, dict):
            report.error("views.entry", f"第 {offset} 个视图声明不是映射或字符串")
            continue
        name = entry.get("name")
        if not isinstance(name, str) or not name.strip():
            report.error("views.name", f"第 {offset} 个视图缺少 name")
            continue
        name = name.strip()
        where = f"views/{name}/index.html"
        if not VIEW_NAME_RE.match(name):
            report.error(
                "views.name",
                f"视图名 {name!r} 不合法：宿主只接受字母、数字、下划线与连字符",
                where,
            )
        if name in declared:
            report.error("views.duplicate", f"视图名 {name!r} 重复声明", where)
        declared.append(name)

        target = entry.get("target") or "plugin_page"
        if target not in VIEW_TARGETS:
            report.error(
                "views.target",
                f"视图 {name} 的 target={target!r} 不合法："
                + ", ".join(sorted(VIEW_TARGETS)),
                where,
            )
        actions = entry.get("actions")
        if actions:
            if target == "plugin_page":
                report.error(
                    "views.actions",
                    f"视图 {name} 是独立页面，不能声明 actions：独立页面走后端 Web API，"
                    "不走交互动作",
                    where,
                )
            elif not isinstance(actions, list) or not all(
                isinstance(item, str) and item for item in actions
            ):
                report.error(
                    "views.actions",
                    f"视图 {name} 的 actions 必须是非空字符串列表",
                    where,
                )
        for field, limit in (("title", 200), ("description", 500)):
            value = entry.get(field)
            if isinstance(value, str) and len(value) > limit:
                report.warn(
                    "views.length",
                    f"视图 {name} 的 {field} 有 {len(value)} 字，超过宿主上限 {limit}",
                    where,
                )
        version = entry.get("version")
        if version is not None and str(version).strip() not in ("", "1"):
            if not str(version).strip().isdigit():
                report.warn(
                    "views.version",
                    f"视图 {name} 的 version 应为正整数（默认 1，表示数据与动作契约）",
                    where,
                )
        if not (root / "views" / name / "index.html").is_file():
            report.error(
                "views.entry",
                f"视图 {name} 没有入口文件 {where}：宿主只加载 views/<name>/index.html",
                where,
            )

    for child in sorted((root / "views").iterdir()) if (root / "views").is_dir() else []:
        if child.is_dir() and child.name not in declared:
            if (child / "index.html").is_file():
                report.info(
                    "views.discovered",
                    f"views/{child.name}/ 未在 metadata 声明，会被当作独立插件页自动发现",
                )
            else:
                report.warn(
                    "views.entry",
                    f"views/{child.name}/ 没有 index.html，宿主会忽略这个目录",
                )

    for locale_file in (
        sorted((root / I18N_DIR).glob("*.json")) if (root / I18N_DIR).is_dir() else []
    ):
        try:
            payload = json.loads(read_text(locale_file))
        except Exception:  # noqa: BLE001 - i18n 自身的问题由 check_i18n 报
            continue
        section = payload.get("views") if isinstance(payload, dict) else None
        if not isinstance(section, dict):
            continue
        unknown = [key for key in section if key not in declared]
        if unknown:
            report.warn(
                "views.i18n",
                f"{locale_file.name} 里的 views 键 {', '.join(unknown)} 没有对应的视图声明",
                locale_file.name,
            )

    needs_callback = {
        str(entry.get("target") or "plugin_page")
        for entry in raw
        if isinstance(entry, dict)
    } - {"plugin_page"}
    if needs_callback:
        haystack = "\n".join(read_text(path) for path in iter_python_files(root))
        if "view_result(" not in haystack:
            report.info(
                "views.trigger",
                "声明了消息卡片或工作台视图，但代码里没找到 event.view_result()："
                "这类视图要靠它在处理器里打开",
            )


def check_structure(root: Path, report: Report) -> None:
    main_py = root / "main.py"
    fallback = root / f"{root.name}.py"
    if not main_py.is_file() and not fallback.is_file():
        report.error(
            "structure.main",
            f"既没有 main.py 也没有 {root.name}.py：宿主会跳过这个插件目录",
        )
    elif not main_py.is_file():
        report.warn(
            "structure.main",
            f"没有 main.py，回退用 {fallback.name}（旧式布局）",
            fallback.name,
        )

    for token, label in (
        ("data", "data/"),
        (".venv", ".venv/"),
        ("__pycache__", "__pycache__/"),
    ):
        target = root / token
        if target.exists() and not gitignore_covers(root, token):
            report.error(
                "structure.gitignore",
                f"{label} 存在且 .gitignore 未覆盖，运行时数据可能被提交",
            )
    if not gitignore_covers(root, "*.pyc") and not gitignore_covers(
        root, "__pycache__"
    ):
        report.error("structure.gitignore", ".gitignore 未覆盖 __pycache__/ 与 *.pyc")

    has_requirements = (root / "requirements.txt").is_file()
    third_party: dict[str, tuple[str, int]] = {}
    local_modules = local_module_names(root)
    trees: list[tuple[Path, ast.AST]] = []
    for path in iter_python_files(root):
        if is_test_scaffolding(root, path):
            continue
        try:
            trees.append((path, ast.parse(read_text(path), filename=str(path))))
        except SyntaxError as exc:
            report.error("structure.syntax", f"{path.name} 语法错误：{exc}", path.name)
    for path, tree in trees:
        for mod, lineno, is_relative in collect_imports(tree):
            if is_relative:
                continue
            root_mod = module_root(mod)
            if (
                not root_mod
                or root_mod == "astrbot"
                or root_mod in STDLIB
                or root_mod in local_modules
            ):
                continue
            third_party.setdefault(root_mod, (path.name, lineno))

    if third_party and not has_requirements:
        report.error(
            "structure.requirements",
            "有第三方依赖但没有 requirements.txt：用户安装插件时会 ModuleNotFound（"
            + ", ".join(sorted(third_party))
            + "）",
        )
    elif third_party and has_requirements:
        declared = _normalize_dist(read_text(root / "requirements.txt"))
        missing = [
            name
            for name in sorted(third_party)
            if _normalize_dist(name) not in declared
        ]
        if missing:
            report.warn(
                "structure.requirements",
                "requirements.txt 里可能漏了这些第三方包：" + ", ".join(missing),
            )


def is_test_scaffolding(root: Path, path: Path) -> bool:
    """测试与冒烟脚本只在本地跑，不进宿主加载路径，import 规则不适用。"""
    try:
        rel = path.relative_to(root)
    except ValueError:
        return False
    if "tests" in rel.parts:
        return True
    return path.name.lower().startswith("smoke_")


def check_import_hygiene(root: Path, report: Report) -> None:
    local_modules = local_module_names(root) - {"main"}
    for path in iter_python_files(root):
        if is_test_scaffolding(root, path):
            continue
        try:
            tree = ast.parse(read_text(path), filename=str(path))
        except SyntaxError:
            continue
        for mod, lineno, is_relative in collect_imports(tree):
            if is_relative:
                continue
            root_mod = module_root(mod)
            if root_mod == "requests" or mod == "requests":
                report.error(
                    "import.requests",
                    f"{path.name}:{lineno} 用了 requests：插件侧必须用 aiohttp/httpx 等异步库",
                    path.name,
                )
            if root_mod in local_modules:
                report.error(
                    "import.sibling",
                    f"{path.name}:{lineno} 以绝对路径导入了兄弟模块 {root_mod!r}："
                    f"必须写 `from .{mod} import ...`，否则宿主加载时 ModuleNotFoundError",
                    path.name,
                )
            if root_mod == root.name:
                report.error(
                    "import.self",
                    f"{path.name}:{lineno} 用插件自身的包名做绝对导入（{mod}）：改为相对导入",
                    path.name,
                )


def check_logging_hygiene(root: Path, report: Report) -> None:
    """审核扫整个仓库，测试里的标准库 logging 同样会被驳回。"""
    for path in iter_python_files(root):
        try:
            tree = ast.parse(read_text(path), filename=str(path))
        except SyntaxError:
            continue
        for mod, lineno, is_relative in collect_imports(tree):
            if is_relative or module_root(mod) != "logging":
                continue
            rel = path.relative_to(root)
            report.error(
                "logging.stdlib",
                f"{rel}:{lineno} 导入了标准库 logging：日志统一用 "
                f"`from astrbot.api import logger`，跨宿主共享的模块由调用方注入记录器",
                str(rel),
            )


def walk_schema(node: object, prefix: str, report: Report, where: str) -> None:
    if not isinstance(node, dict):
        return
    for key, spec in node.items():
        if not isinstance(spec, dict):
            report.warn(
                "schema.structure", f"{where} 的 {prefix}{key} 不是对象，跳过", where
            )
            continue
        here = f"{prefix}{key}"
        type_name = spec.get("type")
        if type_name is None:
            report.error(
                "schema.type", f"{where}: 配置项 {here} 缺少必填的 type", where
            )
        elif isinstance(type_name, str) and type_name not in SUPPORTED_SCHEMA_TYPES:
            report.warn(
                "schema.type",
                f"{where}: 配置项 {here} 的 type={type_name!r} 不在已知类型集合内",
                where,
            )
        if "default" in spec and spec["default"] is None:
            report.error(
                "schema.default",
                f'{where}: 配置项 {here} 的 default 是 null；请改用 ""/0/false/[]/{{}}',
                where,
            )
        options = spec.get("options")
        labels = spec.get("labels")
        subtitles = spec.get("subtitles")
        if labels is not None:
            if not isinstance(options, list):
                report.error(
                    "schema.labels",
                    f"{where}: 配置项 {here} 有 labels 但没有 options",
                    where,
                )
            elif not isinstance(labels, list) or len(labels) != len(options):
                got = len(labels) if isinstance(labels, list) else "非列表"
                report.error(
                    "schema.labels",
                    f"{where}: 配置项 {here} 的 labels 长度（{got}）必须与 options（{len(options)}）相等",
                    where,
                )
        if (
            isinstance(subtitles, list)
            and isinstance(options, list)
            and len(subtitles) > len(options)
        ):
            report.warn(
                "schema.subtitles",
                f"{where}: 配置项 {here} 的 subtitles 比 options 长，多出的条目不会生效",
                where,
            )
        if type_name == "object" and not isinstance(spec.get("items"), dict):
            report.error(
                "schema.items",
                f"{where}: 配置项 {here} 的 type 是 object，但缺少对象类型的 items；宿主读取时会失败",
                where,
            )
        items = spec.get("items")
        if isinstance(items, dict):
            walk_schema(items, f"{here}.", report, where)
        templates = spec.get("templates")
        if isinstance(templates, dict):
            for tmpl_name, tmpl in templates.items():
                if isinstance(tmpl, dict) and isinstance(tmpl.get("items"), dict):
                    walk_schema(
                        tmpl["items"], f"{here}.templates.{tmpl_name}.", report, where
                    )
        template_schema = spec.get("template_schema")
        if isinstance(template_schema, dict):
            walk_schema(template_schema, f"{here}.template_schema.", report, where)


def check_schema(root: Path, report: Report) -> dict:
    schema_path = root / "_conf_schema.json"
    if not schema_path.is_file():
        report.info("schema.absent", "没有 _conf_schema.json（无配置项时正常）")
        return {}
    try:
        schema = json.loads(read_text(schema_path))
    except Exception as exc:  # noqa: BLE001
        report.error(
            "schema.parse", f"解析 _conf_schema.json 失败：{exc}", schema_path.name
        )
        return {}
    if not isinstance(schema, dict):
        report.error(
            "schema.parse", "_conf_schema.json 顶层必须是对象", schema_path.name
        )
        return {}
    walk_schema(schema, "", report, schema_path.name)
    return schema


def flatten_keys(node: object, prefix: str = "") -> set[str]:
    keys: set[str] = set()
    if isinstance(node, dict):
        for key, value in node.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            keys.add(path)
            keys |= flatten_keys(value, path)
    return keys


def check_i18n(root: Path, report: Report, schema: dict) -> None:
    i18n_dir = root / I18N_DIR
    if not i18n_dir.is_dir():
        return
    files = sorted(i18n_dir.glob("*.json"))
    if not files:
        report.warn("i18n.empty", f"{I18N_DIR.as_posix()}/ 下没有任何语言文件")
        return
    key_sets: dict[str, set[str]] = {}
    for path in files:
        rel = f"{I18N_DIR.as_posix()}/{path.name}"
        size = path.stat().st_size
        if size > I18N_MAX_BYTES:
            report.error(
                "i18n.size",
                f"{rel} 有 {size} 字节，超过 1 MB 上限，宿主会直接跳过这个语言文件",
                rel,
            )
        locale = path.stem
        if len(locale) > 32:
            report.warn(
                "i18n.locale", f"{rel} 的 locale 名过长（{len(locale)} 字符）", rel
            )
        if not re.match(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$", locale):
            report.warn(
                "i18n.locale",
                f"{rel} 的 locale 名不像 <lang>-<REGION>，例如 zh-CN",
                rel,
            )
        try:
            data = json.loads(read_text(path))
        except Exception as exc:  # noqa: BLE001
            report.error("i18n.parse", f"{rel} 不是合法 JSON：{exc}", rel)
            continue
        if not isinstance(data, dict):
            report.error(
                "i18n.parse", f"{rel} 的内容必须是 JSON object（宿主会跳过它）", rel
            )
            continue
        keys = flatten_keys(data)
        key_sets[path.name] = keys
        unknown_sections = {key.split(".")[0] for key in keys} - {
            "metadata",
            "config",
            "views",
            "pages",
        }
        if unknown_sections:
            report.warn(
                "i18n.section",
                f"{rel} 里有非预期顶层键：{', '.join(sorted(unknown_sections))}",
                rel,
            )
        config_prefix = "config."
        if schema:
            for key in sorted(keys):
                if not key.startswith(config_prefix):
                    continue
                parts = key[len(config_prefix) :].split(".")
                if parts and parts[0] not in schema:
                    report.warn(
                        "i18n.config",
                        f"{rel} 里的 {key} 对应的配置项不在 _conf_schema.json 中",
                        rel,
                    )
    # 反向覆盖按宿主 config.<路径>.<属性> 的规则逐字段检查。
    if schema and key_sets:
        base = sorted(key_sets)[0]
        have = {k[len("config.") :] for k in key_sets[base] if k.startswith("config.")}
        missing: list[str] = []

        def collect_text_fields(node: dict, prefix: str = "") -> None:
            for field, spec in node.items():
                if not isinstance(spec, dict):
                    continue
                path = f"{prefix}{field}"
                for suffix in ("description", "hint"):
                    if spec.get(suffix) and f"{path}.{suffix}" not in have:
                        missing.append(f"{path}.{suffix}")
                if isinstance(spec.get("items"), dict):
                    collect_text_fields(spec["items"], f"{path}.")
                templates = spec.get("templates")
                if isinstance(templates, dict):
                    for template_name, template in templates.items():
                        if isinstance(template, dict) and isinstance(
                            template.get("items"), dict
                        ):
                            collect_text_fields(
                                template["items"], f"{path}.templates.{template_name}."
                            )
                if isinstance(spec.get("template_schema"), dict):
                    collect_text_fields(
                        spec["template_schema"], f"{path}.template_schema."
                    )

        collect_text_fields(schema)
        if missing:
            report.warn(
                "i18n.coverage",
                f"_conf_schema.json 里有 {len(missing)} 处 description/hint 没有对应 i18n 条目"
                f"（{', '.join(sorted(missing)[:5])}{' 等' if len(missing) > 5 else ''}）；"
                f"这些文案在非默认语言下会回退到中文原文",
                f"{I18N_DIR.as_posix()}/{base}",
            )

    if len(key_sets) > 1:
        names = sorted(key_sets)
        base_name = names[0]
        for other in names[1:]:
            missing = key_sets[base_name] - key_sets[other]
            extra = key_sets[other] - key_sets[base_name]
            if missing or extra:
                detail = []
                if missing:
                    detail.append("缺 " + ", ".join(sorted(missing)[:5]))
                if extra:
                    detail.append("多 " + ", ".join(sorted(extra)[:5]))
                report.warn(
                    "i18n.keys",
                    f"{base_name} 与 {other} 的键不一致（{'；'.join(detail)}）",
                )


WRITE_CALL_RE = re.compile(r"open\(\s*(['\"])(?P<lit>[^'\"]*)\1\s*,\s*['\"][wax]", re.S)


def check_persistence(root: Path, report: Report) -> None:
    for path in iter_python_files(root):
        try:
            tree = ast.parse(read_text(path), filename=str(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            name = func.id if isinstance(func, ast.Name) else getattr(func, "attr", "")
            if (
                name == "open"
                and len(node.args) >= 2
                and isinstance(node.args[1], ast.Constant)
            ):
                mode = node.args[1].value
                if isinstance(mode, str) and any(
                    flag in mode for flag in ("w", "a", "x")
                ):
                    target = node.args[0]
                    if isinstance(target, ast.Constant) and isinstance(
                        target.value, str
                    ):
                        lowered = target.value.replace("\\", "/").lower()
                        if "data" not in lowered:
                            report.warn(
                                "persistence.path",
                                f"{path.name}:{node.lineno} 以写模式打开字面量路径 {target.value!r}："
                                "持久化数据应落在 data/ 下（宿主更新/重装会覆盖插件目录）",
                                path.name,
                            )
            elif name in ("write_text", "write_bytes", "mkdir", "makedirs"):
                source = ast.unparse(node) if hasattr(ast, "unparse") else ""
                if source and "data" not in source.lower() and "Path(" in source:
                    report.info(
                        "persistence.review",
                        f"{path.name}:{node.lineno} 的 {name}() 目标路径看不出落 data/，人工确认一下",
                        path.name,
                    )


def check_logo(root: Path, report: Report) -> None:
    path = root / LOGO_FNAME
    if not path.is_file():
        report.info("logo.absent", f"没有 {LOGO_FNAME}：插件列表用默认图标")
        return
    try:
        raw = path.read_bytes()[:24]
    except OSError as exc:  # noqa: BLE001
        report.warn("logo.read", f"读取 {LOGO_FNAME} 失败：{exc}", LOGO_FNAME)
        return
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        report.warn(
            "logo.format",
            f"{LOGO_FNAME} 不是 PNG 文件；宿主按固定文件名取图，建议转成 PNG",
            LOGO_FNAME,
        )
        return
    width = int.from_bytes(raw[16:20], "big")
    height = int.from_bytes(raw[20:24], "big")
    if width and height and width != height:
        report.warn(
            "logo.shape",
            f"{LOGO_FNAME} 尺寸 {width}x{height}：官方要求 1:1，非正方形图标会被裁切/拉伸",
            LOGO_FNAME,
        )
    if max(width, height) < 64:
        report.warn(
            "logo.shape",
            f"{LOGO_FNAME} 尺寸 {width}x{height} 过小，建议 256x256",
            LOGO_FNAME,
        )


HANDLER_DECORATORS = {
    "command",
    "command_group",
    "event_message_type",
    "llm_tool",
    "on_llm_request",
    "on_llm_response",
    "on_waiting_llm_request",
    "on_agent_begin",
    "on_agent_done",
    "on_using_llm_tool",
    "on_llm_tool_respond",
    "on_decorating_result",
    "after_message_sent",
    "on_platform_loaded",
    "on_astrbot_loaded",
    "on_plugin_error",
    "on_plugin_loaded",
    "on_plugin_unloaded",
    "button_action",
    "ui_action",
}


def check_handler_docs_and_buttons(root: Path, report: Report) -> None:
    """处理器应有 docstring（面板「插件行为」的描述来源），按钮回调 ID 应带插件前缀。"""

    def decorator_names(node: ast.AST) -> list[tuple[str, ast.AST | None]]:
        found: list[tuple[str, ast.AST | None]] = []
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return found
        for dec in node.decorator_list:
            call = dec if isinstance(dec, ast.Call) else None
            target = call.func if call else dec
            attr = (
                target.attr
                if isinstance(target, ast.Attribute)
                else getattr(target, "id", "")
            )
            found.append((attr, dec))
        return found

    for path in iter_python_files(root):
        try:
            tree = ast.parse(read_text(path), filename=str(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for attr, dec in decorator_names(node):
                if attr not in HANDLER_DECORATORS:
                    continue
                if not ast.get_docstring(node):
                    report.warn(
                        "handler.docstring",
                        f"{path.name}:{node.lineno} {node.name} 没有 docstring："
                        "插件详情页「插件行为」会显示「无描述」",
                        path.name,
                    )
                if attr not in ("button_action", "ui_action"):
                    continue
                call = dec if isinstance(dec, ast.Call) else None
                arg = (
                    call.args[0]
                    if call.args
                    else next(
                        (
                            keyword.value
                            for keyword in call.keywords
                            if keyword.arg in ("action_id", "action")
                        ),
                        None,
                    )
                )
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    if ":" not in arg.value:
                        label = "按钮" if attr == "button_action" else "视图交互"
                        report.warn(
                            f"{attr}.action_id",
                            f"{path.name}:{node.lineno} {label} action_id={arg.value!r} 建议带插件前缀"
                            "（如 my_plugin:confirm），避免与其它插件冲突",
                            path.name,
                        )


def check_logo_and_handlers(root: Path, report: Report) -> None:
    check_logo(root, report)
    check_handler_docs_and_buttons(root, report)


# --------------------------------------------------------------------------
# 入口
# --------------------------------------------------------------------------


def run(root: Path, host_root: Path | None) -> Report:
    report = Report()
    if not root.is_dir():
        report.error("root", f"{root} 不是目录")
        return report
    meta = check_metadata(root, report, host_root)
    meta_path = find_metadata_file(root)
    check_views(root, report, meta, read_text(meta_path) if meta_path else None)
    check_structure(root, report)
    check_import_hygiene(root, report)
    check_logging_hygiene(root, report)
    schema = check_schema(root, report)
    check_i18n(root, report, schema)
    check_persistence(root, report)
    check_logo_and_handlers(root, report)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="check_plugin.py",
        description="AstrBot 插件离线自检（只读，不联网）",
    )
    parser.add_argument("plugin_dir", help="插件目录（含 metadata.yaml 的那一层）")
    parser.add_argument(
        "--host-root", default=None, help="AstrBot 宿主根目录，用于比对 astrbot_version"
    )
    parser.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    args = parser.parse_args(argv)

    root = Path(args.plugin_dir).expanduser().resolve()
    host_root = Path(args.host_root).expanduser().resolve() if args.host_root else None
    report = run(root, host_root)

    errors, warns, infos = (report.count(level) for level in ("error", "warn", "info"))
    if args.json:
        print(
            json.dumps(
                {
                    "plugin_dir": str(root),
                    "summary": {"error": errors, "warn": warns, "info": infos},
                    "items": report.items,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"检查插件：{root}")
        if host_root:
            print(f"宿主根：{host_root}")
        for level, title in (("error", "错误"), ("warn", "警告"), ("info", "提示")):
            items = [item for item in report.items if item["level"] == level]
            if not items:
                continue
            print(f"\n[{title}] {len(items)} 条")
            for item in items:
                where = f" ({item['path']})" if item.get("path") else ""
                print(f"  - {item['code']}: {item['message']}{where}")
        print(f"\n合计：error {errors} · warn {warns} · info {infos}")
        if errors:
            print("有 error：修完再提交/上架。")
        elif warns:
            print("无 error，但有 warn：逐条确认。")
        else:
            print("未发现问题。")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
