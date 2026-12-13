# Fixes

Read the section for the problem `check_paper.py` or the rendered pages show.

## Install Tectonic

Only after the user agrees. Save `https://drop-ps1.fullyjustified.net` (Windows) or `https://drop-sh.fullyjustified.net` (POSIX) to `.agent-local/downloads/`, read it, and run it from the folder the build expects (else the repo root) with `powershell -ExecutionPolicy Bypass -File <script>` or `sh <script>`, never piped to `iex` or `sh`. It unpacks `tectonic(.exe)` there, overwriting any copy, and pins its own version (0.17.0, Last verified: 2026-12-13). Report it. Never add it to `PATH`. Git-ignore it and `.cache/`. First runs download packages. Older guides add `--reruns 3` because Tectonic 0.15 looped to six passes. 0.17.0 stops by itself, so the flag is not needed.

- **`check_paper.py` fails with `FileNotFoundError: [WinError 2]` at `compile_paper`**: a relative `--tectonic ./tectonic.exe` is resolved from another working directory. Pass an absolute path. Check: the log shows `$ tectonic.exe ...` followed by TeX output.
- **`Undefined control sequence` at `\fpeval` or at `\usepackage{xfp}`**: Tectonic's bundle has neither. Compute derived numbers (differences, ratios, ranges) in the script that generates the values, not in TeX. Check: the PDF shows the number.

## Overflow

- Figures: `\includegraphics[width=\linewidth,height=0.4\textheight,keepaspectratio]`. Use `\columnwidth` in two columns. Crop with `trim`, `clip` (`\adjincludegraphics`).
- Tables: `tabularx` with ragged `X` or `p{}` columns, split cells, `\small`, smaller `\tabcolsep`. Then `adjustbox` `max width=\linewidth` if still readable. `longtable` beyond a page.
- Equations: `multline`, `split`, `aligned`.
- URLs, paths, identifiers: `xurl`, `\nolinkurl`, `\renewcommand{\_}{\origunderscore\allowbreak}` after `\let\origunderscore\_`, `\detokenize{#1}` in macros, never `\path` in macro arguments or captions. `\setlength{\emergencystretch}{2em}`.
- Template-internal (for example an empty box in a class `\maketitle`): confirm in the PDF, then `--allow`.

## Placement

- Floats: `[htbp]` right after the first-mentioning paragraph. Use `figure*` just before it. `\usepackage[section]{placeins}` and `\FloatBarrier`, with `\topfraction` 0.9, `\textfraction` 0.07, `\floatpagefraction` 0.8.
- If floats still drift: non-floating `minipage` environments that set `\@captype` and keep the class caption style, plus `\raggedbottom`.
- **Two-column paper: several `table*` cited on one page land two pages later**: full-width floats queue first in, first out, so a later one cannot pass earlier ones, and one float page holds only two or three. Move a table whose numbers the body already states to the appendix, or shrink the others (`\scriptsize`, narrower columns), until the queue fits the next page. Moving a float's source earlier only shifts the drift to the floats before it. Check: `check_paper.py` reports no float more than one page after its first mention.

## Bibliography

### Check References

`refchecker` (MIT) compares every entry with Crossref, OpenAlex, Semantic Scholar, and DBLP. Run it without an LLM provider, in its own virtual environment because it has many dependencies. Last verified: 2026-12-13 with 3.1.22.

```bash
python -m venv .cache/refchecker
.cache/refchecker/bin/python -m pip install academic-refchecker==3.1.22 --cache-dir .cache/pip
.cache/refchecker/bin/academic-refchecker --paper refs.bib --report-file .agent-local/output/references.json --report-format json
```

- On Windows use `Scripts/` instead of `bin/`, and set `PYTHONUTF8=1`.
- It exits 0 even with findings, so read the summary. Fix each warning from the publisher's page. `Could not verify` means no database has the title: the entry is invented, misspelt, or obscure, so find its DOI page or drop it.
- It accepted a retracted paper without a warning. `check_paper.py --check-links` covers that: it asks Crossref for retractions of every cited DOI.

### Entries and Styles

