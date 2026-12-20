#!/usr/bin/env python3
"""Check this repository's own conventions, which generic skill linters do not know.

Usage: python scripts/check_repo.py
Exits 1 and lists every problem when:
- AGENTS.md or a SKILL.md exceeds 500 lines or 3,000 o200k_base tokens,
- the shared workflow owners and skill folders disagree,
- a SKILL.md front matter has keys other than `name` and `description`,
- a SKILL.md lacks a required section, or its H1 differs from `agents/openai.yaml` display_name,
- `agents/openai.yaml` is missing a field or its default prompt does not name `$<skill>`,
- a skill contains separate Markdown documentation,
- a support file is unreferenced or breaks the file naming convention,
- a Markdown heading breaks the heading case convention,
- a Markdown prose sentence exceeds the repository's word limit,
- any text file has an em dash or a semicolon outside Markdown code.
Spec checks (name format, description length, links) are left to skillsaw.
"""

from __future__ import annotations

import os
import re
import sys
from itertools import pairwise
from pathlib import Path

import tiktoken
import yaml
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("TIKTOKEN_CACHE_DIR", str(ROOT / ".cache" / "tiktoken"))
MAX_LINES = 500
MAX_TOKENS = 3000
SECTIONS = ("Process", "Verification")
OPENAI_FIELDS = ("display_name", "short_description", "default_prompt")
MAX_SENTENCE_WORDS = 23
SUPPORT_DIRS = ("scripts", "assets", "tools")
SKIPPED_DIRS = {".git", ".venv", ".cache", ".agent-local", "node_modules"}
TEXT_SUFFIXES = {".md", ".py", ".tex", ".yaml", ".yml", ".toml", ".txt", ".json"}
TEXT_NAMES = {".gitignore", ".gitattributes", ".prettierignore"}
# Written as code points so this file does not contain the characters it bans.
SEMICOLON, EM_DASH = chr(0x3B), chr(0x2014)
KEBAB_FILE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\.[a-z0-9]+$")
PYTHON_FILE = re.compile(r"^[a-z][a-z0-9_]*\.py$")
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
SENTENCE_END = re.compile(r"""[.!?]+["'”’)\]]*(?=\s|$)""")
ABBREVIATION = re.compile(r"\b(?:e\.g\.|i\.e\.|vs\.|[A-Z](?:\.[A-Z])+\.)(?=\W|$)")
TASK_MARKER = re.compile(r"\A\[[ xX]\](?=\s)")
MARKDOWN = MarkdownIt().enable("table")
# Title case: these words stay lowercase unless they open the heading or follow a colon.
MINOR_WORDS = {
    *("a", "an", "the", "and", "but", "or", "nor", "as", "at", "by", "for"),
    *("from", "in", "into", "of", "on", "onto", "per", "to", "via", "vs", "with"),
}


def check_instruction_size(path: Path) -> list[str]:
    """Count the whole instruction file, including front matter and code."""
    relative = path.relative_to(ROOT).as_posix()
    if not path.is_file():
        return [f"{relative}: missing instruction file."]
    text = path.read_text(encoding="utf-8")
    tokens = len(tiktoken.get_encoding("o200k_base").encode_ordinary(text))
    lines = len(text.splitlines())
    return [
        f"{relative}: {count} {unit} (maximum {limit})."
        for count, unit, limit in (
            (lines, "lines", MAX_LINES),
            (tokens, "tokens", MAX_TOKENS),
        )
        if count > limit
    ]


def front_matter(text: str) -> dict | None:
    match = FRONT_MATTER.match(text)
    data = yaml.safe_load(match.group(1)) if match else None
    return data if isinstance(data, dict) else None


def skill_dirs() -> list[Path]:
    return sorted(p.parent for p in ROOT.glob("*/SKILL.md"))


def check_workflow_owners(skills: list[Path]) -> list[str]:
    """Compare skill names in the guide's ownership section with discovery."""
    guide = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    section = guide.partition("### Workflow Owners\n")[2].partition("\n#")[0]
    listed = set(re.findall(r"`([a-z0-9-]+)`", section))
    discovered = {skill.name for skill in skills}
    return [
        f"AGENTS.md: missing SKILL.md for {name}."
        for name in sorted(listed - discovered)
    ] + [
        f"AGENTS.md: list {name} under Workflow Owners."
        for name in sorted(discovered - listed)
    ]


def check_file_name(skill: str, folder: str, path: Path) -> list[str]:
    pattern = PYTHON_FILE if path.suffix == ".py" else KEBAB_FILE
    if pattern.match(path.name):
        return []
    rule = "snake_case" if path.suffix == ".py" else "kebab-case"
    return [f"{skill}: {folder}/{path.name} must be {rule}"]


