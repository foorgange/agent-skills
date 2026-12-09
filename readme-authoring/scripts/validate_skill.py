#!/usr/bin/env python3
"""Validate the readme-authoring skill repository."""

from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = (
    "SKILL.md",
    "README.md",
    "README.en.md",
    "LICENSE",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "evals/evals.json",
    "scripts/validate_skill.py",
    "scripts/audit_readme.py",
    ".github/workflows/validate.yml",
    "assets/logo.png",
    "references/audit-scorecard.md",
    "references/before-after-examples.md",
    "references/presets.md",
    "references/patterns.md",
    "references/repository-metadata.md",
    "references/templates.md",
)
EMOJI = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
PRIVATE_PATH = re.compile(r"(?:C:\\Users\\|/home/|/Users/)", re.IGNORECASE)
LINK = re.compile(r"!?\[([^\]]*)\]\(([^)]+)\)")
HTML_IMG = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
HTML_A = re.compile(r"<a\b[^>]*>", re.IGNORECASE)
ATTR = re.compile(r"([a-zA-Z_:][-a-zA-Z0-9_:.]*)\s*=\s*(?:\"([^\"]*)\"|'([^']*)')")
FENCE = re.compile(r"^(`{3,}|~{3,})(.*)$")


def strip_fenced_code(text: str) -> str:
    lines = text.splitlines()
    output = []
    fence = None
    for line in lines:
        match = FENCE.match(line)
        if fence is None:
            if match:
                fence = (match.group(1)[0], len(match.group(1)))
                output.append("")
            else:
                output.append(line)
        else:
            output.append("")
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= fence[1]:
                fence = None
    return "\n".join(output)


def attributes(tag: str) -> dict[str, str]:
    return {name: double or single for name, double, single in ATTR.findall(tag)}


def check_files() -> list[str]:
    errors = []
    for name in REQUIRED_FILES:
        if not (ROOT / name).is_file():
            errors.append(f"missing required file: {name}")
    return errors


def check_frontmatter() -> list[str]:
    path = ROOT / "SKILL.md"
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    errors = []
    if not text.startswith("---\n"):
        errors.append("SKILL.md must start with YAML frontmatter")
    if "\nname: readme-authoring\n" not in text:
        errors.append("SKILL.md name must be readme-authoring")
    if not re.search(r"^description: \S.+", text, re.MULTILINE):
        errors.append("SKILL.md needs a non-empty description")
    return errors


def check_markdown() -> list[str]:
    errors = []
    for path in sorted(ROOT.rglob("*.md")):
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT)
        if EMOJI.search(text):
            errors.append(f"{rel}: emoji found")
        if PRIVATE_PATH.search(text):
            errors.append(f"{rel}: private absolute path found")
        fence = None
        for line_number, line in enumerate(text.splitlines(), 1):
            match = FENCE.match(line)
            if not match:
                continue
            marker = match.group(1)[0]
            length = len(match.group(1))
            if fence is None:
                fence = (marker, length)
            elif marker == fence[0] and length >= fence[1]:
                fence = None
        if fence is not None:
            errors.append(f"{rel}: unclosed code fence")

        visible = strip_fenced_code(text)
        for match in LINK.finditer(visible):
            target = match.group(2).strip()
            if target.startswith(("http://", "https://", "mailto:", "tel:")):
                continue
            if target.startswith("#"):
                continue
            local = target.split("#", 1)[0].split(' "', 1)[0]
            if local and not (ROOT / local).exists():
                errors.append(f"{rel}: broken relative link: {target}")
        for tag in HTML_A.finditer(visible):
            href = attributes(tag.group(0)).get("href", "")
            if not href or href.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            local = href.split("#", 1)[0]
            if local and not (ROOT / local).exists():
                errors.append(f"{rel}: broken HTML link: {href}")
    return errors


def check_readme_links() -> list[str]:
    errors = []
    for name in ("README.md", "README.en.md"):
        path = ROOT / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        visible = strip_fenced_code(text)
        anchors = set(re.findall(r'<a id="([^"]+)"></a>', visible))
        for match in LINK.finditer(visible):
            target = match.group(2).strip()
            if target.startswith("#"):
                if target[1:] and target[1:] not in anchors:
                    errors.append(f"{name}: missing anchor: {target}")
                continue
            if target.startswith(("http://", "https://", "mailto:", "tel:")):
                continue
            local = target.split("#", 1)[0].split(' "', 1)[0]
            if local and not (ROOT / local).exists():
                errors.append(f"{name}: broken relative link: {target}")
        for tag in HTML_A.finditer(visible):
            href = attributes(tag.group(0)).get("href", "")
            if href.startswith("#") and href[1:] and href[1:] not in anchors:
                errors.append(f"{name}: missing HTML anchor: {href}")
    return errors


def check_readme_images() -> list[str]:
    errors = []
    for name in ("README.md", "README.en.md"):
        path = ROOT / name
        if not path.is_file():
            continue
        visible = strip_fenced_code(path.read_text(encoding="utf-8"))
        images = []
        for match in LINK.finditer(visible):
            if match.group(0).startswith("!"):
                images.append((match.group(1), match.group(2).strip()))
        for tag in HTML_IMG.finditer(visible):
            attrs = attributes(tag.group(0))
            images.append((attrs.get("alt", ""), attrs.get("src", "")))
        for alt, src in images:
            if not alt.strip():
                errors.append(f"{name}: image missing alt text")
            if not src:
                errors.append(f"{name}: image missing src")
                continue
            if src.startswith(("http://", "https://")):
                if "shields.io" not in src and "api.star-history.com" not in src:
                    errors.append(f"{name}: remote static image is not allowed: {src}")
                continue
            if not (ROOT / src).exists():
                errors.append(f"{name}: missing local image: {src}")
    return errors


