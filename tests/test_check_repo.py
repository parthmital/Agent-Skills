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


def test_intent_map_reports_missing_and_unknown_skills(check_repo):
    agents = "- Commit: `git-commit-and-push`\n- Other: `no-such-skill`\n"
    problems = check_repo.check_intent_map(
        agents, ["git-commit-and-push", "project-docs"]
    )
    assert any("no-such-skill" in p for p in problems)
    assert any("no route to `project-docs`" in p for p in problems)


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
        (1, "semicolon"),
        (6, "em dash"),
    ]
    assert (4, "semicolon") in check_repo.punctuation_problems(text, is_markdown=False)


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
        "front matter must have exactly",
        "missing `## Red Flags`",
        "differs from display_name",
        "does not name $demo-skill",
        "lacks policy.allow_implicit_invocation",
        "references/guide.md is not mentioned in SKILL.md",
        "references/guide.md is not listed in README.md",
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
    assert problems == ["doc.md:5: heading case of Of"]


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
        "front matter lacks `effort`",
        "must equal the file name `Bad_Name`",
        "file name must be kebab-case",
        "claude-code-agents/Bad_Name.md is not listed in README.md",
    ]:
        assert any(fragment in item for item in problems), fragment