def check_skill(skill: Path) -> list[str]:
    name, problems = skill.name, []
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    front = front_matter(text)
    if front is None or set(front) != {"name", "description"}:
        problems.append(
            f"{name}: front matter must have exactly `name` and `description`"
        )
    headings = set(re.findall(r"^## (.+?)\s*$", text, re.MULTILINE))
    problems += [f"{name}: missing `## {s}`" for s in SECTIONS if s not in headings]

    meta_path = skill / "agents" / "openai.yaml"
    meta = (
        yaml.safe_load(meta_path.read_text(encoding="utf-8"))
        if meta_path.exists()
        else {}
    )
    interface = (meta or {}).get("interface") or {}
    problems += [
        f"{name}: agents/openai.yaml lacks interface.{field}"
        for field in OPENAI_FIELDS
        if not interface.get(field)
    ]
    if f"${name}" not in str(interface.get("default_prompt", "")):
        problems.append(
            f"{name}: agents/openai.yaml default_prompt does not name ${name}"
        )
    if "allow_implicit_invocation" not in ((meta or {}).get("policy") or {}):
        problems.append(
            f"{name}: agents/openai.yaml lacks policy.allow_implicit_invocation"
        )
    title = re.search(r"^# (.+?)\s*$", text, re.MULTILINE)
    if title and interface.get("display_name") != title.group(1):
        problems.append(
            f"{name}: H1 `{title.group(1)}` differs from display_name "
            f"`{interface.get('display_name')}`"
        )

    for path in sorted(skill.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(skill).as_posix()
        folder = relative.split("/", 1)[0]
        if path.suffix.lower() == ".md" and relative != "SKILL.md":
            problems.append(f"{name}: move {relative} into SKILL.md")
        elif folder in SUPPORT_DIRS and "__pycache__" not in path.parts:
            if relative not in text:
                problems.append(f"{name}: {relative} is not mentioned in SKILL.md")
            problems += check_file_name(name, folder, path)
    return problems


def heading_problems(heading: str) -> list[str]:
    """Return the words of one heading that break title case."""
    plain = re.sub(r"`[^`]*`", "Code", heading)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    wrong, after_colon = [], True
    for word in plain.split():
        core = word.strip("\"'()[],.!?")
        if core[:1].isalpha():
            minor = core.lower() in MINOR_WORDS and not after_colon
            if (minor and core != core.lower()) or (not minor and core[0].islower()):
                wrong.append(core)
        after_colon = word.endswith(":")
    return wrong


def markdown_files() -> list[Path]:
    return sorted(
        p
        for p in ROOT.rglob("*.md")
        if not SKIPPED_DIRS.intersection(p.relative_to(ROOT).parts)
    )


def check_headings() -> list[str]:
    problems = []
    for path in markdown_files():
        in_fence = False
        lines = path.read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines, 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            match = None if in_fence else re.match(r"#{1,6} (.+?)\s*$", line)
            wrong = heading_problems(match.group(1)) if match else []
            if wrong:
                where = f"{path.relative_to(ROOT).as_posix()}:{number}"
                problems.append(f"{where}: heading case of {', '.join(wrong)}")
    return problems


def sentence_length_problems(text: str) -> list[tuple[int, int]]:
    """Report start lines and word counts for overlong Markdown prose sentences."""
    front = FRONT_MATTER.match(text)
    offset = text.count("\n", 0, front.end()) if front else 0
    body = text[front.end() :] if front else text
    tokens = MARKDOWN.parse(body)
    problems = []
    block_start = 0
    for parent, token in pairwise(tokens):
        if parent.map:
            block_start = parent.map[0]
        if parent.type not in {"paragraph_open", "td_open"} or token.type != "inline":
            continue
        pieces = []
        for part in token.children or []:
            if part.type == "text":
                pieces.append(part.content)
            elif part.type in {"softbreak", "hardbreak"}:
                pieces.append("\n")
            elif part.type in {"code_inline", "image"}:
                pieces.append(" ")
        prose = TASK_MARKER.sub("", "".join(pieces))
        # Mask abbreviation periods without shifting sentence or line positions.
        prose = ABBREVIATION.sub(lambda match: match[0].replace(".", "_"), prose)
        start = 0
        ends = [match.end() for match in SENTENCE_END.finditer(prose)]
        for end in [*ends, len(prose)]:
            sentence = prose[start:end]
            words = sum(
                any(char.isalnum() for char in word) for word in sentence.split()
            )
            if words > MAX_SENTENCE_WORDS:
                first_word = start + len(sentence) - len(sentence.lstrip())
                line = offset + block_start + prose.count("\n", 0, first_word) + 1
                problems.append((line, words))
            start = end
    return problems


def check_sentence_lengths() -> list[str]:
    return [
        f"{path.relative_to(ROOT).as_posix()}:{line}: "
        f"sentence has {words} words (maximum {MAX_SENTENCE_WORDS})."
        for path in markdown_files()
        for line, words in sentence_length_problems(path.read_text(encoding="utf-8"))
    ]


def punctuation_problems(text: str, is_markdown: bool) -> list[tuple[int, str]]:
    """Return (line number, character name) for each banned character outside Markdown code."""
    found, in_fence = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if is_markdown and line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if is_markdown and in_fence:
            continue
        prose = re.sub(r"`[^`]*`", "", line) if is_markdown else line
        if EM_DASH in line:
            found.append((number, "em dash"))
        if SEMICOLON in prose:
            found.append((number, "semicolon"))
    return found


def check_punctuation() -> list[str]:
    problems = []
    for path in sorted(ROOT.rglob("*")):
        relative = path.relative_to(ROOT)
        if SKIPPED_DIRS.intersection(relative.parts) or not path.is_file():
            continue
        if path.suffix not in TEXT_SUFFIXES and path.name not in TEXT_NAMES:
            continue
        text = path.read_text(encoding="utf-8")
        for number, name in punctuation_problems(text, path.suffix == ".md"):
            problems.append(f"{relative.as_posix()}:{number}: {name}")
    return problems


def main() -> int:
    skills = skill_dirs()
    problems = check_headings()
    problems += check_sentence_lengths()
    problems += check_punctuation()
    problems += check_instruction_size(ROOT / "AGENTS.md")
    if (ROOT / "AGENTS.md").is_file():
        problems += check_workflow_owners(skills)
    for skill in skills:
        problems += check_instruction_size(skill / "SKILL.md")
        problems += check_skill(skill)
    for problem in problems:
        print(f"- {problem}")
    print(f"{len(skills)} skills checked, {len(problems)} problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
