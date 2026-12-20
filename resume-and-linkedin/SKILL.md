---
name: resume-and-linkedin
description: Writes evidence-backed LaTeX resumes and LinkedIn copy. Use to create or tailor a resume or CV, improve bullets, fit a resume on one page, set up a resume workspace, or adapt a source write-up into a LinkedIn project, experience entry, summary, or post.
---

# Resume and LinkedIn

## When to Use

- Output **Resume**: writing, tailoring, or tightening a resume or its bullets.
- Output **LinkedIn**: adapting a source write-up to the requested LinkedIn format. Use the project and experience limits only for those fields.
- Not for cover letters, or for READMEs (`project-docs`).

## Shared Rules

1. Every metric, title, date, tool, and claim traces to the source. Metrics and units exactly as written there.
   - Never invent, estimate, round, or infer one.
   - A bullet that needs an undocumented metric is written without it, and the reply says so.
2. Before writing, list in-scope roles, projects, achievements, exact metrics, and technologies. Keep them all unless the user approves a cut.
3. Bullet shape: what was built and the problem, how (engineering, analysis, architecture), documented result, then impact.
   - Lead with a specific verb. Use each opener at most twice per document.
   - Examples include `Architected`, `Engineered`, `Implemented`, `Migrated`, `Trained`, `Benchmarked`, `Deployed`, `Quantised`, `Orchestrated`, `Consolidated`, and `Automated`.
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
   - Use Experience and Projects to show depth.
   - Use formal curriculum titles from `Education/` for Coursework.
   - Keep only keywords missing elsewhere in Technical Skills. Put job description matches first.
   - ATS-parseable: standard headings (`Education \& Certifications`, `Experience`, `Projects \& Research`, `Technical Skills`), `Month Year -- Month Year` dates, single column.
   - Escape `\%`, `\&`, `\_`, `\$`, `\#`, official tool spellings.
3. For layout-affecting changes, fit to one page.
   - Batch wording edits before compiling.
     - Cut fillers and articles. Shorten phrases, such as `using` to `with`.
     - Merge related bullets within a role and trim bullets with short overflow lines.
     - Move secondary tools to Technical Skills and merge its categories.
   - If it still does not fit, stop and ask what to cut, listing candidates.
4. Compile with `pdflatex` if available.
   - Run `pdflatex -interaction=nonstopmode -output-directory .agent-local/tmp/resume-build Resume.tex` in the workspace.
   - Read `Output written on ... (N page` in the log.
   - Inspect page count, extracted text and layout before removing disposable build files. Preserve requested PDFs and verification evidence.

### LinkedIn

1. Get the source, asking if none is given.
   - Read the README and relevant primary evidence for outcomes, methods, and limits. Stop when the requested claims are supported.
2. Never copy resume bullets.
   - Open with one plain sentence on the problem and who it serves.
   - Write three to six `•` bullets that pair achievements with the method, architecture, or key tools.
   - Include exact evidence such as metrics with units and test set, papers with venue and status, or adoption and feedback.
   - Cover every major piece of work in the source.
   - Do not simplify away technical detail or metrics: engineers read LinkedIn too.
   - A bullet may carry several related items.
3. Count characters including spaces.
   - Apply 500 characters for a project or 1,000 for an experience entry.
   - For other formats, use the requested or verified field limit when applicable.
   - Over the limit: compress, never drop a listed item.
   - Cut filler and adjectives, then shorten phrases and merge related bullets.
   - Fold technologies into the clauses they serve.
   - Finally, use `&`, `~`, `→`, `+`, and common abbreviations.
   - Count the final text after each batch of edits.
4. Reply with only the description in one code block.
   - Add one short line only for a contradiction, an omitted unsupported claim, or an item that did not fit.

## Resume and LinkedIn Tools

- **Source and scope.** Use `rg` for textual records and `pdftotext -layout` for text-based transcripts, certificates, or papers.
- Confirm exact figures, units, and dates on the source page when extraction shifts columns or text.
- Match requirements to documented evidence manually. [ripgrep](https://github.com/BurntSushi/ripgrep), [pdftotext](https://manpages.debian.org/bookworm/poppler-utils/pdftotext.1.en.html).
- **Resume.** Use `git diff -- Resume.tex` to inspect the editable macro arguments.
- Compile with the existing command, confirm the page count with `pdfinfo`, and inspect `pdftotext` output for reading order and missing text.
- Compare metrics and claims to their sources, and inspect the rendered page for fit. [Git diff](https://git-scm.com/docs/git-diff), [pdfinfo](https://manpages.debian.org/bookworm/poppler-utils/pdfinfo.1.en.html), [pdftotext](https://manpages.debian.org/bookworm/poppler-utils/pdftotext.1.en.html).
- **LinkedIn.** Use Python `len()` on the exact description to count Unicode code points, including bullet markers, spaces, and line breaks.
- Check the destination field's own counter when available.
- Review omissions and emphasis against the evidence list. [Python built-in functions](https://docs.python.org/3/library/functions.html#len).

## Verification

- [ ] Every claim and metric traces to the source, and every listed item appears or the user agreed to cut it.
- [ ] Resume: only the target `.tex` changed, content only.
  - One page verified by compiling, or reported unverified with the sections that grew.
  - Projects only from `Projects/Present/`.
  - Verb limit, one `\textbf{...}` per bullet, escaping, headings, and single column intact.
- [ ] LinkedIn: trace claims to sources and check the final count against the applicable field limit.
  - Use one opening sentence and three to six `•` bullets.
  - Lead with outcomes. Avoid repeating resume bullets or listing technologies.
- [ ] For a resume, report claims left without metrics, unsupported job description keywords, and issues outside the editable content.
  - For LinkedIn, follow the delivery rule in its workflow.
