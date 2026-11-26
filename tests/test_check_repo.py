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


def test_check_agent_definitions_validates_repo_workers(check_repo):
    readme = (check_repo.ROOT / "README.md").read_text(encoding="utf-8")
    assert check_repo.check_agent_definitions(readme) == []
