import datetime
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "heading",
    [
        "Writing and Maintaining Skills",
        "Keep the GPUs Fed",
        "When to Use",
        "`checkov`",
        "Node.js and `npm`",
        "Kaggle Session Limits (2026-10-26)",
        "Step 1: The Plan",
        "Support iOS, iPadOS, and macOS",
    ],
)
def test_heading_case_accepts_title_case(check_repo, heading):
    assert check_repo.heading_problems(heading) == []


@pytest.mark.parametrize(
    ("heading", "wrong"),
    [
        ("Writing And Maintaining Skills", ["And"]),
        ("Table Of Contents", ["Of"]),
        ("Python dependencies", ["dependencies"]),
        ("checkov", ["checkov"]),
    ],
)
def test_heading_case_reports_wrong_words(check_repo, heading, wrong):
    assert check_repo.heading_problems(heading) == wrong


@pytest.mark.parametrize(
    ("folder", "name", "ok"),
    [
        ("references", "latex-fixes.md", True),
        ("references", "fixes_latex.md", False),
        ("assets", "Resume.tex", False),
        ("scripts", "check_paper.py", True),
        ("scripts", "checkPaper.py", False),
    ],
)
def test_file_names_follow_convention(check_repo, folder, name, ok):
    assert (check_repo.check_file_name("skill", folder, Path(name)) == []) is ok


def test_agents_file_reports_unknown_skills_and_size(check_repo):
    names = ["git-commit-and-push"]
    agents = "Use `git-commit-and-push` and `no-such-skill`, worker `task-worker`."
    problems = check_repo.check_agents_file(agents, names)
    assert problems == [
        "AGENTS.md Names `no-such-skill`, Which Is Not a Skill Folder or Worker"
    ]
    long = "x" * (check_repo.AGENTS_MAX_CHARACTERS + 1)
    assert "Loads in Every Session" in check_repo.check_agents_file(long, names)[0]


def test_punctuation_skips_markdown_code_only(check_repo):
    semicolon, em_dash = chr(0x3B), chr(0x2014)
    text = "\n".join(
        [
            f"Prose with a {semicolon} here.",
            f"Inline `a{semicolon} b` is code.",
            "```bash",
            f"cd repo{semicolon} make",
            "```",
            f"A dash {em_dash} here.",
        ]
    )
    assert check_repo.punctuation_problems(text, is_markdown=True) == [
        (1, "Semicolon"),
        (6, "Em Dash"),
    ]
    assert (4, "Semicolon") in check_repo.punctuation_problems(text, is_markdown=False)