- Metadata: Crossref `https://api.crossref.org/works?query.bibliographic=<title>&rows=2` (space out to avoid 429), arXiv batch `https://export.arxiv.org/api/query?id_list=ID1,ID2` (to trace preprints to their peer-reviewed venue), and publisher pages. DBLP, IEEE Xplore, and JSTOR block automation. Full author lists and DOI-version pages.
- DOI returning 403 or 202: fine if `https://doi.org/<doi>` redirects (302) to the right publisher.
- Preprints (arXiv, bioRxiv, SSRN): never cite them (`SKILL.md`). Replace with the peer-reviewed journal or conference entry, or drop the claim. Brace acronyms in titles (`{BERT}`).
- Books blocked by `check_paper.py`: in a thesis, or where the venue's guidelines accept books, rerun with `--allow-books`. Take the document type from its class, title page, or the user. Otherwise replace the book with a peer-reviewed paper.
- `volume and number` (plainnat): drop `number` from `@inproceedings`. `empty pages` for venues without pages: `--allow`, never invent pages.
- Order: `\usepackage[numbers,sort&compress]{natbib}` with `unsrtnat`, while `plain` and `plainnat` sort alphabetically.
- **No-references copy**: keep `\bibliography` and, under `\ifdefined\NoReferences` inside `\makeatletter`, redefine `thebibliography` as `{\setbox0=\vbox\bgroup\list{}{\usecounter{enumiv}}}{\endlist\egroup}` so citations keep their numbers. Without `\usecounter{enumiv}`, `\bibitem` fails with `Undefined control sequence` at `\@listctr`. Check: the PDF has no reference list and no `[?]` citations.

## Links

- `\usepackage{doi}` with natbib. If a `.bst` calls `\doi` with `dx.doi.org`, define `\newcommand*{\doi}[1]{\href{https://doi.org/#1}{\path{#1}}}`. `unsrt` and `plain` drop `doi` and `url` fields.
- `cleveref` after `hyperref` with `[capitalise,noabbrev]`, and `\hypersetup{pdftitle=..., pdfauthor=...}`.
- Duplicate destinations: give the counter a unique `\theH<counter>`, for algorithmicx `\def\theHALG@line{\thealgorithm.\arabic{ALG@line}}`.
- **PDF has no bookmarks. Tectonic notes "Not writing `main.out`: it would be empty"**: the Elsevier sample line `\let\WriteBookmarks\relax` makes hyperref's XeTeX driver skip every outline entry. Delete it. Add `\hypersetup{bookmarksnumbered=true}`, `\pdfbookmark[1]{...}{...}` before `\maketitle` (title) and after each `\section*`, and `\apptocmd{\bibsection}{\pdfbookmark[1]{References}{references}}{}{}`. The CAS abstract is written verbatim to `\jobname.abs`, which drops a leading command (it prints `[1]Abstractabstract`), so put `\pdfbookmark[1]{Abstract}{abstract}` on the line just before `\begin{abstract}`, not inside it. Check: pypdf `reader.outline` titles and `get_destination_page_number`.
- Harmless stderr: Fontconfig errors, invalid UTF-8 notes from upstream packages.

### Separate Supplement

When a page limit forces one: shared packages and macros in one `paper-preamble.tex` that both files `\input`, `\usepackage{xr-hyper}` before `hyperref`, `\externaldocument[S-]{supplementary\Variant}` in the manuscript and `[M-]{main\Variant}` in the supplement, and S-numbering there (`\renewcommand{\thetable}{S\arabic{table}}`, likewise section, figure, equation, algorithm). `\cref{S-label}` works across files. Tectonic deletes `.aux` unless run with `--keep-intermediates`, and each pair must build manuscript, supplement, manuscript. hyperref's `Invalid page number (0)`, once per cross-file link, is harmless: the GoToR links use named destinations. In a `onecolumn` supplement, `[!tp]` floats land above `\maketitle`, so place early algorithms and tables with `[H]`. Check: `check_paper.py` on both files, and the page count of the manuscript and its anonymised copy (a shorter author footnote moves floats).
