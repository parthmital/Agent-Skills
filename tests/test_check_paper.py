import pytest


def test_joined_log_lines_rejoins_79_character_wraps(check_paper):
    first = "x" * 79
    assert check_paper.joined_log_lines(f"{first}\nrest\nnext") == [
        first + "rest",
        "next",
    ]


def test_scan_log_classifies_lines(check_paper):
    log = (
        "! Undefined control sequence.\n"
        "l.12 \\foo\n"
        "Overfull \\hbox (3.0pt too wide) in paragraph at lines 4--5\n"
        "Underfull \\vbox (badness 10000) has occurred\n"
        "LaTeX Warning: Reference `x' on page 1 undefined on input line 3.\n"
        "Missing character: There is no X in font cmr10!\n"
    )
    found = check_paper.scan_log(log)
    assert found["error"][0].startswith("! Undefined")
    assert "l.12" in found["error"][0]
    assert len(found["overfull"]) == len(found["underfull"]) == 1
    assert len(found["missing_char"]) == 1
    assert check_paper.BLOCKING_WARNINGS.search(found["warning"][0])


def test_strip_comments_handles_even_and_odd_backslashes(check_paper):
    assert check_paper.strip_comments("50\\% done % note") == "50\\% done "
    assert check_paper.strip_comments("line\\\\% comment") == "line\\\\"
    assert check_paper.strip_comments("a\\\\\\% literal % end") == "a\\\\\\% literal "


def test_read_aux_inlines_subfolder_includes_and_ignores_other_documents(
    check_paper, tmp_path
):
    (tmp_path / "main.aux").write_text(
        "\\citation{a}\n\\@input{chapters/intro.aux}\n\\citation{c}\n",
        encoding="utf-8",
    )
    (tmp_path / "chapters").mkdir()
    (tmp_path / "chapters" / "intro.aux").write_text(
        "\\citation{b}\n", encoding="utf-8"
    )
    (tmp_path / "supplement.aux").write_text("\\citation{leaked}\n", encoding="utf-8")
    aux = check_paper.read_aux(tmp_path, "main")
    assert check_paper.cited_in_order(aux) == (["a", "b", "c"], False)


def test_link_status_falls_back_from_head_405_to_get(check_paper, monkeypatch):
    import urllib.error

    seen_methods = []

    class FakeResponse:
        def __init__(self, status):
            self.status = status

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    def fake_urlopen(request, timeout=30):
        seen_methods.append(request.get_method())
        if request.get_method() == "HEAD":
            raise urllib.error.HTTPError(
                request.full_url, 405, "Method Not Allowed", {}, None
            )
        return FakeResponse(200)

    monkeypatch.setattr(check_paper.urllib.request, "urlopen", fake_urlopen)
    assert check_paper.link_status("https://example.org") == 200
    assert seen_methods == ["HEAD", "GET"]


def _build_pdf_with_pages(path, pages_text, links=None, with_bookmark=False):
    from pypdf import PdfWriter
    from pypdf.annotations import Link
    from pypdf.generic import ContentStream, DictionaryObject, NameObject

    writer = PdfWriter()
    for index, text in enumerate(pages_text):
        page = writer.add_blank_page(width=300, height=300)
        stream = ContentStream(None, writer)
        stream._data = f"BT /F1 12 Tf 10 200 Td ({text}) Tj ET".encode("latin1")
        page[NameObject("/Contents")] = writer._add_object(stream)
        page[NameObject("/Resources")] = DictionaryObject(
            {
                NameObject("/Font"): DictionaryObject(
                    {
                        NameObject("/F1"): DictionaryObject(
                            {
                                NameObject("/Type"): NameObject("/Font"),
                                NameObject("/Subtype"): NameObject("/Type1"),
                                NameObject("/BaseFont"): NameObject("/Helvetica"),
                            }
                        )
                    }
                )
            }
        )
        if links and index in links:
            for uri in links[index]:
                writer.add_annotation(index, Link(rect=(10, 10, 50, 25), url=uri))
    if with_bookmark:
        writer.add_outline_item(title="Title", page_number=0)
    with path.open("wb") as handle:
        writer.write(handle)


