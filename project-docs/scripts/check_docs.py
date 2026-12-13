#!/usr/bin/env python3
"""Check a Repository's Docs Against the Countable Rules in SKILL.md.

Usage: python check_docs.py [ROOT]
Covers the files of the documentation map at the root, and docs/. Exits 1 and lists every
problem: a missing README.md or CHANGELOG.md, links and anchors that do not resolve,
`npm run` scripts that package.json lacks, code fences without a language, non-ASCII
characters, em dashes, semicolons outside code, a missing `Purpose:` line, and docs that
README.md does not link. It warns about `Last verified:` dates older than a quarter.
Whether a statement is true still needs a comparison with the code.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

REQUIRED = ("README.md", "CHANGELOG.md")
MAP = (
    *REQUIRED,
    *("AGENTS.md", "ARCHITECTURE.md", "DATABASE.md", "DESIGN.md"),
    *("SECURITY.md", "RESEARCH.md", "CONTRIBUTING.md"),
)
# README opens with an overview, and AGENTS.md is always read, so neither says when to.
NO_PURPOSE = {"README.md", "AGENTS.md"}
# These record the past, so they may name scripts that no longer exist.
HISTORY = {"CHANGELOG.md", "RESEARCH.md"}
REVERIFY_AFTER_DAYS = 92
# Written as code points so this file does not contain the characters it bans.
SEMICOLON, EM_DASH = chr(0x3B), chr(0x2014)


def outside_fences(text: str) -> list[tuple[int, str]]:
    """Numbered lines that are not in a code fence. Fence lines themselves are left out."""
    kept, in_fence = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        elif not in_fence:
            kept.append((number, line))
    return kept


def punctuation_problems(text: str, is_markdown: bool) -> list[tuple[int, str]]:
    """Return (line number, character name) for each banned character outside Markdown code."""
    found = []
    lines = outside_fences(text) if is_markdown else enumerate(text.splitlines(), 1)
    for number, line in lines:
        prose = re.sub(r"`[^`]*`", "", line) if is_markdown else line
        if EM_DASH in line:
            found.append((number, "Em Dash"))
        if SEMICOLON in prose:
            found.append((number, "Semicolon"))
    return found


def heading_anchors(text: str) -> set[str]:
    """GitHub's anchor for every heading outside code fences."""
    anchors: set[str] = set()
    for _number, line in outside_fences(text):
        match = re.match(r"#{1,6} (.+?)\s*$", line)
        if not match:
            continue
        plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", match.group(1))
        slug = re.sub(r"[^\w\- ]", "", plain.lower()).replace(" ", "-")
        suffix = 0
        while (anchor := f"{slug}-{suffix}" if suffix else slug) in anchors:
            suffix += 1
        anchors.add(anchor)
    return anchors


def link_problems(path: Path) -> list[str]:
    """Relative links and anchors of one Markdown file that do not resolve."""
    problems = []
    text = path.read_text(encoding="utf-8")
    prose = "\n".join(line for _number, line in outside_fences(text))
    prose = re.sub(r"`[^`\n]*`", "", prose)
    for target in re.findall(r"\]\(([^)\s]+)\)", prose):
        if re.match(r"[a-z]+:", target):
            continue
        file_part, _, anchor = target.partition("#")
        linked = (path.parent / file_part) if file_part else path
        if not linked.exists():
            problems.append(f"Link `{target}` Points to a Missing File")
        elif anchor and anchor not in heading_anchors(
            linked.read_text(encoding="utf-8")
        ):
            problems.append(f"Link `{target}` Points to a Missing Heading")
    return problems


def stale_facts(text: str, today: datetime.date) -> list[str]:
    """`Last verified:` dates older than a quarter."""
    dates = re.findall(r"Last verified: (\d{4}-\d{2}-\d{2})", text)
    return [
        date
        for date in dates
        if (today - datetime.date.fromisoformat(date)).days > REVERIFY_AFTER_DAYS
    ]


def untagged_fences(text: str) -> list[int]:
    """Line numbers of opening code fences without a language."""
    found, in_fence = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            if not in_fence and line.strip() == "```":
                found.append(number)
            in_fence = not in_fence
    return found


def missing_npm_scripts(text: str, root: Path) -> list[str]:
    """Scripts that the doc runs at the root and package.json does not define."""
    manifest = root / "package.json"
    if not manifest.exists():
        return []
    defined = json.loads(manifest.read_text(encoding="utf-8")).get("scripts", {})
    used = re.findall(
        r"npm run (?!-)([\w:.-]*\w)(?![^\n`]*--(?:prefix|workspace))", text
    )
    return sorted(set(used) - set(defined))


def doc_problems(path: Path, root: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    problems = link_problems(path)
    problems += [
        f"Line {number}: {name}" for number, name in punctuation_problems(text, True)
    ]
    problems += [
        f"Line {number}: Non-ASCII Character"
        for number, line in enumerate(text.splitlines(), 1)
        if not line.replace(EM_DASH, "").isascii()
    ]
    problems += [
        f"Line {number}: Code Fence Without a Language"
        for number in untagged_fences(text)
    ]
    problems += [
        f"package.json Has No `{name}` Script"
        for name in missing_npm_scripts(text, root)
        if path.name not in HISTORY
    ]
    if path.name in MAP and path.name not in NO_PURPOSE and "Purpose: " not in text:
        problems.append("No `Purpose:` Line")
    return problems


def check(root: Path) -> tuple[list[str], list[str]]:
    """Return (problems, warnings) for every doc of the repository."""
    problems = [f"{name} Is Missing" for name in REQUIRED if not (root / name).exists()]
    warnings = []
    docs = [root / name for name in MAP if (root / name).exists()]
    docs += sorted((root / "docs").rglob("*.md"))
    readme = root / "README.md"
    index = readme.read_text(encoding="utf-8") if readme.exists() else ""
    for path in docs:
        name = path.relative_to(root).as_posix()
        problems += [f"{name}: {problem}" for problem in doc_problems(path, root)]
        if path.parent == root and path != readme and f"({name}" not in index:
            problems.append(f"{name}: README.md Does Not Link It")
        text = path.read_text(encoding="utf-8")
        warnings += [
            f"{name}: Last Verified {date}, Over a Quarter Ago"
            for date in stale_facts(text, datetime.date.today())
        ]
    return problems, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("root", nargs="?", type=Path, default=Path())
    problems, warnings = check(parser.parse_args().root.resolve())
    for warning in warnings:
        print(f"Warning: {warning}")
    for problem in problems:
        print(f"- {problem}")
    print(f"{len(problems)} Problem(s), {len(warnings)} Warning(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
