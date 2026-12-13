#!/usr/bin/env python3
r"""Compile a LaTeX Paper with Tectonic and Report Layout, Citation, and Link Problems.

Usage: python check_paper.py main.tex [--tectonic PATH] [--outdir DIR] [--allow REGEX]...
                              [--allow-books] [--render DIR] [--check-links]
Exits 1 when anything blocking remains: TeX errors, overfull boxes, missing glyphs,
undefined or duplicate labels, BibTeX warnings, missing or uncited bibliography
entries, preprint entries (arXiv, bioRxiv, medRxiv, SSRN, eprint, unpublished), book
entries (unless --allow-books, for theses and fields that cite books), unreferenced or
unlabelled figures and tables, numeric citations out of order of first appearance, no hyperref, and (when pypdf is installed) '??' in the
PDF, cited DOIs or URLs that are not links in the PDF, or figures and tables more
than one page after their first mention.
Labels of a document named by \externaldocument (xr or xr-hyper, for example a separate
supplementary PDF) are valid \ref targets, read from its .aux next to the main file, and
a bibliography entry cited only by that document is not reported as uncited.
--allow downgrades log or BibTeX lines matching REGEX (for example a
template-internal overfull box already checked in the PDF) to accepted. Citations are
read in document order, following each \include into its own .aux file.
--check-links requests every link, and asks Crossref whether each cited DOI was retracted,
which blocks. First-person words and semicolons in the PDF text are listed with their page
and never fail the check, because quotations and citation separators are allowed.
Figures and tables in the appendix are exempt from the placement check. Underfull boxes and other
warnings are listed but never fail the check.
PDF checks need pypdf, and --render also needs pypdfium2 and pillow. Without them they are skipped.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

LOG_PATTERNS = {
    "error": re.compile(r"^! .*"),
    "overfull": re.compile(r"^Overfull \\[hv]box .*"),
    "underfull": re.compile(r"^Underfull \\[hv]box .*"),
    "missing_char": re.compile(r"^Missing character: .*"),
    "warning": re.compile(
        r"^(?:LaTeX|Package|Class) [\w-]* ?Warning: .*|^LaTeX Font Warning: .*"
    ),
}
BLOCKING_WARNINGS = re.compile(
    r"undefined|multiply defined|Float too large|There were undefined|Rerun to get|"
    r"destination with the same identifier",
    re.IGNORECASE,
)
PREPRINT = re.compile(
    r"^@\s*unpublished\b|arxiv|biorxiv|medrxiv|ssrn|preprint|[,\s]eprint\s*=",
    re.IGNORECASE,
)
BOOK = re.compile(r"^@\s*(?:book|inbook|booklet)\b", re.IGNORECASE)
REF_COMMANDS = r"\\(?:[cC]ref|[vV]ref|autoref|ref|eqref|pageref|nameref|cpageref|labelcref)\*?\{([^}]+)\}"


def repo_root(start: Path) -> Path | None:
    for folder in [start, *start.parents]:
        if (folder / ".git").exists():
            return folder
    return None


def find_tectonic(explicit: str | None, tex: Path) -> Path:
    if explicit or os.environ.get("TECTONIC"):
        given = Path(explicit or os.environ["TECTONIC"])
        if not given.is_file():
            raise SystemExit(
                f"Tectonic Not Found at {given} (from --tectonic or TECTONIC)."
            )
        return given
    on_path = shutil.which("tectonic")
    if on_path:
        return Path(on_path)
    for folder in [tex.parent, *tex.parent.parents]:
        for name in ("tectonic.exe", "tectonic"):
            candidates = [
                p for p in [folder / name, *folder.glob(f"*/{name}")] if p.is_file()
            ]
            if candidates:
                return candidates[0]
    raise SystemExit(
        "Tectonic Not Found: Pass --tectonic PATH, Set TECTONIC, or Install It into the "
        "Project (See references/latex-fixes.md, Install Tectonic)."
    )


def compile_paper(tectonic: Path, tex: Path, outdir: Path, root: Path) -> int:
    outdir.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(tectonic),
        "--keep-logs",
        "--keep-intermediates",
        "--outdir",
        str(outdir),
        str(tex),
    ]
    env = {**os.environ}
    env.setdefault("TECTONIC_CACHE_DIR", str(root / ".cache" / "tectonic"))
    print("$ " + " ".join(cmd))
    print(f"  TECTONIC_CACHE_DIR={env['TECTONIC_CACHE_DIR']}")
    result = subprocess.run(  # noqa: S603 (the user's own Tectonic and paper)
        cmd,
        cwd=tex.parent,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode:
        print(result.stdout[-4000:])
        print(result.stderr[-4000:])
    return result.returncode


def joined_log_lines(log: str) -> list[str]:
    """TeX wraps log lines at 79 characters. Rejoin them so messages stay whole."""
    lines, current = [], ""
    for raw in log.splitlines():
        current += raw
        if len(raw) != 79:
            lines.append(current)
            current = ""
    if current:
        lines.append(current)
    return lines


def scan_log(log: str) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {key: [] for key in LOG_PATTERNS}
    lines = joined_log_lines(log)
    for index, line in enumerate(lines):
        for key, pattern in LOG_PATTERNS.items():
            if pattern.match(line):
                detail = line
                if key in ("overfull", "underfull", "error") and index + 1 < len(lines):
                    detail += "  >> " + lines[index + 1].strip()[:120]
                found[key].append(detail)
    return found


def strip_comments(text: str) -> str:
    return re.sub(r"(?<!\\)((?:\\\\)*)%.*", r"\1", text)


def source_files(tex: Path) -> list[Path]:
    """The main file plus every \\input or \\include it reaches."""
    seen, queue = [], [tex]
    while queue:
        path = queue.pop()
        if path in seen or not path.exists():
            continue
        seen.append(path)
        text = strip_comments(path.read_text(encoding="utf-8", errors="replace"))
        for name in re.findall(r"\\(?:input|include|subfile)\{([^}]+)\}", text):
            # TeX appends .tex to any name not ending in it, so `intro.v2` means `intro.v2.tex`.
            child = tex.parent / (name if name.endswith(".tex") else name + ".tex")
            queue.append(child)
    return seen


def read_aux(outdir: Path, stem: str) -> str:
    """The main .aux with each \\@input line replaced by that file, which keeps citation order.

    \\include{chapters/intro} writes chapters/intro.aux and an \\@input line for it. Another
    document's .aux in the same build folder is never named there, so it cannot leak in.
    """
    path = outdir / f"{stem}.aux"
    if not path.exists():
        return ""

    def included(match: re.Match[str]) -> str:
        return read_aux(outdir, match.group(1).removesuffix(".aux"))

    text = path.read_text(encoding="utf-8", errors="replace")
    return re.sub(r"\\@input\{([^}]+)\}", included, text)


def bib_keys(
    aux: str, tex_dir: Path, sources: str
) -> tuple[dict[str, str], list[Path]]:
    names = []
    for group in re.findall(r"\\bibdata\{([^}]+)\}", aux):
        names += group.split(",")
    names += re.findall(r"\\addbibresource(?:\[[^]]*\])?\{([^}]+)\}", sources)
    files = []
    for name in dict.fromkeys(n.strip() for n in names if n.strip()):
        path = tex_dir / (name if name.endswith(".bib") else name + ".bib")
        if path.exists():
            files.append(path)
    entries: dict[str, str] = {}
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
            if match.group(1).lower() not in ("string", "preamble", "comment"):
                end = text.find("\n@", match.end())
                entries[match.group(2)] = text[
                    match.start() : end if end > 0 else len(text)
                ]
    return entries, files


def cited_in_order(aux: str) -> tuple[list[str], bool]:
    keys, cite_all = [], False
    for group in re.findall(
        r"\\citation\{([^}]+)\}|\\abx@aux@cite\{[^}]*\}\{([^}]+)\}", aux
    ):
        for key in ",".join(g for g in group if g).split(","):
            key = key.strip()
            if key == "*":
                cite_all = True
            elif key and key not in keys:
                keys.append(key)
    return keys, cite_all


def bib_numbers(aux: str) -> dict[str, str]:
    numbers = {}
    for key, value in re.findall(
        r"\\bibcite\{([^}]+)\}\{(.*)\}\s*$", aux, re.MULTILINE
    ):
        inner = re.match(r"\{([^{}]*)\}", value)
        numbers[key] = (inner.group(1) if inner else value).strip()
    return numbers


def is_author_year(sources: str) -> bool:
    """natbib defaults to author-year unless the numbers or super option is set."""
    biblatex = re.search(r"\\usepackage\[([^]]*)\]\{biblatex\}", sources)
    if biblatex:
        return bool(re.search(r"style=(?:authoryear|apa|chicago)", biblatex.group(1)))
    natbib = re.search(r"\\usepackage(?:\[([^]]*)\])?\{[^}]*natbib[^}]*\}", sources)
    numeric = re.search(
        r"\\(?:setcitestyle|biboptions)\{[^}]*(?:numbers|super)", sources
    )
    return (
        bool(natbib)
        and not numeric
        and not re.search(r"numbers|super", (natbib and natbib.group(1)) or "")
    )


def float_entries(aux: str) -> list[tuple[str, str, str, str]]:
    """(kind, number, page, anchor) for every captioned figure and table, from the .lof/.lot lines."""
    pattern = r"\\contentsline \{(figure|table)\}\{\\numberline \{([^}]*)\}.*\}\{([^{}]*)\}\{([^{}]*)\}"
    return re.findall(pattern, aux)


def label_anchors(aux: str) -> dict[str, str]:
    """label -> hyperref anchor, read from \\newlabel{key}{{num}{page}{title}{anchor}{}}."""
    anchors = {}
    for key, body in re.findall(
        r"\\newlabel\{([^}]+)\}\{(.*)\}\s*$", aux, re.MULTILINE
    ):
        fields = re.findall(r"\{((?:[^{}]|\{[^{}]*\})*)\}", body)
        anchors[key] = fields[3] if len(fields) > 3 else ""
    return anchors


def appendix_page(aux: str) -> str | None:
    """Page label where the appendix starts. Its figures and tables may sit far from a body mention."""
    match = re.search(
        r"\\contentsline \{\w+\}.*\}\{([^{}]*)\}\{appendix\.[^{}]*\}", aux
    )
    return match.group(1) if match else None


def unreviewed_kind(entry: str) -> str | None:
    """ "preprint" or "book" for an entry that is not a peer-reviewed paper, else None."""
    if PREPRINT.search(entry):
        return "preprint"
    return "book" if BOOK.search(entry) else None


def bib_targets(entries: dict[str, str], cited: list[str]) -> dict[str, str]:
    """key -> the DOI (or else URL) each cited entry should link to in the PDF."""
    targets = {}
    for key in cited:
        body = entries.get(key, "")
        doi = re.search(r"[,\s]doi\s*=\s*[{\"]\s*([^}\"\s]+)", body, re.IGNORECASE)
        url = re.search(r"[,\s]url\s*=\s*[{\"]\s*([^}\"\s]+)", body, re.IGNORECASE)
        found = doi or url
        if found:
            targets[key] = found.group(1).lower().rstrip("/")
    return targets


def link_status(uri: str) -> int | str:
    """HTTP status of a link: HEAD first, then GET when the server rejects HEAD."""
    if not uri.lower().startswith(("http://", "https://")):
        return "Not HTTP"
    status: int | str = "?"
    for method in ("HEAD", "GET"):
        try:
            request = urllib.request.Request(  # noqa: S310 (scheme checked above)
                uri, method=method, headers={"User-Agent": "Mozilla/5.0"}
            )
            with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
                return response.status
        except Exception as exc:  # report every link, never stop
            status = getattr(exc, "code", type(exc).__name__)
            if status not in (403, 405, 501):
                return status
    return status


def retraction_notices(doi: str) -> list[str]:
    """Retractions and expressions of concern that Crossref records for a DOI."""
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")
    with urllib.request.urlopen(url, timeout=30) as response:
        updates = json.load(response)["message"].get("updated-by", [])
    kinds = {update.get("type", "").replace("_", " ") for update in updates}
    return sorted(k for k in kinds if re.search("retract|withdraw|removal|concern", k))


def check_retractions(targets: dict[str, str]) -> tuple[list[str], list[str]]:
    """(retracted entries, entries that could not be checked) among the cited DOIs."""
    retracted, unchecked = [], []
    for key, target in targets.items():
        doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", target)
        if not doi.startswith("10."):
            continue
        try:
            notices = retraction_notices(doi)
        except Exception as exc:  # report every entry, never stop
            unchecked.append(f"{key}: {getattr(exc, 'code', type(exc).__name__)}")
        else:
            if notices:
                retracted.append(f"{key}: {', '.join(notices)}")
    return retracted, unchecked


def prose_findings(texts: list[str]) -> list[str]:
    """First-person words and semicolons in the text of each page, citations left out."""
    first_person = re.compile(
        r"\b(?:[Ww]e|us|[Mm]y|me|[Oo]urs?|[Oo]urselves|[Mm]yself)\b|\bI(?= [a-z])"
    )
    semicolon = chr(0x3B)
    found = []
    for number, text in enumerate(texts, 1):
        prose = re.sub(r"[(\[][^()\[\]]*\d[^()\[\]]*[)\]]", "", text)
        for line in prose.splitlines():
            words = first_person.findall(line) + [semicolon] * (semicolon in line)
            if words:
                found.append(f"Page {number}, {', '.join(words)}: {line.strip()[:80]}")
    return found


def pdf_checks(
    pdf: Path,
    floats: list[tuple[str, str, str, str]],
    appendix: str | None,
    targets: dict[str, str],
    render: Path | None,
    check_links: bool,
) -> tuple[list[str], list[str], list[str]]:
    """Returns (report lines, blocking problems, placement issues). Needs pypdf."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return (
            ["PDF Checks Skipped: pypdf Is Not Installed in This Environment."],
            [],
            [],
        )
    reader = PdfReader(str(pdf))
    texts = [page.extract_text() or "" for page in reader.pages]
    report, problems, placement = [f"Pages: {len(texts)}"], [], []

    unresolved = [str(i + 1) for i, text in enumerate(texts) if "??" in text]
    report.append(f"Pages Containing '??': {', '.join(unresolved) or 'None'}")
    if unresolved:
        problems.append("'??' in the PDF (Unresolved Reference or Citation)")

    prose = prose_findings(texts)
    report.append(f"Lines with First Person or Semicolons: {len(prose)}")
    report += [f"  - {item}" for item in prose[:40]]

    bookmarks = len(reader.outline)
    report.append(f"Top-Level PDF Bookmarks: {bookmarks}")
    if bookmarks == 0:
        problems.append("PDF Has No Bookmarks (See references/latex-fixes.md, Links)")

    labels = list(reader.page_labels)

    def page_index(page: str | None) -> int | None:
        if page is None:
            return None
        return (
            labels.index(page)
            if page in labels
            else (int(page) - 1 if page.isdigit() else None)
        )

    appendix_index = page_index(appendix)
    words = {"figure": r"(?:Figures?|Figs?\.)", "table": r"Tables?"}
    for kind, number, page, _anchor in floats:
        index = page_index(page)
        if index is None or (appendix_index is not None and index >= appendix_index):
            continue
        mention = re.compile(
            rf"{words[kind]}\s*(?:[\w.]+\s*(?:,|and|to|\u2013|-)\s*)*{re.escape(number)}(?![\w.]*\d)"
        )
        first = next((i for i, text in enumerate(texts) if mention.search(text)), index)
        if index - first > 1:
            placement.append(
                f"{kind.title()} {number} Is on Page {index + 1}, First Mentioned on Page {first + 1}"
            )

    internal = 0
    external: dict[str, int] = {}
    for pdf_page in reader.pages:
        for annot in pdf_page.get("/Annots") or []:
            obj = annot.get_object()
            if obj.get("/Subtype") != "/Link":
                continue
            action = obj.get("/A")
            uri = action.get_object().get("/URI") if action is not None else None
            if uri:
                external[str(uri)] = external.get(str(uri), 0) + 1
            else:
                internal += 1
    report.append(
        f"Links: {internal} Internal, {sum(external.values())} External ({len(external)} Unique)"
    )
    linked = [urllib.parse.unquote(uri).lower().rstrip("/") for uri in external]
    unlinked = [
        f"{key}: {target}"
        for key, target in targets.items()
        if not any(uri.endswith(target) or uri == target for uri in linked)
    ]
    report.append(f"Cited DOIs or URLs Not Clickable in the PDF: {len(unlinked)}")
    report += [f"  - {item}" for item in unlinked[:40]]
    if unlinked:
        problems.append(
            "Cited DOIs or URLs Not Clickable in the PDF (Style Drops or Does Not Link Them)"
        )
    if check_links:
        for uri in sorted(external):
            report.append(f"  [{link_status(uri)}] {uri}")
        retracted, unchecked = check_retractions(targets)
        report.append(f"Retracted or Doubted References: {len(retracted)}")
        report += [f"  - {item}" for item in retracted]
        report += [f"  - Not Checked at Crossref: {item}" for item in unchecked]
        if retracted:
            problems.append("Retracted or Doubted References Are Cited")

    if render:
        try:
            import PIL  # noqa: F401  (pypdfium2's to_pil needs pillow)
            import pypdfium2 as pdfium  # type: ignore[import-untyped]
        except ImportError:
            report.append(
                "Render Skipped: pypdfium2 or pillow Is Not Installed in This Environment."
            )
        else:
            render.mkdir(parents=True, exist_ok=True)
            with pdfium.PdfDocument(str(pdf)) as document:
                for i in range(len(document)):
                    bitmap = document[i].render(scale=1.3)
                    try:
                        bitmap.to_pil().save(render / f"page-{i + 1:02d}.png")
                    finally:
                        bitmap.close()
                report.append(f"Rendered {len(document)} Pages to {render}")
    return report, problems, placement


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("tex", type=Path)
    parser.add_argument("--tectonic")
    parser.add_argument("--outdir", type=Path)
    parser.add_argument("--allow", action="append", default=[], metavar="REGEX")
    parser.add_argument(
        "--allow-books",
        action="store_true",
        help="Accept Book Entries, for a Thesis or a Field That Cites Books.",
    )
    parser.add_argument("--render", type=Path, metavar="DIR")
    parser.add_argument("--check-links", action="store_true")
    args = parser.parse_args()

    tex = args.tex.resolve()
    if not tex.is_file():
        raise SystemExit(f"{tex} Not Found.")
    root = repo_root(tex.parent) or tex.parent
    outdir = (args.outdir or root / ".agent-local" / "tmp" / "latex-build").resolve()
    tectonic = find_tectonic(args.tectonic, tex)
    problems: list[str] = []

    if compile_paper(tectonic, tex, outdir, root):
        problems.append("Tectonic Failed. Fix the First Error Shown Above.")

    log_path = outdir / f"{tex.stem}.log"
    log = (
        log_path.read_text(encoding="utf-8", errors="replace")
        if log_path.exists()
        else ""
    )
    found = scan_log(log)
    allowed = [re.compile(pattern) for pattern in args.allow]
    accepted = [
        line
        for key in ("error", "overfull", "missing_char", "warning")
        for line in found[key]
        if any(p.search(line) for p in allowed)
    ]
    for key in found:
        found[key] = [line for line in found[key] if line not in accepted]
    blocking_warnings = [w for w in found["warning"] if BLOCKING_WARNINGS.search(w)]
    blg_path = outdir / f"{tex.stem}.blg"
    blg = (
        blg_path.read_text(encoding="utf-8", errors="replace")
        if blg_path.exists()
        else ""
    )
    bibtex_warnings = re.findall(r"^Warning--.*|^.*error message.*", blg, re.MULTILINE)
    accepted += [w for w in bibtex_warnings if any(p.search(w) for p in allowed)]
    bibtex_warnings = [w for w in bibtex_warnings if w not in accepted]

    sources_text = "\n".join(
        strip_comments(p.read_text(encoding="utf-8", errors="replace"))
        for p in source_files(tex)
    )
    aux = read_aux(outdir, tex.stem)
    cited, cite_all = cited_in_order(aux)
    entries, bib_files = bib_keys(aux, tex.parent, sources_text)
    if re.search(r"\\bibitem", sources_text):
        entries = {
            k: ""
            for k in re.findall(r"\\bibitem(?:\[[^]]*\])?\{([^}]+)\}", sources_text)
        }
    external_labels: set[str] = set()
    external_cited: set[str] = set()
    # \Variant in \externaldocument{main\Variant} is "-anonymised" in the anonymised
    # wrappers and empty otherwise, matching the file being checked.
    variant = "-anonymised" if tex.stem.endswith("-anonymised") else ""
    for prefix, name in re.findall(
        r"\\externaldocument(?:\[([^]]*)\])?\{([^}]+)\}", sources_text
    ):
        name = re.sub(r"\\Variant(?:\{\})?", variant, name)
        ext_text = read_aux(tex.parent, name)
        external_labels.update(prefix + k for k in label_anchors(ext_text))
        external_cited.update(cited_in_order(ext_text)[0])
    missing = [k for k in cited if k not in entries]
    uncited = (
        []
        if cite_all
        else [k for k in entries if k not in cited and k not in external_cited]
    )

    numbers = bib_numbers(aux)
    order_note = "Skipped (No Bibliography Numbers in .aux)"
    out_of_order: list[str] = []
    if numbers and is_author_year(sources_text):
        order_note = "Skipped (Author-Year Citations: The Style Orders the List)"
    elif numbers and all(numbers.get(k, "").isdigit() for k in cited if k in numbers):
        in_list = [k for k in cited if k in numbers]
        sequence = [int(numbers[k]) for k in in_list]
        out_of_order = [
            f"{k} Is [{numbers[k]}]"
            for k, n, e in zip(in_list, sequence, sorted(sequence), strict=True)
            if n != e
        ][:10]
        order_note = "OK" if not out_of_order else "Out of Order"

    anchors = label_anchors(aux)
    referenced: set[str] = set()
    for group in re.findall(REF_COMMANDS, sources_text):
        referenced.update(k.strip() for k in group.split(","))
    floats = float_entries(aux)
    float_anchors = {anchor for *_rest, anchor in floats}
    float_labels = {k for k, anchor in anchors.items() if anchor in float_anchors}
    unreferenced_floats = sorted(float_labels - referenced)
    labelled_anchors = {anchors[k] for k in float_labels}
    unlabelled_floats = [
        f"{kind} {number}"
        for kind, number, _page, anchor in floats
        if anchor not in labelled_anchors
    ]
    broken_refs = sorted(
        k for k in referenced - set(anchors) - external_labels if "#" not in k
    )

    hyperref = bool(re.search(r"^Package: hyperref", log, re.MULTILINE))
    no_link_entries = [
        k
        for k, body in entries.items()
        if body and not re.search(r"[,\s](doi|url)\s*=", body, re.IGNORECASE)
    ]
    preprints = [k for k, v in entries.items() if unreviewed_kind(v) == "preprint"]
    books = [k for k, v in entries.items() if unreviewed_kind(v) == "book"]
    bare_urls = re.findall(
        r"(?<![{=/\w])(https?://[^\s}{]+)",
        re.sub(r"\\(?:url|href)\{[^}]*\}", "", sources_text),
    )
    years = sorted(
        int(y)
        for body in entries.values()
        for y in re.findall(r"[,\s]year\s*=\s*[{\"]?(\d{4})", body, re.IGNORECASE)
    )

    def section(title: str, items: list[str], blocking: bool) -> None:
        print(f"\n{title}: {len(items)}")
        for item in items[:40]:
            print("  - " + item)
        if len(items) > 40:
            print(f"  ... {len(items) - 40} More")
        if blocking and items:
            problems.append(f"{title}: {len(items)}")

    pdf = outdir / f"{tex.stem}.pdf"
    print(f"\nPDF: {pdf}")
    print(f"Log: {log_path}")
    section("Errors", found["error"], True)
    section("Overfull Boxes (Overflow)", found["overfull"], True)
    section("Missing Glyphs", found["missing_char"], True)
    section(
        "Blocking Warnings (Undefined, Duplicate, Rerun, Float Too Large)",
        blocking_warnings,
        True,
    )
    section("BibTeX Warnings", bibtex_warnings, True)
    section("Broken \\ref Targets", broken_refs, True)
    section("Cited but Missing from Bibliography", missing, True)
    section("Bibliography Entries Never Cited", uncited, True)
    section("Preprints in Bibliography", preprints, True)
    section("Books in Bibliography", books, not args.allow_books)
    section("Figures or Tables Never Referenced in Text", unreferenced_floats, True)
    section("Figures or Tables Without a \\label", unlabelled_floats, True)
    print(f"\nCitation Order of First Appearance: {order_note}")
    for item in out_of_order:
        print("  - " + item)
    if out_of_order:
        problems.append("Citations Not Numbered in Order of First Appearance")
    print(f"Package hyperref Loaded: {'Yes' if hyperref else 'No'}")
    if not hyperref:
        problems.append(
            "The hyperref Package Is Not Loaded, So Links Are Not Clickable"
        )

    if pdf.exists():
        report, pdf_problems, placement = pdf_checks(
            pdf,
            floats,
            appendix_page(aux),
            bib_targets(entries, cited),
            args.render,
            args.check_links,
        )
        print()
        print("\n".join(report))
        problems += pdf_problems
        section(
            "Figures or Tables More Than One Page After Their First Mention",
            placement,
            True,
        )

    section("Bibliography Entries Without doi or url", no_link_entries, False)
    section("Bare URLs Outside \\url or \\href", sorted(set(bare_urls)), False)
    if years:
        print(
            f"\nReference Years: {years[0]} to {years[-1]}, Median {years[len(years) // 2]}"
        )
    section("Underfull Boxes", found["underfull"], False)
    section(
        "Other Warnings",
        [w for w in found["warning"] if w not in blocking_warnings],
        False,
    )
    section("Accepted by --allow (Name Each in the Final Reply)", accepted, False)
    print(
        f"\nBibliography Files: {', '.join(str(p) for p in bib_files) or 'None Found'}"
    )

    print("\nRESULT: " + ("CLEAN" if not problems else "NOT CLEAN"))
    for problem in problems:
        print("  - " + problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
