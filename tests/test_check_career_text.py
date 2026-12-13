import pytest

BULLET, SEMICOLON = chr(0x2022), chr(0x3B)
PREAMBLE = "\\documentclass{article}\n\\newcommand{\\CandidateName}{First Last}\n"
ONE_PAGE = "Output written on Resume.pdf (1 page, 100 bytes)."


def resume(*items, preamble=PREAMBLE):
    body = "\n".join(f"\\resumeItem{{{item}}}" for item in items)
    return f"{preamble}\\begin{{document}}\n\\section{{Experience}}\n{body}\n\\end{{document}}"


def test_clean_resume_passes(check_career_text):
    tex = resume(
        "Built a parser, \\textbf{saving 4 h \\& 40\\%}", "Trained \\textbf{3 models}"
    )
    assert (
        check_career_text.resume_problems(tex, ONE_PAGE, resume("Old \\textbf{x}"))
        == []
    )


def test_new_personal_data_is_not_a_layout_change(check_career_text):
    changed = PREAMBLE.replace("First Last", "Asha Rao")
    tex = resume("Built \\textbf{it}", preamble=changed)
    assert check_career_text.resume_problems(tex, ONE_PAGE, resume()) == []


@pytest.mark.parametrize(
    ("tex", "log", "problem"),
    [
        (
            resume("Built \\textbf{it}"),
            ONE_PAGE.replace("1 page", "2 pages"),
            "2 Pages, Not 1",
        ),
        (resume("Built \\textbf{it}"), "! Emergency stop.", "No Finished PDF"),
        (resume("Built it"), ONE_PAGE, "0 Bold Phrases"),
        (resume("Built \\textbf{a} and \\textbf{b}"), ONE_PAGE, "2 Bold Phrases"),
        (resume(*["Built \\textbf{it}"] * 3), ONE_PAGE, "Built Opens 3 Bullets"),
        (resume("Built \\textbf{it} " + "word " * 60), ONE_PAGE, "About 200 Expected"),
        (resume("Built a seamless \\textbf{it}"), ONE_PAGE, "Buzzword: seamless"),
        (resume(preamble=PREAMBLE + "\\vspace{-9pt}\n"), ONE_PAGE, "Preamble"),
        (resume().replace("Experience", "Work"), ONE_PAGE, "Section Headings"),
    ],
)
def test_resume_reports_each_broken_rule(check_career_text, tex, log, problem):
    found = check_career_text.resume_problems(tex, log, resume())
    assert any(problem in p for p in found), found


def linkedin(bullets=3, opening="Agents searched old tickets by hand."):
    return "\n".join([opening, *[f"{BULLET} Cut answer time to 40 s"] * bullets])


def test_linkedin_limits_depend_on_the_kind(check_career_text):
    long = linkedin() + "x" * 450
    assert check_career_text.linkedin_problems(linkedin(), "project") == []
    assert check_career_text.linkedin_problems(long, "experience") == []
    assert "Over 500" in check_career_text.linkedin_problems(long, "project")[0]


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        (linkedin(bullets=2), "2 Bullets"),
        (linkedin(bullets=7), "7 Bullets"),
        (linkedin(opening=f"{BULLET} First"), "No Opening Sentence"),
        (linkedin() + "\nThanks for reading", "More Than One Line"),
        (linkedin(opening=f"Slow{SEMICOLON} now fast."), "Semicolon"),
    ],
)
def test_linkedin_reports_each_broken_rule(check_career_text, text, problem):
    found = check_career_text.linkedin_problems(text, "project")
    assert any(problem in p for p in found), found


def test_command_line_sets_the_exit_code(
    check_career_text, tmp_path, monkeypatch, capsys
):
    file = tmp_path / "text.txt"
    for text, code in ((linkedin(), 0), (linkedin(bullets=1), 1)):
        file.write_text(text, encoding="utf-8")
        monkeypatch.setattr(
            "sys.argv", ["check", "linkedin", str(file), "--kind", "project"]
        )
        assert check_career_text.main() == code
    file.write_text(resume("Built \\textbf{it}"), encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["check", "resume", str(file)])
    assert check_career_text.main() == 0
    assert "Page Count Not Checked" in capsys.readouterr().out