def test_pdf_checks_flags_unresolved_bookmarks_unlinked_doi_and_late_float(
    check_paper, tmp_path
):
    pdf = tmp_path / "paper.pdf"
    _build_pdf_with_pages(
        pdf,
        ["See Fig. 1 and Fig. 2.", "Missing ?? ref.", "Figure 1 body", "Appendix fig"],
        links={3: ["https://doi.org/10.1/linked"]},
        with_bookmark=False,
    )
    floats = [
        ("figure", "1", "3", "figure.caption.1"),
        ("figure", "2", "4", "figure.caption.2"),
    ]
    report, problems, placement = check_paper.pdf_checks(
        pdf,
        floats,
        appendix="4",
        targets={"a": "10.1/unlinked", "b": "10.1/linked"},
        render=None,
        check_links=False,
    )
    assert any("Pages Containing '??': 2" in line for line in report)
    assert any("'??' in the PDF" in item for item in problems)
    assert any("PDF Has No Bookmarks" in item for item in problems)
    assert any("Not Clickable in the PDF" in item for item in problems)
    assert placement == ["Figure 1 Is on Page 3, First Mentioned on Page 1"]


def test_pdf_checks_renders_pages_with_pypdfium2(check_paper, tmp_path):
    pdf = tmp_path / "paper.pdf"
    render_dir = tmp_path / "pages"
    _build_pdf_with_pages(
        pdf,
        ["First page", "Second page"],
        with_bookmark=True,
    )
    report, problems, placement = check_paper.pdf_checks(
        pdf,
        floats=[],
        appendix=None,
        targets={},
        render=render_dir,
        check_links=False,
    )
    assert problems == []
    assert placement == []
    assert any("Rendered 2 Pages to" in line for line in report)
    assert sorted(p.name for p in render_dir.glob("*.png")) == [
        "page-01.png",
        "page-02.png",
    ]


def test_main_end_to_end_blocking_and_clean_with_allow_and_externaldocument(
    check_paper, tmp_path, monkeypatch, capsys
):
    import sys

    tectonic = tmp_path / "tectonic"
    tectonic.write_text("", encoding="utf-8")
    tex = tmp_path / "main-anonymised.tex"
    outdir = tmp_path / "out"
    outdir.mkdir()

    (tmp_path / "refs.bib").write_text(
        "@article{a,\n doi = {10.1/a},\n year = {2025}\n}\n"
        "@article{b,\n url = {https://x.org/b},\n year = {2024}\n}\n"
        "@misc{pre,\n eprint = {2401.0001},\n year = {2024}\n}\n"
        "@article{sup,\n doi = {10.1/sup},\n year = {2025}\n}\n",
        encoding="utf-8",
    )
    (tmp_path / "supp-anonymised.aux").write_text(
        "\\citation{sup}\n\\newlabel{fig:ext}{{1}{1}{Cap}{figure.caption.1}{}}\n",
        encoding="utf-8",
    )

    # First run: failing paper with preprint, uncited entry, out-of-order cite, broken ref, no hyperref.
    tex.write_text(
        "\\documentclass{article}\n\\begin{document}\n"
        "\\cite{b,a} \\ref{missing:lbl}\n"
        "\\end{document}\n",
        encoding="utf-8",
    )

    def write_failing_artifacts(_tectonic, _tex, out, _root):
        (out / "main-anonymised.log").write_text(
            "Overfull \\hbox (2.0pt too wide) in paragraph\n", encoding="utf-8"
        )
        (out / "main-anonymised.blg").write_text("", encoding="utf-8")
        (out / "main-anonymised.aux").write_text(
            "\\bibdata{refs}\n\\citation{b}\n\\citation{a}\n"
            "\\bibcite{a}{1}\n\\bibcite{b}{2}\n",
            encoding="utf-8",
        )
        return 0

    monkeypatch.setattr(check_paper, "compile_paper", write_failing_artifacts)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "check_paper.py",
            str(tex),
            "--tectonic",
            str(tectonic),
            "--outdir",
            str(outdir),
        ],
    )
    assert check_paper.main() == 1
    out = capsys.readouterr().out
    assert "RESULT: NOT CLEAN" in out
    assert "Preprints in Bibliography: 1" in out
    assert "Citations Not Numbered in Order of First Appearance" in out
    assert "Broken \\ref Targets: 1" in out

    # Second run: clean paper using --allow and \externaldocument[S-]{supp\Variant}.
    (tmp_path / "refs.bib").write_text(
        "@article{a,\n doi = {10.1/a},\n year = {2025}\n}\n"
        "@article{sup,\n doi = {10.1/sup},\n year = {2025}\n}\n",
        encoding="utf-8",
    )
    tex.write_text(
        "\\documentclass{article}\n"
        "\\externaldocument[S-]{supp\\Variant}\n"
        "\\begin{document}\n"
        "See Fig.~\\ref{S-fig:ext} and \\cite{a}.\n"
        "\\end{document}\n",
        encoding="utf-8",
    )
    pdf = outdir / "main-anonymised.pdf"
    _build_pdf_with_pages(
        pdf,
        ["See Fig. 1."],
        links={0: ["https://doi.org/10.1/a"]},
        with_bookmark=True,
    )

    def write_clean_artifacts(_tectonic, _tex, out, _root):
        (out / "main-anonymised.log").write_text(
            "Package: hyperref 2025/01/01\n"
            "Overfull \\hbox (1.0pt too wide) template line\n",
            encoding="utf-8",
        )
        (out / "main-anonymised.blg").write_text("", encoding="utf-8")
        (out / "main-anonymised.aux").write_text(
            "\\bibdata{refs}\n\\citation{a}\n\\bibcite{a}{1}\n",
            encoding="utf-8",
        )
        return 0

    monkeypatch.setattr(check_paper, "compile_paper", write_clean_artifacts)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "check_paper.py",
            str(tex),
            "--tectonic",
            str(tectonic),
            "--outdir",
            str(outdir),
            "--allow",
            "template line",
        ],
    )
    assert check_paper.main() == 0
    assert "RESULT: CLEAN" in capsys.readouterr().out


