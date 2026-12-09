#!/usr/bin/env python3
"""Read-only, cross-platform README audit using only the Python standard library."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MARKDOWN_LINK = re.compile(r"!?\[([^\]]*)\]\(([^)]+)\)")
HTML_IMG = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
HTML_A = re.compile(r"<a\b[^>]*>", re.IGNORECASE)
ATTR = re.compile(r"([a-zA-Z_:][-a-zA-Z0-9_:.]*)\s*=\s*(?:\"([^\"]*)\"|'([^']*)')")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
PLACEHOLDER = re.compile(r"\b(?:TODO|TBD|FIXME)\b|example\.com|your[-_](?:project|repo|username|organization|org)\b", re.IGNORECASE)

CATEGORY_KEYWORDS = {
    "install": ("install", "installation", "安装", "环境要求"),
    "usage": ("usage", "quick start", "quickstart", "使用", "快速开始"),
    "configuration": ("configuration", "config", "配置"),
    "api": ("api", "sdk", "reference", "参考"),
    "contributing": ("contributing", "contribution", "贡献"),
    "security": ("security", "vulnerability", "安全"),
    "license": ("license", "许可证", "许可"),
    "changelog": ("changelog", "release notes", "更新日志"),
    "faq": ("faq", "questions", "常见问题"),
    "sponsors": ("sponsor", "赞助"),
    "star_history": ("star history", "star 历史"),
    "roadmap": ("roadmap", "路线图"),
    "benchmarks": ("benchmark", "performance", "基准", "性能"),
    "troubleshooting": ("troubleshooting", "故障排查", "常见问题"),
}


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


def slugify(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\-\s]", "", text, flags=re.UNICODE)
    return re.sub(r"\s+", "-", text)


def parse_attributes(tag: str) -> dict[str, str]:
    return {name: double or single for name, double, single in ATTR.findall(tag)}


def parse_readme(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    visible = strip_fenced_code(text)
    visible_lines = visible.splitlines()
    headings = []
    anchors = set()
    code_blocks = []
    fence = None
    block_language = ""
    block_start = 0

    for number, line in enumerate(lines, 1):
        heading = HEADING.match(line)
        if heading:
            title = heading.group(2).strip()
            headings.append({"level": len(heading.group(1)), "text": title, "line": number})
            anchors.add(slugify(title))
        html_heading = re.search(r"<h1\b[^>]*>(.*?)</h1>", line, re.IGNORECASE)
        if html_heading:
            title = re.sub(r"<[^>]+>", "", html_heading.group(1)).strip()
            headings.append({"level": 1, "text": title, "line": number})
            anchors.add(slugify(title))
        for anchor in re.findall(r'<a\s+id=["\']([^"\']+)["\']', line, re.IGNORECASE):
            anchors.add(anchor)
        match = FENCE.match(line)
        if fence is None:
            if match:
                fence = (match.group(1)[0], len(match.group(1)))
                block_language = match.group(2).strip()
                block_start = number
        else:
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= fence[1]:
                code_blocks.append({"line": block_start, "language": block_language})
                fence = None

    images = []
    for match in MARKDOWN_LINK.finditer(visible):
        if not match.group(0).startswith("!"):
            continue
        images.append({"alt": match.group(1), "src": match.group(2).strip(), "line": visible.count("\n", 0, match.start()) + 1})
    for tag in HTML_IMG.finditer(visible):
        attrs = parse_attributes(tag.group(0))
        images.append({"alt": attrs.get("alt", ""), "src": attrs.get("src", ""), "line": visible.count("\n", 0, tag.start()) + 1})

    links = []
    for match in MARKDOWN_LINK.finditer(visible):
        if match.group(0).startswith("!"):
            continue
        links.append({"text": match.group(1), "target": match.group(2).strip(), "line": visible.count("\n", 0, match.start()) + 1})
    for tag in HTML_A.finditer(visible):
        attrs = parse_attributes(tag.group(0))
        if "href" in attrs:
            links.append({"text": "", "target": attrs["href"], "line": visible.count("\n", 0, tag.start()) + 1})

    categories = []
    for heading in headings:
        title = heading["text"].lower()
        for category, keywords in CATEGORY_KEYWORDS.items():
            if any(keyword in title for keyword in keywords):
                categories.append(category)
                break

    return {
        "file": str(path),
        "bytes": path.stat().st_size,
        "lines": len(lines),
        "headings": headings,
        "anchors": sorted(anchors),
        "code_blocks": code_blocks,
        "images": images,
        "links": links,
        "badge_count": sum(1 for image in images if "shields.io" in image["src"]),
        "raw_html_tags": len(HTML_IMG.findall(visible)) + len(HTML_A.findall(visible)),
        "placeholders": [
            {"line": number, "text": line.strip()}
            for number, line in enumerate(visible_lines, 1)
            if PLACEHOLDER.search(line)
        ],
        "categories": sorted(set(categories)),
    }


def audit(path: Path) -> dict:
    data = parse_readme(path)
    errors = []
    warnings = []
    root = path.parent

    for link in data["links"]:
        target = link["target"]
        if target.startswith(("http://", "https://", "mailto:", "tel:")):
            continue
        if target.startswith("#"):
            if target[1:] and target[1:] not in data["anchors"]:
                errors.append({"line": link["line"], "message": f"missing anchor: {target}"})
            continue
        local = target.split("#", 1)[0]
        if local and not (root / local).exists():
            errors.append({"line": link["line"], "message": f"broken relative link: {target}"})

    for image in data["images"]:
        src = image["src"]
        if not image["alt"].strip():
            errors.append({"line": image["line"], "message": "image missing alt text"})
        if not src:
            errors.append({"line": image["line"], "message": "image missing src"})
            continue
        if src.startswith(("http://", "https://")):
            if "shields.io" not in src:
                warnings.append({"line": image["line"], "message": f"remote static image: {src}"})
            continue
        if not (root / src).exists():
            errors.append({"line": image["line"], "message": f"missing local image: {src}"})

    if not any(heading["level"] == 1 for heading in data["headings"]):
        warnings.append({"message": "no H1 heading found"})
    if not data["code_blocks"]:
        warnings.append({"message": "no fenced code block found"})
    if data["placeholders"]:
        warnings.append({"message": f"placeholder markers found: {len(data['placeholders'])}"})

    data["errors"] = errors
    data["warnings"] = warnings
    return data


def print_text(result: dict) -> None:
    print(f"README: {result['file']}")
    print(f"Size: {result['bytes']} bytes, {result['lines']} lines")
    print(f"Headings: {len(result['headings'])}, code blocks: {len(result['code_blocks'])}, badges: {result['badge_count']}")
    print(f"Categories: {', '.join(result['categories']) or 'none detected'}")
    for error in result["errors"]:
        print(f"ERROR line {error.get('line', '-')}: {error['message']}")
    for warning in result["warnings"]:
        print(f"WARN line {warning.get('line', '-')}: {warning['message']}")
    if not result["errors"] and not result["warnings"]:
        print("No mechanical issues found.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a README without modifying it.")
    parser.add_argument("readme", type=Path)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    parser.add_argument("--strict", action="store_true", help="exit 1 when errors are found")
    args = parser.parse_args()

    if not args.readme.is_file():
        print(f"ERROR: file not found: {args.readme}", file=sys.stderr)
        return 2

    result = audit(args.readme)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_text(result)
    return 1 if args.strict and result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
