# Submission Copies

Read when building the deliverables. Every paper ships four PDFs from one source, all built with the project's command.

## Files

- `main.tex`: the paper.
- `main-anonymised.tex`: double-anonymised submission copy, with no author names, e-mails, affiliations, ORCIDs, `pdfauthor`, or identifying links such as the repository URL, and "Anonymous" in the running head.
- `main-title-page.tex`: full title, all authors in order, affiliations, abstract, 3 to 5 keywords, and a "Corresponding author" section with name, institutional e-mail, phone, and postal address, asked from the user, never invented. It ends there with `\expandafter\endinput\fi`, so its wrapper ends with `\end{document}`.
- `main-no-references.tex`: Turnitin similarity copy without the reference list, with citations still resolved. The recipe is in [latex-fixes.md](latex-fixes.md#bibliography).

## Wrappers

Each wrapper is `\def\Anonymised{}`, `\def\TitlePage{}`, or `\def\NoReferences{}` then `\input{main}`, and `main.tex` guards those parts with `\ifdefined`.

A separate supplement (when the venue's page limit forces one, see [latex-fixes.md](latex-fixes.md#separate-supplement)) gets a matching `supplementary-anonymised.tex`, linked through `\externaldocument{main\Variant}`.
