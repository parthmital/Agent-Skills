#!/usr/bin/env python3
"""Check This Repository's Own Conventions, Which Generic Skill Linters Do Not Know.

Usage: python scripts/check_repo.py
Exits 1 and lists every problem when:
- a SKILL.md front matter has keys other than `name` and `description`,
- a SKILL.md lacks a required section, or its H1 differs from `agents/openai.yaml` display_name,
- `agents/openai.yaml` is missing a field or its default prompt does not name `$<skill>`,
- a file in `references/`, `scripts/`, `assets/`, or `evals/` is not mentioned in its SKILL.md or
  README.md, or breaks the file naming convention (kebab-case, Python snake_case),
- a Markdown heading breaks the heading case convention,
- AGENTS.md names a skill that has no folder, or exceeds its character budget,
- a Claude Code worker definition in `subagent-delegation/assets/claude-code-agents/`
  lacks required front matter fields or is not listed in README.md,
- the README skills table or skill folder count does not match the skill folders,
- the README structure tree misses a tracked file or lists one that does not exist,
- a relative Markdown link or heading anchor does not resolve,
- a `-output-directory` in a skill is used before a command creates it,
- the skillsaw versions in requirements-dev.txt, .skillsaw.yaml, and the active
  environment differ,
- any text file has an em dash, or a semicolon outside Markdown code (the AGENTS.md
  Writing rule: this repository has no code that needs one, except workflow shell).
It also warns, without failing, about `Last verified:` dates older than a quarter.
Spec checks (name format, description length, links) are left to skillsaw.
"""

from __future__ import annotations

import datetime
import importlib.metadata
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
# One Title Case rule for headings here and for UI copy in frontend-design. Skill folders
# are linked into agent harnesses, so keep __pycache__ out of them. Link, fence, and
# punctuation checks come from project-docs.
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "frontend-design" / "scripts"))
sys.path.insert(0, str(ROOT / "project-docs" / "scripts"))
from check_docs import (  # noqa: E402
    link_problems,
    outside_fences,
    punctuation_problems,
    stale_facts,
)
from check_title_case import title_case_problems  # noqa: E402

SECTIONS = (
    "Overview",
    "When to Use",
    "Process",
    "Examples",
    "Common Rationalisations",
    "Red Flags",
    "Verification",
)
OPENAI_FIELDS = ("display_name", "short_description", "default_prompt")
SUPPORT_DIRS = ("references", "scripts", "assets", "evals")
AGENT_FIELDS = ("name", "description", "model", "effort")
AGENTS_DIR = ROOT / "subagent-delegation" / "assets" / "claude-code-agents"
SKIPPED_DIRS = {".git", ".venv", ".cache", ".agent-local", "node_modules"}
TEXT_SUFFIXES = {".md", ".py", ".tex", ".yaml", ".yml", ".toml", ".txt", ".json"}
TEXT_NAMES = {".gitignore", ".gitattributes", ".prettierignore"}
KEBAB_FILE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\.[a-z0-9]+$")
PYTHON_FILE = re.compile(r"^[a-z][a-z0-9_]*\.py$")
AGENTS_MAX_CHARACTERS = 11_000


def front_matter(text: str) -> dict[str, object] | None:
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    data = yaml.safe_load(match.group(1)) if match else None
    return data if isinstance(data, dict) else None


def skill_dirs() -> list[Path]:
    return sorted(p.parent for p in ROOT.glob("*/SKILL.md"))


def check_file_name(skill: str, folder: str, path: Path) -> list[str]:
    pattern = PYTHON_FILE if path.suffix == ".py" else KEBAB_FILE
    if pattern.match(path.name):
        return []
    rule = "snake_case" if path.suffix == ".py" else "kebab-case"
    return [f"{skill}: {folder}/{path.name} Must Be {rule}"]


