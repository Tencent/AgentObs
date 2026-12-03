#!/usr/bin/env python3
"""检查仓库内 Markdown 文件的相对链接是否指向存在的文件。

只检查相对路径链接（跳过 http/https、锚点、mailto）。外部链接交由后续可选的 lychee 检查。
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def check_file(path: pathlib.Path) -> list[str]:
    problems = []
    text = path.read_text(encoding="utf-8")
    for target in LINK_RE.findall(text):
        target = target.strip().strip("<>")
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_path = target.split("#", 1)[0].split("?", 1)[0]
        if not target_path:
            continue
        resolved = (path.parent / target_path).resolve()
        if not resolved.exists():
            problems.append(f"{path.relative_to(ROOT)} -> {target}")
    return problems


def main() -> int:
    problems: list[str] = []
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        problems.extend(check_file(md))

    if problems:
        print("发现失效的相对链接：")
        for p in problems:
            print("  " + p)
        return 1

    print("所有相对链接均有效")
    return 0


if __name__ == "__main__":
    sys.exit(main())
