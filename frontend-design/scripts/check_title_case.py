#!/usr/bin/env python3
"""Report User-Facing Strings That Are Not in Title Case.

Usage: python check_title_case.py strings.txt [--allow WORD]...
The file holds one string per line, as collected from the rendered UI (see
references/copy-and-review.md, Copy Pass). Exits 1 and lists every failing line.

Rule: every word starts with a capital, except articles, coordinating conjunctions, and
prepositions of up to four letters, which stay lowercase unless they open or close a
sentence or follow a colon. `in`, `on`, `by`, `to`, and `as` pass either way, because they
are also parts of verbs ("Log In to Continue"). Names with an inner capital (iOS, jQuery),
emails, paths, file names, and units after a number are skipped. A string in all caps fails.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MINOR_WORDS = {
    *("a", "an", "the", "and", "but", "or", "nor", "as", "at", "by", "for"),
    *("from", "in", "into", "of", "on", "onto", "per", "to", "via", "vs", "with"),
}
EITHER_CASE = {"in", "on", "by", "to", "as"}
LOWERCASE_NAMES = {"npm", "npx", "pnpm"}
UNITS = {
    *("ms", "s", "sec", "min", "h", "hr", "px", "rem", "em", "pt", "mm", "cm", "m"),
    *("km", "g", "kg", "ml", "l", "am", "pm", "x"),
}
# Curly quotes, ellipsis, and bullet as code points, so editors cannot swap them.
CURLY = "".join(map(chr, (0x2018, 0x2019, 0x201C, 0x201D)))
SENTENCE_ENDS = (".", "!", "?", ":", chr(0x2026))
CLOSING_MARKS = "\"')" + CURLY
EDGE_PUNCTUATION = "\"'()[]{},.!?:*" + CURLY + chr(0x2026) + chr(0x2022)
# Letters joined by any of these are an email, path, file name, domain, or identifier.
IDENTIFIER_MARKS = set("@/\\_.=<>")


def title_case_problems(text: str, allowed: frozenset[str] = frozenset()) -> list[str]:
    """Return the words of one string that break Title Case."""
    words = text.split()
    cores = [word.strip(EDGE_PUNCTUATION) for word in words]
    letters = [core for core in cores if core.isalpha()]
    if all(core.isupper() for core in letters) and (
        len(letters) > 1 or any(len(core) > 4 for core in letters)
    ):
        return letters

    wrong = []
    for index, core in enumerate(cores):
        previous = words[index - 1] if index else ""
        if (
            not core[:1].isalpha()
            or IDENTIFIER_MARKS.intersection(core)
            or words[index].startswith((".", "-"))
            or core in LOWERCASE_NAMES
            or core in allowed
            or (core[0].islower() and any(letter.isupper() for letter in core))
            or (previous[:1].isdigit() and core in UNITS)
        ):
            continue
        # A quoted '??' ends no sentence, so the word before must hold a letter or digit.
        opens = not previous or (
            any(map(str.isalnum, previous))
            and previous.rstrip(CLOSING_MARKS)[-1:] in SENTENCE_ENDS
        )
        closes = index == len(cores) - 1 or words[index][-1] in ".!?"
        is_minor = core.lower() in MINOR_WORDS and not (opens or closes)
        if is_minor:
            if core != core.lower() and core.lower() not in EITHER_CASE:
                wrong.append(core)
        elif core[0].islower():
            wrong.append(core)
    return wrong


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("strings", type=Path, help="Text File, One String per Line.")
    parser.add_argument(
        "--allow",
        action="append",
        default=[],
        metavar="WORD",
        help="Name Whose Official Form Is Lowercase. Repeatable.",
    )
    args = parser.parse_args()
    lines = args.strings.read_text(encoding="utf-8").splitlines()
    failures = 0
    for number, line in enumerate(lines, 1):
        wrong = title_case_problems(line, frozenset(args.allow))
        if wrong:
            failures += 1
            print(f"Line {number}: {line.strip()}  >> {', '.join(wrong)}")
    print(f"{len(lines)} Strings Checked, {failures} Not in Title Case.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