def check_skill(skill: Path, readme: str) -> list[str]:
    name, problems = skill.name, []
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    front = front_matter(text)
    if front is None or set(front) != {"name", "description"}:
        problems.append(
            f"{name}: Front Matter Must Have Exactly `name` and `description`"
        )
    headings = set(re.findall(r"^## (.+?)\s*$", text, re.MULTILINE))
    problems += [f"{name}: Missing `## {s}`" for s in SECTIONS if s not in headings]

    meta_path = skill / "agents" / "openai.yaml"
    meta = (
        yaml.safe_load(meta_path.read_text(encoding="utf-8"))
        if meta_path.exists()
        else {}
    )
    interface = (meta or {}).get("interface") or {}
    problems += [
        f"{name}: agents/openai.yaml Lacks interface.{field}"
        for field in OPENAI_FIELDS
        if not interface.get(field)
    ]
    if f"${name}" not in str(interface.get("default_prompt", "")):
        problems.append(
            f"{name}: agents/openai.yaml default_prompt Does Not Name ${name}"
        )
    if "allow_implicit_invocation" not in ((meta or {}).get("policy") or {}):
        problems.append(
            f"{name}: agents/openai.yaml Lacks policy.allow_implicit_invocation"
        )
    title = re.search(r"^# (.+?)\s*$", text, re.MULTILINE)
    if title and interface.get("display_name") != title.group(1):
        problems.append(
            f"{name}: H1 `{title.group(1)}` Differs from display_name "
            f"`{interface.get('display_name')}`"
        )

    for folder in SUPPORT_DIRS:
        for path in sorted((skill / folder).rglob("*")):
            relative = path.relative_to(skill).as_posix()
            if "__pycache__" in path.parts or not path.is_file():
                continue
            if relative not in text:
                problems.append(f"{name}: {relative} Is Not Mentioned in SKILL.md")
            if path.name not in readme:
                problems.append(f"{name}: {relative} Is Not Listed in README.md")
            problems += check_file_name(name, folder, path)
    problems += check_output_directories(name, text)
    return problems


def heading_problems(heading: str) -> list[str]:
    """Return the words of one heading that break title case."""
    plain = re.sub(r"`[^`]*`", "Code", heading)
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
    return title_case_problems(plain)


def markdown_files() -> list[Path]:
    return sorted(
        p
        for p in ROOT.rglob("*.md")
        if not SKIPPED_DIRS.intersection(p.relative_to(ROOT).parts)
    )


def check_headings() -> list[str]:
    problems = []
    for path in markdown_files():
        for number, line in outside_fences(path.read_text(encoding="utf-8")):
            match = re.match(r"#{1,6} (.+?)\s*$", line)
            wrong = heading_problems(match.group(1)) if match else []
            if wrong:
                where = f"{path.relative_to(ROOT).as_posix()}:{number}"
                problems.append(f"{where}: Heading Case of {', '.join(wrong)}")
    return problems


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