def check_bilingual_readme() -> list[str]:
    zh_path = ROOT / "README.md"
    en_path = ROOT / "README.en.md"
    if not zh_path.is_file() or not en_path.is_file():
        return []
    zh = zh_path.read_text(encoding="utf-8")
    en = en_path.read_text(encoding="utf-8")
    errors = []

    def shape(text: str) -> tuple[int, tuple[str, ...], int]:
        headings = len(re.findall(r"^## ", text, re.MULTILINE))
        anchors = tuple(re.findall(r'<a id="([^"]+)"></a>', text))
        table_rows = len(re.findall(r"^\|", text, re.MULTILINE))
        return headings, anchors, table_rows

    if shape(zh) != shape(en):
        errors.append("README.md and README.en.md have different section/table structures")

    def asset_paths(text: str) -> tuple[str, ...]:
        visible = strip_fenced_code(text)
        paths = [match.group(2).strip() for match in LINK.finditer(visible) if match.group(0).startswith("!")]
        paths.extend(attributes(tag.group(0)).get("src", "") for tag in HTML_IMG.finditer(visible))
        return tuple(sorted(path for path in paths if path))

    def code_languages(text: str) -> tuple[str, ...]:
        languages = []
        for line in text.splitlines():
            match = FENCE.match(line)
            if match and match.group(2).strip():
                languages.append(match.group(2).strip())
        return tuple(languages)

    if asset_paths(zh) != asset_paths(en):
        errors.append("README.md and README.en.md use different image assets")
    if code_languages(zh) != code_languages(en):
        errors.append("README.md and README.en.md have different code block languages")

    zh_versions = tuple(re.findall(r"^\| (v\d+\.\d+\.\d+) \|", zh, re.MULTILINE))
    en_versions = tuple(re.findall(r"^\| (v\d+\.\d+\.\d+) \|", en, re.MULTILINE))
    if zh_versions != en_versions:
        errors.append("README.md and README.en.md have different changelog versions")

    for name, text, other in (("README.md", zh, "README.en.md"), ("README.en.md", en, "README.md")):
        title_at = text.find("<h1")
        language_at = text.find(other)
        logo_at = text.find("assets/logo.png")
        if not (0 <= title_at < language_at < logo_at):
            errors.append(f"{name}: expected title, language switcher, then logo")
        if 'width="192" height="192"' not in text:
            errors.append(f"{name}: logo must use the expected 192x192 display size")
        if "style=" in next(line for line in text.splitlines() if "assets/logo.png" in line):
            errors.append(f"{name}: logo must not rely on inline style")
        if text.find("## Star History") > text.find("## License") and name == "README.en.md":
            errors.append(f"{name}: Star History must appear before License")
        if text.find("## Star History") > text.find("## 许可证") and name == "README.md":
            errors.append(f"{name}: Star History must appear before 许可证")
        if "repos=foorgange/readme-authoring&type=Date" not in text:
            errors.append(f"{name}: Star History must target this repository")

    return errors


def check_evals() -> list[str]:
    path = ROOT / "evals/evals.json"
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [f"evals/evals.json: invalid JSON: {error}"]
    errors = []
    cases = data.get("behavior_cases", [])
    triggers = data.get("trigger_queries", {})
    positive = triggers.get("positive", [])
    negative = triggers.get("negative", [])
    if len(cases) < 10:
        errors.append("evals/evals.json: expected at least 10 behavior cases")
    if len(positive) < 10 or len(negative) < 10:
        errors.append("evals/evals.json: expected at least 10 positive and 10 negative trigger queries")
    if len(positive) != len(negative):
        errors.append("evals/evals.json: positive and negative trigger queries must be balanced")
    prompts = [case.get("prompt") for case in cases]
    if any(not prompt for prompt in prompts):
        errors.append("evals/evals.json: behavior case missing prompt")
    if len(prompts) != len(set(prompts)):
        errors.append("evals/evals.json: duplicate behavior prompts")
    all_triggers = positive + negative
    if len(all_triggers) != len(set(all_triggers)):
        errors.append("evals/evals.json: duplicate trigger queries")
    return errors


def check_logo() -> list[str]:
    path = ROOT / "assets/logo.png"
    if not path.is_file():
        return []
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return ["assets/logo.png: not a PNG"]
    if len(data) < 24:
        return ["assets/logo.png: truncated PNG"]
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (512, 512):
        return [f"assets/logo.png: expected 512x512, got {width}x{height}"]
    return []


def main() -> int:
    checks = (
        check_files,
        check_frontmatter,
        check_markdown,
        check_readme_links,
        check_readme_images,
        check_bilingual_readme,
        check_evals,
        check_logo,
    )
    errors = []
    for check in checks:
        errors.extend(check())
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("OK: skill structure, Markdown, bilingual README, links, and logo are valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
