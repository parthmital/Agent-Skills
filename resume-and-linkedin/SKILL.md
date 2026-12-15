---
name: resume-and-linkedin
description: Writes, updates, or tailors a single-page LaTeX resume from ground-truth documentation with ATS keyword coverage, and turns project or role write-ups into human-first LinkedIn descriptions (projects at most 500 characters, experience at most 1,000) that lead with impact, both with no invented claims. Use when the user asks to write, update, rewrite, tighten, or tailor a resume or CV, rewrite resume bullets, fit a resume on one page, tailor it to a job description, set up a resume workspace, or write a LinkedIn project or experience description, summary, or post. Not for cover letters.
---

# Resume and LinkedIn

## When to Use

- Output **Resume**: writing, tailoring, or tightening a resume or its bullets.
- Output **LinkedIn**: converting a README or project write-up into a LinkedIn project description.
- Not for cover letters, or for READMEs (`project-docs`).

## Shared Rules

1. Every metric, title, date, tool, and claim traces to the source. Metrics and units exactly as written there.
   - Never invent, estimate, round, or infer one.
   - A bullet that needs an undocumented metric is written without it, and the reply says so.
2. Before writing, list in-scope roles, projects, achievements, exact metrics, and technologies. Keep them all unless the user approves a cut.
3. Bullet shape: what was built and the problem, how (engineering, analysis, architecture), documented result, then impact.
   - Lead with a strong, specific verb (`Architected`, `Engineered`, `Implemented`, `Migrated`, `Trained`, `Benchmarked`, `Deployed`, `Quantised`, `Orchestrated`, `Consolidated`, `Automated`), no opener more than twice per document.
4. No buzzwords (innovative, cutting-edge, seamless, revolutionary, passionate, scalable without a number), no bare technology lists, no em dashes or semicolons.
5. A job description only guides which documented content and keywords to choose and order.
   - Never add a skill because it asks for it. List unsupported important keywords for the user instead.
6. If sources contradict each other, use the most specific or recent one and mention the contradiction.

## Process

### Resume

- If the workspace is missing, copy [assets/resume-template.tex](assets/resume-template.tex) to `Resume.tex` and ask for source documents.
- Edit only the resume file. Ask which one if several exist.
- Read `Education/` for transcripts, grades, coursework, and certifications, and `Experience/` for roles.
- Use `Projects/Present/` for flagship projects. Use `Projects/Past/` and `Projects/Future/` only for Technical Skills keywords.

1. Read only the source evidence needed for the requested roles, projects, or edits.
   - With a job description, extract its required and preferred skills, then rank documented content by match.
2. Write per Shared Rules and these resume rules:
   - Edit only content inside existing macros (`\resumeSubheading`, `\resumeItem`, `\resumeProject`, `\skillCategory`, `\Candidate...`).
   - Never change the preamble, packages, geometry, margins, fonts, spacing, section order, macro definitions, or any ground-truth file.
   - About 200 characters (two printed lines) per bullet as a guide. Bullet counts follow depth and impact, most relevant first.
   - Each bullet bolds its single most impactful element with `\textbf{...}` (metric, outcome, or scale), never a bare technology name. `\&` instead of "and".
   - No redundancy: Experience and Projects show depth, Coursework uses formal curriculum titles from `Education/`, and Technical Skills holds only keywords not shown elsewhere, job description matches first.
   - ATS-parseable: standard headings (`Education \& Certifications`, `Experience`, `Projects \& Research`, `Technical Skills`), `Month Year -- Month Year` dates, single column.
   - Escape `\%`, `\&`, `\_`, `\$`, `\#`, official tool spellings.
3. For layout-affecting changes, fit to one page. Batch wording edits before compiling: cut filler and articles, shorten phrasing (`using` to `with`), merge related bullets of one role, trim bullets that spill a few words onto a new line, move secondary tools to Technical Skills and merge its categories.
   - If it still does not fit, stop and ask what to cut, listing candidates.
4. Compile: with `pdflatex` available, run `pdflatex -interaction=nonstopmode -output-directory .agent-local/tmp/resume-build Resume.tex` in the workspace, read `Output written on ... (N page` from the log, then delete the build folder.

### LinkedIn

1. Get the source, asking if none is given.
   - Read the README and relevant primary evidence for outcomes, methods, and limits. Stop when the requested claims are supported.
2. Never copy resume bullets.
   - Write one plain sentence on the problem and who it serves, then 3 to 6 bullets starting with `•`, each pairing what was achieved with how (method, architecture, key tools) and the exact documented evidence (metrics with their units and test set, papers with venue and status, adoption or feedback).
   - Cover every major piece of work in the source.
   - Do not simplify away technical detail or metrics: engineers read LinkedIn too.
   - A bullet may carry several related items.
3. Count characters including spaces. Limits: 500 for a project, 1,000 for an experience entry.
   - Over the limit: compress, never drop a listed item.
   - In order: cut filler and adjectives, shorten phrasing, merge related bullets, fold technologies into the clause they serve, use `&`, `~`, `→`, `+`, and common abbreviations.
   - Count the final text after each batch of edits.
4. Reply with only the description in one code block.
   - Add one short line after it only when something needs attention: a contradiction, an unsupported claim left out, or an item that could not fit.

## Resume and LinkedIn Tools

- **Source and scope.** Use `rg` for textual records and `pdftotext -layout` for text-based transcripts, certificates, or papers. Confirm exact figures, units, and dates on the source page when extraction shifts columns or text. Match requirements to documented evidence manually. [ripgrep](https://github.com/BurntSushi/ripgrep), [pdftotext](https://manpages.debian.org/bookworm/poppler-utils/pdftotext.1.en.html).
- **Resume.** Use `git diff -- Resume.tex` to inspect the editable macro arguments. Compile with the existing command, confirm the page count with `pdfinfo`, and inspect `pdftotext` output for reading order and missing text. Compare metrics and claims to their sources, and inspect the rendered page for fit. [Git diff](https://git-scm.com/docs/git-diff), [pdfinfo](https://manpages.debian.org/bookworm/poppler-utils/pdfinfo.1.en.html), [pdftotext](https://manpages.debian.org/bookworm/poppler-utils/pdftotext.1.en.html).
- **LinkedIn.** Use Python `len()` on the exact description to count Unicode code points, including bullet markers, spaces, and line breaks. Check the destination field's own counter when available. Review omissions and emphasis against the evidence list. [Python built-in functions](https://docs.python.org/3/library/functions.html#len).

## Verification

- [ ] Every claim and metric traces to the source, and every listed item appears or the user agreed to cut it.
- [ ] Resume: only the target `.tex` changed, content only.
  - One page verified by compiling, or reported unverified with the sections that grew.
  - Projects only from `Projects/Present/`.
  - Verb limit, one `\textbf{...}` per bullet, escaping, headings, and single column intact.
- [ ] LinkedIn: claims traced to relevant sources, at most 500 (project) or 1,000 (experience) characters, counted.
  - One opening sentence plus 3 to 6 `•` bullets that lead with outcomes, not a technology list or a copy of the resume bullets.
- [ ] Final reply lists claims left without metrics, unsupported job description keywords, and anything outside editable content (reported, not fixed).