def test_source_files_follows_inputs_with_dotted_names(check_paper, tmp_path):
    (tmp_path / "main.tex").write_text(
        "\\input{intro.v2}\n\\include{body}\n% \\input{ignored}\n", encoding="utf-8"
    )
    (tmp_path / "intro.v2.tex").write_text("intro", encoding="utf-8")
    (tmp_path / "body.tex").write_text("body", encoding="utf-8")
    names = {path.name for path in check_paper.source_files(tmp_path / "main.tex")}
    assert names == {"main.tex", "intro.v2.tex", "body.tex"}


def test_cited_in_order_and_cite_all(check_paper):
    aux = "\\citation{b,a}\n\\citation{a}\n\\citation{c}\n\\citation{*}\n"
    assert check_paper.cited_in_order(aux) == (["b", "a", "c"], True)


def test_bib_numbers(check_paper):
    aux = "\\bibcite{a}{{1}{2020}{{A}}{{}}}\n\\bibcite{b}{2}\n"
    assert check_paper.bib_numbers(aux) == {"a": "1", "b": "2"}


@pytest.mark.parametrize(
    ("preamble", "author_year"),
    [
        ("\\usepackage{natbib}", True),
        ("\\usepackage[numbers]{natbib}", False),
        ("\\usepackage{natbib}\\setcitestyle{numbers}", False),
        ("\\usepackage[style=apa]{biblatex}", True),
        ("\\usepackage[style=numeric]{biblatex}", False),
        ("", False),
    ],
)
def test_is_author_year(check_paper, preamble, author_year):
    assert check_paper.is_author_year(preamble) is author_year


def test_labels_and_floats(check_paper):
    aux = (
        "\\newlabel{fig:a}{{1}{3}{Cap}{figure.caption.1}{}}\n"
        "\\@writefile{lof}{\\contentsline {figure}{\\numberline {1}{\\ignorespaces Cap}}"
        "{3}{figure.caption.1}}%\n"
    )
    assert check_paper.label_anchors(aux) == {"fig:a": "figure.caption.1"}
    assert check_paper.float_entries(aux) == [("figure", "1", "3", "figure.caption.1")]


def test_bib_targets_prefers_doi(check_paper):
    entries = {
        "a": "@article{a,\n doi = {10.1/ABC},\n url = {https://x.org/a}\n}",
        "b": "@article{b,\n url = {https://x.org/b/}\n}",
        "c": "@article{c,\n title = {T}\n}",
    }
    assert check_paper.bib_targets(entries, ["a", "b", "c"]) == {
        "a": "10.1/abc",
        "b": "https://x.org/b",
    }


def test_bib_keys_skips_string_entries(check_paper, tmp_path):
    (tmp_path / "refs.bib").write_text(
        "@string{j = {J}}\n@article{key1,\n title={A}}\n@inproceedings{key2,\n title={B}}\n",
        encoding="utf-8",
    )
    entries, files = check_paper.bib_keys("\\bibdata{refs}", tmp_path, "")
    assert set(entries) == {"key1", "key2"}
    assert files == [tmp_path / "refs.bib"]


def test_find_tectonic_rejects_missing_explicit_path(check_paper, tmp_path):
    with pytest.raises(SystemExit, match="Tectonic Not Found"):
        check_paper.find_tectonic(str(tmp_path / "nope.exe"), tmp_path / "main.tex")


