from pathlib import Path

import pytest


def test_bundle_reports_missing_and_unlisted_workflows(
    check_repo, tmp_path, monkeypatch
):
    monkeypatch.setattr(check_repo, "ROOT", tmp_path)
    guide = tmp_path / "AGENTS.md"
    guide.write_text(
        "### Workflow Owners\n\n- `demo` and `retired-skill` own examples.\n"
        "\n## Commands\n\nRun `git`.\n",
        encoding="utf-8",
    )
    assert check_repo.check_workflow_owners([tmp_path / "demo", tmp_path / "new"]) == [
        "AGENTS.md: missing SKILL.md for retired-skill.",
        "AGENTS.md: list new under Workflow Owners.",
    ]


@pytest.mark.parametrize("relative", ["AGENTS.md", "demo/SKILL.md"])
def test_bundle_limits_include_full_file_and_allow_exact_boundary(
    check_repo, tmp_path, monkeypatch, relative
):
    monkeypatch.setattr(check_repo, "ROOT", tmp_path)
    path = tmp_path / relative
    path.parent.mkdir(exist_ok=True)
    # Five single-token words and a newline per line.
    at_limit = "A B C D E\n" * 500
    path.write_text(at_limit, encoding="utf-8")
    assert check_repo.check_instruction_size(path) == []
    path.write_text("Z " + at_limit, encoding="utf-8")
    assert check_repo.check_instruction_size(path) == [
        f"{relative}: 3001 tokens (maximum 3000)."
    ]
    path.write_text("\n" * 501, encoding="utf-8")
    assert check_repo.check_instruction_size(path) == [
        f"{relative}: 501 lines (maximum 500)."
    ]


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
        ("assets", "resume-template.tex", True),
        ("assets", "resume_template.tex", False),
        ("assets", "Resume.tex", False),
        ("scripts", "check_paper.py", True),
        ("scripts", "checkPaper.py", False),
    ],
)
def test_file_names_follow_convention(check_repo, folder, name, ok):
    assert (check_repo.check_file_name("skill", folder, Path(name)) == []) is ok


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
    (skill / "scripts" / "__pycache__").mkdir(parents=True)
    (skill / "scripts" / "__pycache__" / "ignored.pyc").write_bytes(b"x")
    (skill / "scripts" / "check_demo.py").touch()

    sections = "\n\n".join(f"## {name}\n\nBody." for name in check_repo.SECTIONS)
    valid_skill = (
        "---\nname: demo-skill\ndescription: Use when testing.\n---\n\n"
        "# Demo Skill\n\n"
        f"{sections}\n\n"
        "Run `scripts/check_demo.py`.\n"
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
    assert check_repo.check_skill(skill) == []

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
    problems = check_repo.check_skill(skill)
    expected_fragments = [
        "front matter must have exactly",
        "missing `## Verification`",
        "differs from display_name",
        "does not name $demo-skill",
        "lacks policy.allow_implicit_invocation",
        "scripts/check_demo.py is not mentioned in SKILL.md",
    ]
    for fragment in expected_fragments:
        assert any(fragment in item for item in problems), fragment


@pytest.mark.parametrize(
    "extra", ["README.md", "references/guide.md", "assets/nested/SKILL.md", "notes.MD"]
)
def test_skill_rejects_even_linked_extra_markdown(check_repo, tmp_path, extra):
    (tmp_path / "SKILL.md").write_text(f"[Notes]({extra})", encoding="utf-8")
    path = tmp_path / extra
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch()
    assert f"{tmp_path.name}: move {extra} into SKILL.md" in check_repo.check_skill(
        tmp_path
    )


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


def test_main_rejects_sentence_over_limit_and_reports_its_start(
    check_repo, tmp_path, monkeypatch, capsys
):
    doc = tmp_path / "guide.md"
    first_line = " ".join(["word"] * 10)
    second_line = " ".join(["word"] * 13)
    doc.write_text(
        f"# Guide\n\n- {first_line} {second_line}.\n  Another {first_line}\n  {second_line}!\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(check_repo, "ROOT", tmp_path)
    (tmp_path / "AGENTS.md").write_text("# Rules\n", encoding="utf-8")

    assert check_repo.main() == 1
    assert capsys.readouterr().out.splitlines() == [
        "- guide.md:4: sentence has 24 words (maximum 23).",
        "0 skills checked, 1 problem(s).",
    ]


def test_sentence_length_checks_visible_prose_across_markdown_formatting(check_repo):
    words = "word " * 23
    text = (
        f"---\ndescription: {words}extra.\n---\n\n"
        f"# {words}extra\n\n"
        f"> 1. {words}extra. A short follow-up.\n"
        f"> 2. {words}`{words}extra.`.\n\n"
        f"{words}[guide](https://example.com/long-destination).\n\n"
        f"~~~markdown\n{words}extra.\n~~~\n\n"
        f"{words}extra.\n    {words}extra.\n"
    )

    assert check_repo.sentence_length_problems(text) == [
        (7, 24),
        (10, 24),
        (16, 24),
        (17, 24),
    ]


def test_sentence_length_keeps_abbreviations_and_versions_inside_sentences(check_repo):
    start = "word " * 12
    end = "word " * 11
    text = f'{start}e.g. {end}v3.9.10." Next sentence? Final sentence!'

    assert check_repo.sentence_length_problems(text) == [(1, 25)]


def test_sentence_length_checks_table_cells_and_ignores_task_markers(check_repo):
    at_limit = " ".join(["word"] * 23)
    text = (
        f"- [x] {at_limit}.\n\n"
        "| Column | Other |\n"
        "| --- | --- |\n"
        f"| {at_limit} | Also short. |\n"
        f"| {at_limit} extra | Short. |\n"
    )

    assert check_repo.sentence_length_problems(text) == [(6, 24)]