def test_check_skill_catches_metadata_section_and_reference_errors(
    check_repo, tmp_path
):
    skill = tmp_path / "demo-skill"
    (skill / "agents").mkdir(parents=True)
    (skill / "references" / "__pycache__").mkdir(parents=True)
    (skill / "references" / "__pycache__" / "ignored.pyc").write_bytes(b"x")
    (skill / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")

    sections = "\n\n".join(f"## {name}\n\nBody." for name in check_repo.SECTIONS)
    valid_skill = (
        "---\nname: demo-skill\ndescription: Use when testing.\n---\n\n"
        "# Demo Skill\n\n"
        f"{sections}\n\n"
        "See [guide](references/guide.md).\n"
    )
    (skill / "SKILL.md").write_text(valid_skill, encoding="utf-8")
    valid_yaml = (
        "interface:\n"
        "  display_name: Demo Skill\n"
        "  short_description: Short\n"
        "  default_prompt: Run $demo-skill here\n"
        "policy:\n"
        "  allow_implicit_invocation: true\n"
    )
    (skill / "agents" / "openai.yaml").write_text(valid_yaml, encoding="utf-8")
    readme = "| `demo-skill/references/guide.md` | Guide |\n"
    assert check_repo.check_skill(skill, readme) == []

    # Break front matter, sections, H1, yaml prompt/policy, and reference links at once.
    broken_skill = (
        "---\nname: demo-skill\ndescription: Use when testing.\nextra: bad\n---\n\n"
        "# Wrong Title\n\n"
        "## Overview\n\nBody.\n"
    )
    (skill / "SKILL.md").write_text(broken_skill, encoding="utf-8")
    broken_yaml = (
        "interface:\n"
        "  display_name: Demo Skill\n"
        "  short_description: Short\n"
        "  default_prompt: Missing skill token\n"
    )
    (skill / "agents" / "openai.yaml").write_text(broken_yaml, encoding="utf-8")
    problems = check_repo.check_skill(skill, "unrelated readme")
    expected_fragments = [
        "Front Matter Must Have Exactly",
        "Missing `## Red Flags`",
        "Differs from display_name",
        "Does Not Name $demo-skill",
        "Lacks policy.allow_implicit_invocation",
        "references/guide.md Is Not Mentioned in SKILL.md",
        "references/guide.md Is Not Listed in README.md",
    ]
    for fragment in expected_fragments:
        assert any(fragment in item for item in problems), fragment


def test_check_headings_skips_fenced_code_blocks_and_flags_bad_prose_headings(
    check_repo, tmp_path, monkeypatch
):
    doc = tmp_path / "doc.md"
    doc.write_text(
        "\n".join(
            [
                "# Good Title",
                "```python",
                "# lowercase comment inside fence",
                "```",
                "## Bad Of Heading",
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(check_repo, "ROOT", tmp_path)
    problems = check_repo.check_headings()
    assert problems == ["doc.md:5: Heading Case of Of"]


def test_check_readme_validates_skill_table_order_and_folder_count(check_repo):
    good = (
        "## Skills\n\n"
        "| Skill | Purpose |\n| --- | --- |\n"
        "| `alpha` | A |\n| `beta` | B |\n\n"
        "## Structure\n\n"
        "each of the 2 skill folders.\n"
    )
    assert check_repo.check_readme(good, ["alpha", "beta"]) == []

    bad = good.replace("| `alpha` | A |\n| `beta` | B |", "| `beta` | B |").replace(
        "each of the 2 skill folders", "each of the 9 skill folders"
    )
    problems = check_repo.check_readme(bad, ["alpha", "beta"])
    assert len(problems) == 2


def test_check_agent_definitions_rejects_invalid_workers(
    check_repo, tmp_path, monkeypatch
):
    agents_dir = tmp_path / "claude-code-agents"
    agents_dir.mkdir()
    monkeypatch.setattr(check_repo, "AGENTS_DIR", agents_dir)

    (agents_dir / "task-worker.md").write_text(
        "---\nname: task-worker\ndescription: Runs tasks.\nmodel: haiku\neffort: medium\n---\n",
        encoding="utf-8",
    )
    assert check_repo.check_agent_definitions("claude-code-agents/task-worker.md") == []

    (agents_dir / "Bad_Name.md").write_text(
        "---\nname: other-name\ndescription: X\nmodel: haiku\n---\n",
        encoding="utf-8",
    )
    problems = check_repo.check_agent_definitions("claude-code-agents/task-worker.md")
    for fragment in [
        "Front Matter Lacks `effort`",
        "Must Equal the File Name `Bad_Name`",
        "File Name Must Be Kebab-Case",
        "claude-code-agents/Bad_Name.md Is Not Listed in README.md",
    ]:
        assert any(fragment in item for item in problems), fragment


def test_links_report_missing_files_and_anchors(check_repo, tmp_path, monkeypatch):
    monkeypatch.setattr(check_repo, "ROOT", tmp_path)
    (tmp_path / "other.md").write_text(
        "# Other\n\n## Use `x` (2026-01-02)\n\n## Same\n\n## Same\n\n"
        "```text\n## Fenced\n```\n",
        encoding="utf-8",
    )
    (tmp_path / "doc.md").write_text(
        "# Doc\n\n[a](other.md#use-x-2026-01-02) [b](other.md#same-1) [c](#doc) "
        "[d](https://x.org/#y) `[e](gone.md)`\n"
        "[f](gone.md) [g](other.md#fenced) [h](#nope)\n",
        encoding="utf-8",
    )
    assert check_repo.check_links() == [
        "doc.md: Link `gone.md` Points to a Missing File",
        "doc.md: Link `other.md#fenced` Points to a Missing Heading",
        "doc.md: Link `#nope` Points to a Missing Heading",
    ]


def test_tree_must_match_the_files(check_repo):
    readme = (
        "## Repository Structure\n\n```text\n.\n|-- docs/\n|   `-- guide.md\n"
        "|-- <skill>/\n|   `-- SKILL.md\n`-- gone.md\n```\n"
    )
    files = ["alpha/SKILL.md", "beta/SKILL.md", "docs/guide.md", "new.md"]
    assert check_repo.check_tree(readme, files, ["alpha", "beta"]) == [
        "README Structure Tree Lists `gone.md`, Which Does Not Exist",
        "README Structure Tree Lacks `new.md`",
    ]


def test_output_directory_must_be_created_first(check_repo):
    compile_step = "run `pdflatex -output-directory .tmp/build Resume.tex`"
    assert check_repo.check_output_directories("s", compile_step) == [
        "s: `.tmp/build` Is Used Before a Command Creates It"
    ]
    created = f"run `mkdir -p .tmp/build`, then {compile_step}"
    assert check_repo.check_output_directories("s", created) == []


@pytest.mark.parametrize(
    ("config", "installed", "agrees"),
    [
        ("0.23.0", "0.23.0", True),
        ("0.22.0", "0.23.0", False),
        ("0.23.0", "0.24.0", False),
    ],
)
def test_skillsaw_versions_must_agree(check_repo, config, installed, agrees):
    problems = check_repo.check_skillsaw_version(
        "ruff==1\nskillsaw==0.23.0\n", f"version: {config}\n", installed
    )
    assert (problems == []) is agrees


def test_stale_facts_after_a_quarter(check_repo):
    text = "Last verified: 2026-01-01. Last verified: 2026-06-01."
    today = datetime.date(2026, 6, 30)
    assert check_repo.stale_facts(text, today) == ["2026-01-01"]
