#!/usr/bin/env python3
"""Check Commit Messages Against the Format in SKILL.md.

Usage: python check_commit_message.py message.txt
       python check_commit_message.py --range origin/main..HEAD
Run the first form before committing and the second before pushing. Exits 1 and lists every
problem: the subject's length and punctuation, the one blank line, body lines that are not
`- ` bullets, AI attribution, em dashes, and semicolons outside inline code. A final block
of `Key: value` trailers is allowed.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

SUBJECT_LIMIT = 72
TRAILER = re.compile(r"^[A-Z][A-Za-z-]+: \S")
AI_NAMES = r"claude|anthropic|codex|openai|chatgpt|copilot|gemini|cursor|devin"
AI_ATTRIBUTION = re.compile(
    rf"co-authored-by:.*(?:{AI_NAMES})|generated (?:with|by) .*(?:{AI_NAMES}|\bai\b)",
    re.IGNORECASE,
)
# Written as code points so this file does not contain the characters it bans.
BANNED = {chr(0x3B): "Semicolon", chr(0x2014): "Em Dash"}


def message_problems(message: str) -> list[str]:
    """Return every way in which one commit message breaks the format."""
    lines = message.rstrip("\n").split("\n")
    subject, body = lines[0], lines[1:]
    problems = []
    if not subject.strip():
        return ["Subject Is Empty"]
    if len(subject) > SUBJECT_LIMIT:
        problems.append(f"Subject Has {len(subject)} Characters, Over {SUBJECT_LIMIT}")
    if not subject[0].isalpha():
        problems.append("Subject Must Start with a Letter")
    if subject.endswith("."):
        problems.append("Subject Must Not End with a Full Stop")

    if body:
        if body[0]:
            problems.append("Line 2 Must Be Blank")
        content = body[1:] if not body[0] else body
        if "" in content:
            split = len(content) - 1 - content[::-1].index("")
            trailers = content[split + 1 :]
            if all(TRAILER.match(line) for line in trailers):
                content = content[:split]
        problems += [
            f"Body Line Is Not a `- ` Bullet: {line[:60]!r}"
            for line in content
            if not line.startswith("- ")
        ]
    for line in lines:
        if AI_ATTRIBUTION.search(line):
            problems.append(f"AI Attribution: {line[:60]!r}")
        prose = re.sub(r"`[^`]*`", "", line)
        problems += [
            f"{name} in {line[:60]!r}" for mark, name in BANNED.items() if mark in prose
        ]
    return problems


def range_messages(revisions: str) -> dict[str, str]:
    """Short hash to message for every commit in a Git revision range."""
    if revisions.startswith("-"):
        raise SystemExit("The Range Must Be a Git Revision Range.")
    output = subprocess.run(  # noqa: S603 (no shell, and options are rejected above)
        [
            shutil.which("git") or "git",
            "log",
            "-z",
            "--no-merges",
            "--format=%h%n%B",
            revisions,
            "--",
        ],
        capture_output=True,
        check=True,
        encoding="utf-8",
    ).stdout
    pairs = (entry.split("\n", 1) for entry in output.split("\0") if entry.strip())
    return dict((head, text) for head, text in pairs)


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("file", nargs="?", type=Path, help="Message File.")
    source.add_argument("--range", metavar="REVISIONS", help="Commits to Check.")
    args = parser.parse_args()
    messages = (
        range_messages(args.range)
        if args.range
        else {args.file.name: args.file.read_text(encoding="utf-8")}
    )
    failed = 0
    for name, message in messages.items():
        for problem in message_problems(message):
            failed += 1
            print(f"{name}: {problem}")
    print(f"{len(messages)} Message(s) Checked, {failed} Problem(s).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
