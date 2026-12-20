---
name: latex-research-papers
description: Writes, edits, and verifies academic LaTeX manuscripts. Use for papers, preprints, theses, venue templates, citations, floats, compilation, or submission PDFs such as anonymised and no-references copies.
---

# LaTeX Research Papers

## Process

1. Preserve the venue, template, class, plot sources and build command unless in scope. Use `git diff` and `rg` to locate affected material.
2. Select a venue only when requested or necessary. Verify official scope, template, submission limits and author instructions.
3. Check affected [evidence and citations](#evidence-and-citations). Extend to the whole paper only on request.
4. Derive required [submission variants](#submission-variants). Use ChkTeX for relevant lint checks.
5. Build requested deliverables once using the project command or [scripts/check_paper.py](scripts/check_paper.py) with repo-local dependencies.
   - Run `python <skill>/scripts/check_paper.py main.tex`. Adjust entry file and add `--render .agent-local/output/paper-pages` or `--check-links` as needed.
   - [Install Tectonic](#install-tectonic) if required. Retain requested PDFs. Use `--allow REGEX` only for confirmed harmless template output.
6. Review changed and displaced pages for readability, layout, references, links and venue compliance. Apply [Fixes](#fixes).
   - Check page counts, metadata and searchable text with `pdfinfo` and `pdftotext`.
   - Inspect rendered pages, annotations, links and outlines with PyMuPDF. Check all for identifying details when anonymising.

## Rules

- Keep template fixes in the preamble.
- No overflow anywhere: text, figures, tables, equations, captions, bibliography. Never mask it with `\sloppy`, `\hfuzz`, `\vfuzz`, or a blanket `\resizebox`.
- Give every figure and table a caption and label.
- Refer to each in the text.
- Outside appendices, insert each after its first mention and place it on that page or the next.
- Supplements go in the same PDF so references stay links.
- When a separate supplementary PDF is required, link the two documents with `xr-hyper` (`\externaldocument`, compiled main, supplement, main), which `check_paper.py` resolves.

### Evidence and Citations

- Trace results, numbers, and figures to project result files.
- Trace external claims to opened sources per `internet-research`. Match the evidence on scope, causality, and novelty.
- Remove unverifiable claims and report them.
- Check metadata and status via [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) and [Retraction Watch](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/).
- Verify publisher passages, authors, title, venue, year, volume, issue, pages and DOI. Report access gaps and abstract-only support.
- Use published, peer-reviewed journal or conference papers, preferably recent. Exclude preprints, books, unreviewed sources, and invented entries.
- Drop or report claims with only preprint support.
- Match every citation to one entry and cite every entry. Use a `doi` or a verified `url`.
- Numeric citations are numbered in order of first appearance (`unsrtnat`, `IEEEtran`, biblatex `sorting=none`).
- If the venue mandates another order, follow it and say so.

### Prose and PDF

- Apply the shared punctuation rules to all paper prose, including captions and highlights. Preserve required TikZ and class syntax.
- Avoid first person and "the authors" throughout, except proper names and quotations. Make the work the subject or use passive voice.
- `hyperref` loaded once (many classes load it), citations, cross-references (`\ref`, `\cref`, never typed numbers), URLs (`\url`, `\href`), and DOIs are clickable.
- The PDF has numbered bookmarks for the title, abstract, every section, and the references.

## Fixes

- Read the section for the requested variant or the problem `check_paper.py` or the rendered pages show.

### Submission Variants

- Derive each requested or required variant from `main.tex`. Define `\Anonymised`, `\TitlePage`, or `\NoReferences` in its wrapper, then `\input{main}`. Guard variant content using `\ifdefined`.
- In `main-anonymised.tex`, strip names, emails, affiliations, ORCIDs, PDF author metadata, and identifying links.
- Use "Anonymous" in the running head.
- Build `supplementary-anonymised.tex` when a separate supplement is required.
- In `main-title-page.tex`, include the full title, authors in order, affiliations, abstract, and 3 to 5 keywords.
- Ask for any missing corresponding author name, institutional email, phone, or postal address.
- End the copy after the corresponding author with `\expandafter\endinput\fi`.
- End its wrapper with `\end{document}`.
- In `main-no-references.tex`, omit the reference list and keep citations resolved using the [bibliography recipe](#bibliography).
- Link variants with `\externaldocument{main\Variant}` per the [links recipe](#links).

### Install Tectonic

- Follow `repo-local-workspace` for local installation. Ask before overwriting an existing binary.
- Save `https://drop-ps1.fullyjustified.net` (Windows) or `https://drop-sh.fullyjustified.net` (POSIX) to `.agent-local/downloads/` and read it.
- Run from the build folder or repo root with `powershell -ExecutionPolicy Bypass -File <script>` or `sh <script>`. Avoid piping to `iex` or `sh`.
- Report the installed version (the installer selects it, 0.17.0 in October 2026). Keep `tectonic(.exe)` and `.cache/` ignored and off `PATH`.
- Expect package downloads on first run. Keep `--reruns 3` to avoid six-pass loops in Tectonic 0.15.

- **`check_paper.py` fails with `FileNotFoundError: [WinError 2]` at `compile_paper`**: a relative `--tectonic ./tectonic.exe` is resolved from another working directory.
  - Pass an absolute path. Check: the log shows `$ tectonic.exe ...` followed by TeX output.
- **`Undefined control sequence` at `\fpeval` or at `\usepackage{xfp}`**: Tectonic's bundle has neither.
  - Compute derived numbers (differences, ratios, ranges) in the script that generates the values, not in TeX.
  - Check: the PDF shows the number.

### Overflow

- Figures: `\includegraphics[width=\linewidth,height=0.4\textheight,keepaspectratio]`. Use `\columnwidth` in two columns. Crop with `trim`, `clip` (`\adjincludegraphics`).
- Tables: `tabularx` with ragged `X` or `p{}` columns, split cells, `\small`, smaller `\tabcolsep`.
- Then `adjustbox` `max width=\linewidth` if still readable. `longtable` beyond a page.
- Equations: `multline`, `split`, `aligned`.
- URLs, paths, identifiers: `xurl`, `\nolinkurl`, `\renewcommand{\_}{\origunderscore\allowbreak}` after `\let\origunderscore\_`, `\detokenize{#1}` in macros, never `\path` in macro arguments or captions.
- `\setlength{\emergencystretch}{2em}`.
- Template-internal (for example an empty box in a class `\maketitle`): confirm in the PDF, then `--allow`.

### Placement

- Floats: `[htbp]` right after the first-mentioning paragraph. Use `figure*` just before it.
- `\usepackage[section]{placeins}` and `\FloatBarrier`, with `\topfraction` 0.9, `\textfraction` 0.07, `\floatpagefraction` 0.8.
- If floats still drift: non-floating `minipage` environments that set `\@captype` and keep the class caption style, plus `\raggedbottom`.
- **Two-column `table*` floats land two pages after citation.** Full-width floats queue in order, and only two or three fit per float page.
  - Move tables whose numbers already appear in the text to the appendix.
  - Or use `\scriptsize` or narrower columns until the floats fit the next page.
  - Moving a float's source earlier only shifts the drift to the floats before it.
  - Check: `check_paper.py` reports no float more than one page after its first mention.

### Bibliography

- Metadata: Crossref `https://api.crossref.org/works?query.bibliographic=<title>&rows=2` (space out to avoid 429), arXiv batch `https://export.arxiv.org/api/query?id_list=ID1,ID2` (to trace preprints to their peer-reviewed venue), and publisher pages.
- DBLP, IEEE Xplore, and JSTOR block automation. Full author lists and DOI-version pages.
- DOI returning 403 or 202: fine if `https://doi.org/<doi>` redirects (302) to the right publisher.
- Brace acronyms in bibliography titles (`{BERT}`). Follow the [citation rules](#evidence-and-citations) for preprints.
- `volume and number` (plainnat): drop `number` from `@inproceedings`. `empty pages` for venues without pages: `--allow`, never invent pages.
- Order: `\usepackage[numbers,sort&compress]{natbib}` with `unsrtnat`, while `plain` and `plainnat` sort alphabetically.
- **No-references copy**: keep `\bibliography` and, under `\ifdefined\NoReferences` inside `\makeatletter`, redefine `thebibliography` as `{\setbox0=\vbox\bgroup\list{}{\usecounter{enumiv}}}{\endlist\egroup}` so citations keep their numbers.
  - Without `\usecounter{enumiv}`, `\bibitem` fails with `Undefined control sequence` at `\@listctr`.
  - Check: the PDF has no reference list and no `[?]` citations.

### Links

- `\usepackage{doi}` with natbib.
- If a `.bst` calls `\doi` with `dx.doi.org`, define `\newcommand*{\doi}[1]{\href{https://doi.org/#1}{\path{#1}}}`.
- `unsrt` and `plain` drop `doi` and `url` fields.
- `cleveref` after `hyperref` with `[capitalise,noabbrev]`, and `\hypersetup{pdftitle=..., pdfauthor=...}`.
- Duplicate destinations: give the counter a unique `\theH<counter>`, for algorithmicx `\def\theHALG@line{\thealgorithm.\arabic{ALG@line}}`.
- **Missing PDF bookmarks or empty `main.out`.** Remove the Elsevier `\let\WriteBookmarks\relax` override.
  - Add `\hypersetup{bookmarksnumbered=true}`, `\pdfbookmark[1]{...}{...}` before `\maketitle` (title) and after each `\section*`, and `\apptocmd{\bibsection}{\pdfbookmark[1]{References}{references}}{}{}`.
  - CAS writes the abstract verbatim to `\jobname.abs` and drops a leading command, producing `[1]Abstractabstract`.
  - Put `\pdfbookmark[1]{Abstract}{abstract}` immediately before `\begin{abstract}`.
  - Check: pypdf `reader.outline` titles and `get_destination_page_number`.
- Harmless stderr: Fontconfig errors, invalid UTF-8 notes from upstream packages.
- **Separate supplement for a page limit.**
  - Share packages and macros via `\input` of `paper-preamble.tex` in both files.
  - Load `\usepackage{xr-hyper}` before `hyperref`.
  - Use `\externaldocument[S-]{supplementary\Variant}` in the manuscript and `[M-]{main\Variant}` in the supplement.
  - Number supplement sections, figures, tables, equations, and algorithms with S prefixes, e.g. `\renewcommand{\thetable}{S\arabic{table}}`.
  - `\cref{S-label}` works across files.
  - Retain Tectonic `.aux` files with `--keep-intermediates`.
  - Build each pair in manuscript, supplement, manuscript order.
  - hyperref may print `Invalid page number (0)` once per cross-file link. GoToR links still use named destinations.
  - In a `onecolumn` supplement, `[!tp]` floats land above `\maketitle`, so place early algorithms and tables with `[H]`.
  - Check: `check_paper.py` on both files, and the page count of the manuscript and its anonymised copy (a shorter author footnote moves floats).

## Verification

- [ ] For content or reference edits, trace affected claims, citations, and figures to their sources and check the applicable venue rules.
- [ ] For build or layout work, record the command, resulting PDFs, affected pages inspected, remaining warnings, and unverified checks.
- [ ] For a submission variant, check the PDF's text, metadata, links, and page content as required by that variant.