def check_agents_file(agents: str, names: list[str]) -> list[str]:
    """Every backticked kebab-case name with a hyphen in AGENTS.md is a skill or a worker."""
    known = {*names, *(path.stem for path in AGENTS_DIR.glob("*.md"))}
    used = set(re.findall(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`", agents))
    problems = [
        f"AGENTS.md Names `{name}`, Which Is Not a Skill Folder or Worker"
        for name in sorted(used - known)
    ]
    if len(agents) > AGENTS_MAX_CHARACTERS:
        problems.append(
            f"AGENTS.md Has {len(agents)} Characters, Over {AGENTS_MAX_CHARACTERS}: It Loads "
            "in Every Session, So Move Detail into the Skill That Owns It"
        )
    return problems


def check_links() -> list[str]:
    return [
        f"{path.relative_to(ROOT).as_posix()}: {problem}"
        for path in markdown_files()
        for problem in link_problems(path)
    ]


def tree_paths(readme: str) -> list[str]:
    """File and folder paths drawn in the README structure tree."""
    tree = re.search(
        r"^## Repository Structure\n+```text\n(.*?)^```",
        readme,
        re.MULTILINE | re.DOTALL,
    )
    stack: list[str] = []
    paths = []
    for line in (tree.group(1) if tree else "").splitlines():
        match = re.match(r"((?:\|   |    )*)(?:\|--|`--) (.+)$", line)
        if match:
            depth = len(match.group(1)) // 4
            stack = [*stack[:depth], match.group(2).strip("/")]
            paths.append("/".join(stack))
    return paths


def check_tree(readme: str, files: list[str], names: list[str]) -> list[str]:
    """Compare the tree with the repository's files. `<skill>/...` stands for every skill."""
    drawn = set()
    for path in tree_paths(readme):
        head, _, rest = path.partition("/")
        drawn |= (
            {f"{n}/{rest}".strip("/") for n in names} if head == "<skill>" else {path}
        )
    folders = {
        "/".join(parts[:end])
        for parts in (file.split("/") for file in files)
        for end in range(1, len(parts))
    }
    problems = [
        f"README Structure Tree Lists `{path}`, Which Does Not Exist"
        for path in sorted(drawn - set(files) - folders)
    ]
    problems += [
        f"README Structure Tree Lacks `{path}`" for path in sorted(set(files) - drawn)
    ]
    return problems


def repository_files() -> list[str]:
    """Tracked and new files, without ignored or deleted ones."""
    listing = subprocess.run(  # noqa: S603 (fixed arguments)
        [
            shutil.which("git") or "git",
            "ls-files",
            "-z",
            "--cached",
            "--others",
            "--exclude-standard",
        ],
        cwd=ROOT,
        capture_output=True,
        check=True,
        encoding="utf-8",
    ).stdout
    return sorted({f for f in listing.split("\0") if f and (ROOT / f).exists()})


def check_output_directories(name: str, text: str) -> list[str]:
    """pdflatex does not create its output folder, so a skill must create it first."""
    problems = []
    for match in re.finditer(r"-output-directory[ =](\S+)", text):
        folder, before = match.group(1), text[: match.start()]
        if not re.search(rf"(?:mkdir|New-Item)[^\n]*{re.escape(folder)}", before):
            problems.append(f"{name}: `{folder}` Is Used Before a Command Creates It")
    return problems


def check_skillsaw_version(requirements: str, config: str, installed: str) -> list[str]:
    pin = re.search(r"^skillsaw==(\S+)", requirements, re.MULTILINE)
    setting = re.search(r"^version: (\S+)", config, re.MULTILINE)
    versions = {
        "requirements-dev.txt": pin.group(1) if pin else "none",
        ".skillsaw.yaml": setting.group(1) if setting else "none",
        "The Active Environment": installed,
    }
    if len(set(versions.values())) == 1:
        return []
    listed = ", ".join(f"{version} in {where}" for where, version in versions.items())
    return [f"Versions of `skillsaw` Differ: {listed}"]


def check_agent_definitions(readme: str) -> list[str]:
    problems = []
    for path in sorted(AGENTS_DIR.glob("*.md")):
        where = f"{AGENTS_DIR.name}/{path.name}"
        front = front_matter(path.read_text(encoding="utf-8")) or {}
        problems += [
            f"{where}: Front Matter Lacks `{field}`"
            for field in AGENT_FIELDS
            if not front.get(field)
        ]
        if front.get("name") != path.stem:
            problems.append(f"{where}: `name` Must Equal the File Name `{path.stem}`")
        if not KEBAB_FILE.match(path.name):
            problems.append(f"{where}: File Name Must Be Kebab-Case")
        if where not in readme:
            problems.append(f"{where} Is Not Listed in README.md")
    return problems


def check_readme(readme: str, names: list[str]) -> list[str]:
    problems = []
    table = re.search(r"^## Skills\n(.*?)^## ", readme, re.MULTILINE | re.DOTALL)
    rows = re.findall(
        r"^\| `([a-z0-9-]+)` +\|", table.group(1) if table else "", re.MULTILINE
    )
    if rows != names:
        problems.append(
            f"README Skills Table Lists {rows}, Expected the Skill Folders {names} in Order"
        )
    count = re.search(r"each of the (\d+) skill folders", readme)
    if not count or int(count.group(1)) != len(names):
        problems.append(f"README Must Say `each of the {len(names)} skill folders`")
    return problems


def main() -> int:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    skills = skill_dirs()
    names = [s.name for s in skills]
    problems = check_readme(readme, names)
    problems += check_tree(readme, repository_files(), names)
    problems += check_agents_file(agents, names)
    problems += check_links()
    problems += check_skillsaw_version(
        (ROOT / "requirements-dev.txt").read_text(encoding="utf-8"),
        (ROOT / ".skillsaw.yaml").read_text(encoding="utf-8"),
        importlib.metadata.version("skillsaw"),
    )
    problems += check_agent_definitions(readme)
    problems += check_headings()
    problems += check_punctuation()
    for skill in skills:
        problems += check_skill(skill, readme)
    for path in markdown_files():
        for date in stale_facts(
            path.read_text(encoding="utf-8"), datetime.date.today()
        ):
            where = path.relative_to(ROOT).as_posix()
            print(f"Warning: {where} Was Last Verified {date}. Re-Verify Its Facts.")
    for problem in problems:
        print(f"- {problem}")
    print(f"{len(skills)} Skills Checked, {len(problems)} Problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
