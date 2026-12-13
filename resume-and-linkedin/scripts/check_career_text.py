#!/usr/bin/env python3
"""Check a Resume or a LinkedIn Description Against the Countable Rules in SKILL.md.

Usage: python check_career_text.py resume Resume.tex [--log build/Resume.log] [--before OLD.tex]
       python check_career_text.py linkedin description.txt --kind project|experience
Exits 1 and lists every problem. Resume: page count (from the LaTeX log), one `\\textbf` per
bullet, no opening verb more than twice, and a layout unchanged from --before. LinkedIn:
characters, one opening sentence, and 3 to 6 bullets. Both: buzzwords, em dashes, and
semicolons. Whether a claim is true still needs a reader with the source documents.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

LIMITS = {"project": 500, "experience": 1000}
BULLET_GUIDE = 240
BUZZWORDS = re.compile(
    r"\b(innovative|cutting-edge|seamless(?:ly)?|revolutionary|passionate|world-class"
    r"|state-of-the-art|synergy|leverag\w+)\b",
    re.IGNORECASE,
)
# Written as code points so this file does not contain the characters it looks for.
SEMICOLON, EM_DASH, BULLET = chr(0x3B), chr(0x2014), chr(0x2022)


def macro_arguments(tex: str, macro: str) -> list[str]:
    """Return the first brace argument of every use of a macro, nested braces included."""
    found = []
    for match in re.finditer(rf"\\{macro}\s*\{{", tex):
        depth, position = 1, match.end()
        while position < len(tex) and depth:
            escaped = tex[position - 1] == "\\"
            if not escaped:
                depth += {"{": 1, "}": -1}.get(tex[position], 0)
            position += 1
        found.append(tex[match.end() : position - 1])
    return found


def layout(tex: str) -> str:
    """The preamble without the values of the personal data macros."""
    preamble = tex.split(r"\begin{document}")[0]
    return re.sub(r"(\\newcommand\{\\\w+\})\{[^{}]*\}[ \t]*\n", r"\1\n", preamble)


def wording_problems(text: str) -> list[str]:
    problems = [f"Buzzword: {word}" for word in BUZZWORDS.findall(text)]
    if EM_DASH in text or "---" in text:
        problems.append("Em Dash")
    if SEMICOLON in text:
        problems.append("Semicolon")
    return problems


def resume_problems(tex: str, log: str | None, before: str | None) -> list[str]:
    tex = re.sub(r"(?<!\\)%.*", "", tex)
    body = tex.split(r"\begin{document}")[-1]
    problems = []
    if log is not None:
        pages = re.search(r"Output written on [^(]*\((\d+) page", log)
        if not pages:
            problems.append("The Log Shows No Finished PDF")
        elif pages.group(1) != "1":
            problems.append(f"The Resume Has {pages.group(1)} Pages, Not 1")
    if before is not None:
        old = re.sub(r"(?<!\\)%.*", "", before)
        if layout(old) != layout(tex):
            problems.append("The Preamble or a Macro Definition Changed")
        sections = re.compile(r"\\section\{([^}]*)\}")
        if sections.findall(old) != sections.findall(tex):
            problems.append("The Section Headings or Their Order Changed")

    items = macro_arguments(body, "resumeItem")
    openers = Counter(word.group() for i in items if (word := re.match(r"\w+", i)))
    problems += [
        f"{verb} Opens {count} Bullets, Over 2"
        for verb, count in openers.items()
        if count > 2
    ]
    for item in items:
        bold = item.count(r"\textbf{")
        if bold != 1:
            problems.append(f"{bold} Bold Phrases, Not 1: {item[:50]}")
        plain = re.sub(r"\\\w+\{|[{}\\]", "", item)
        if len(plain) > BULLET_GUIDE:
            problems.append(f"{len(plain)} Characters, About 200 Expected: {item[:50]}")
    return problems + wording_problems(body)


def linkedin_problems(text: str, kind: str) -> list[str]:
    text = text.strip()
    lines = [line for line in text.splitlines() if line.strip()]
    bullets = [line for line in lines if line.startswith(BULLET)]
    problems = []
    if len(text) > LIMITS[kind]:
        problems.append(f"{len(text)} Characters, Over {LIMITS[kind]}")
    if not lines or lines[0].startswith(BULLET):
        problems.append("No Opening Sentence Before the Bullets")
    if not 3 <= len(bullets) <= 6:
        problems.append(f"{len(bullets)} Bullets, Expected 3 to 6")
    if len(lines) - len(bullets) > 1:
        problems.append("More Than One Line Is Not a Bullet")
    return problems + wording_problems(text)


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    resume = commands.add_parser("resume", help="Check a LaTeX Resume.")
    resume.add_argument("file", type=Path)
    resume.add_argument("--log", type=Path, help="Log of the Last Compile.")
    resume.add_argument("--before", type=Path, help="The Resume Before the Edit.")
    linkedin = commands.add_parser("linkedin", help="Check a LinkedIn Description.")
    linkedin.add_argument("file", type=Path)
    linkedin.add_argument("--kind", choices=sorted(LIMITS), required=True)
    args = parser.parse_args()

    text = args.file.read_text(encoding="utf-8")
    if args.command == "resume":
        log, before = (
            path.read_text(encoding="utf-8", errors="replace") if path else None
            for path in (args.log, args.before)
        )
        problems = resume_problems(text, log, before)
        if log is None:
            print("Page Count Not Checked: Pass --log.")
    else:
        print(f"{len(text.strip())} of {LIMITS[args.kind]} Characters.")
        problems = linkedin_problems(text, args.kind)
    for problem in problems:
        print(f"- {problem}")
    print(f"{len(problems)} Problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
