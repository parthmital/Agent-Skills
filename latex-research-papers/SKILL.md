---
name: latex-research-papers
description: Writes, edits, checks, or compiles academic LaTeX. Use for papers, manuscripts, preprints, theses, journal templates, citations, figures, tables, layout, and requested variants such as anonymised or no-references PDFs.
---

# LaTeX Research Papers

## Process

1. Scope the request to content, references, layout, venue, build, or a variant. Preserve the existing venue, template, and build command unless they are part of the task.
2. Select a venue only when requested or required for submission. Use the official template, verify scope and author guidelines, and preserve class, style, and plot sources.
3. Fact-check new or affected claims and citations. Reuse current claim-to-source evidence. Extend to the full paper when requested.
4. For build or PDF verification, use the project command or `python <skill>/scripts/check_paper.py main.tex`. Add `--render .agent-local/output/paper-pages` and `--check-links` to that run when needed.
   - Use repo-local PDF dependencies. If Tectonic is missing and required, follow [references/latex-fixes.md](references/latex-fixes.md#install-tectonic).
   - Retain the resulting PDF if it is the requested deliverable. Avoid a separate build for the same artefact.
   - Review changed pages and any pages whose layout, references, or float placement shifted. Fix blockers per [references/latex-fixes.md](references/latex-fixes.md). Use `--allow REGEX` only for confirmed harmless template output.

## Paper Tools

- **Scope and venue.** Use `git diff` to isolate changed sources and `rg` to locate the affected figures, labels, bibliography entries, and template settings. Check scope, submission limits, and class options in the venue's author instructions. [Git diff](https://git-scm.com/docs/git-diff), [ripgrep](https://github.com/BurntSushi/ripgrep).
- **Evidence and citations.** Use Crossref DOI lookup for bibliographic metadata and Crossref's Retraction Watch data for a status check. Confirm metadata, publication status, and claim support against the publisher and the cited passage. [Crossref REST API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/), [Retraction Watch data](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/).
- **Source, build, and layout.** Use ChkTeX for relevant LaTeX lint warnings and the existing build or `check_paper.py` for compiled output. Use PyMuPDF to inspect rendered pages, link targets, annotations, and the outline when needed. Review float placement, readability, and venue compliance on the affected pages. [ChkTeX](https://ctan.org/pkg/chktex), [PyMuPDF](https://pymupdf.readthedocs.io/en/latest/tutorial.html).
- **Variants.** Use `pdfinfo` and `pdftotext` to check changed page counts, metadata, and searchable text. For anonymisation, inspect identifying text, metadata, link targets, and rendered pages. [pdfinfo](https://manpages.debian.org/bookworm/poppler-utils/pdfinfo.1.en.html), [pdftotext](https://manpages.debian.org/bookworm/poppler-utils/pdftotext.1.en.html).

## Rules

- Keep template fixes in the preamble.
- No overflow anywhere: text, figures, tables, equations, captions, bibliography. Never mask it with `\sloppy`, `\hfuzz`, `\vfuzz`, or a blanket `\resizebox`.
- Every figure and table has a caption and label, is referenced in the text, and is placed right after the paragraph that first mentions it, landing on that page or the next (appendix exempt).
- Supplements go in the same PDF so references stay links.
- When a separate supplementary PDF is required, link the two documents with `xr-hyper` (`\externaldocument`, compiled main, supplement, main), which `check_paper.py` resolves.
- Trace results, numbers, and figures to project result files.
- Trace external claims to opened sources per `internet-research`. Match the evidence on scope, causality, and novelty.
- Remove unverifiable claims and report them.
- For references in scope, open the DOI or publisher page when existing evidence is insufficient. Check access, retraction status, and the passage that supports the claim.
- Verify authors, title, venue, year, volume, issue, pages, and DOI. Report claims backed by an abstract alone.
- Use published, peer-reviewed journal or conference papers, preferably recent. Exclude preprints, books, unreviewed sources, and invented entries.
- Drop or report claims with only preprint support.
- Match every citation to one entry and cite every entry. Use a `doi` or a verified `url`.
- Numeric citations are numbered in order of first appearance (`unsrtnat`, `IEEEtran`, biblatex `sorting=none`). If the venue mandates another order, follow it and say so.
- No semicolons in the paper's text, captions, or highlights: split the sentence or use a comma and conjunction.
- Only syntax that needs one (TikZ, the class's author-year multi-citation separator) is exempt.
- No first person (I, we, me, us, my, our, ours, ourselves, or "the authors" as a stand-in) anywhere, including the abstract, captions, highlights, acknowledgements, and appendices.
- Make the work the subject (`This study proposes`, `The model achieves`) or use the passive voice.
- Only verbatim quotations and proper names are exempt.
- Build only requested or required deliverables. Derive variants from the same `main.tex` source:
  - `main-anonymised.tex` strips names, emails, affiliations, ORCIDs, PDF author metadata, and identifying links. Use "Anonymous" in the running head.
  - `main-title-page.tex` contains the full title, authors in order, affiliations, abstract, and 3 to 5 keywords.
  - Ask for corresponding author name, institutional email, phone, and postal address.
  - End that copy after the corresponding author with `\expandafter\endinput\fi`.
  - End its wrapper with `\end{document}`.
  - `main-no-references.tex` omits the reference list and keeps citations resolved. Use the [bibliography recipe](references/latex-fixes.md#bibliography).
- Define `\Anonymised`, `\TitlePage`, or `\NoReferences` in each wrapper, then `\input{main}`. Guard variant content using `\ifdefined`.
- For required separate supplements, build `supplementary-anonymised.tex` too.
- Link variants with `\externaldocument{main\Variant}` per the [links recipe](references/latex-fixes.md#links).
- `hyperref` loaded once (many classes load it), citations, cross-references (`\ref`, `\cref`, never typed numbers), URLs (`\url`, `\href`), and DOIs are clickable.
- The PDF has numbered bookmarks for the title, abstract, every section, and the references.

## Verification

- [ ] Affected claims, citations, or layout checked against the applicable venue and evidence.
- [ ] Requested PDFs or source edits delivered. Report affected pages, remaining warnings, and unverified checks where relevant.