def test_find_tectonic_finds_binary_in_subfolder(check_paper, tmp_path, monkeypatch):
    monkeypatch.delenv("TECTONIC", raising=False)
    monkeypatch.setattr(check_paper.shutil, "which", lambda _name: None)
    binary = tmp_path / "tools" / "tectonic"
    binary.parent.mkdir()
    binary.write_text("", encoding="utf-8")
    assert check_paper.find_tectonic(None, tmp_path / "main.tex") == binary


@pytest.mark.parametrize(
    ("entry", "kind"),
    [
        ("@book{k, title={T}}", "book"),
        ("@InBook{k, title={T}}", "book"),
        ("@booklet{k, title={T}}", "book"),
        ("@unpublished{k, title={T}}", "preprint"),
        ("@misc{k, eprint = {2401.0001}}", "preprint"),
        ("@book{k, note={arXiv preprint}}", "preprint"),
        ("@article{k, title={T}, journal={J}}", None),
    ],
)
def test_unreviewed_kind(check_paper, entry, kind):
    assert check_paper.unreviewed_kind(entry) == kind


@pytest.mark.parametrize(
    ("entry", "flags", "blocked"),
    [
        ("@book{a, doi={10.1/a}}", [], True),
        ("@book{a, doi={10.1/a}}", ["--allow-books"], False),
        ("@misc{a, eprint={2401.1}, doi={10.1/a}}", ["--allow-books"], True),
    ],
)
def test_allow_books_accepts_books_but_never_preprints(
    check_paper, tmp_path, monkeypatch, capsys, entry, flags, blocked
):
    (tmp_path / "refs.bib").write_text(entry, encoding="utf-8")
    (tmp_path / "tectonic").write_text("", encoding="utf-8")
    tex = tmp_path / "main.tex"
    tex.write_text("\\cite{a}", encoding="utf-8")

    def write_artifacts(_tectonic, _tex, out, _root):
        out.mkdir()
        (out / "main.log").write_text("Package: hyperref 2025\n", encoding="utf-8")
        (out / "main.aux").write_text(
            "\\bibdata{refs}\n\\citation{a}\n", encoding="utf-8"
        )
        return 0

    monkeypatch.setattr(check_paper, "compile_paper", write_artifacts)
    monkeypatch.setattr(
        "sys.argv",
        [
            "check_paper.py",
            str(tex),
            "--tectonic",
            str(tmp_path / "tectonic"),
            "--outdir",
            str(tmp_path / "out"),
            *flags,
        ],
    )
    assert check_paper.main() == (1 if blocked else 0), capsys.readouterr().out


def test_link_status_never_opens_local_files(check_paper, tmp_path):
    secret = tmp_path / "secret.txt"
    secret.write_text("x", encoding="utf-8")
    assert check_paper.link_status(secret.as_uri()) == "Not HTTP"


def test_prose_findings_names_page_and_skips_citations(check_paper):
    semicolon = chr(0x3B)
    texts = [
        f"The model works (Rao, 2019{semicolon} Das, 2020).\nWe show it here.",
        f"It is fast{semicolon} it is small.\nUS data, Table I and Type I errors.",
    ]
    findings = check_paper.prose_findings(texts)
    assert findings[0] == "Page 1, We: We show it here."
    assert findings[1].startswith(f"Page 2, {semicolon}: It is fast")


def test_retractions_block_and_failed_lookups_are_listed(check_paper, monkeypatch):
    def notices(doi):
        if doi == "10.1/gone":
            raise TimeoutError
        return ["retraction"] if doi == "10.1/bad" else []

    monkeypatch.setattr(check_paper, "retraction_notices", notices)
    targets = {
        "bad": "https://doi.org/10.1/bad",
        "good": "10.1/good",
        "gone": "10.1/gone",
        "page": "https://example.org/paper",
    }
    assert check_paper.check_retractions(targets) == (
        ["bad: retraction"],
        ["gone: TimeoutError"],
    )


def test_retraction_notices_ignore_corrections(check_paper, monkeypatch):
    import io
    import json

    updates = [{"type": "correction"}, {"type": "expression_of_concern"}]
    body = json.dumps({"message": {"updated-by": updates}}).encode()
    monkeypatch.setattr(
        check_paper.urllib.request, "urlopen", lambda *_a, **_k: io.BytesIO(body)
    )
    assert check_paper.retraction_notices("10.1/x") == ["expression of concern"]
