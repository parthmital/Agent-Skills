---
name: frontend-design
description: Designs and redesigns distinctive, minimal, consistent, accessible, responsive UI from a full critique of the current screens and real reference products, then reviews screenshots until nothing fails. Use when the user asks to build, redesign, restyle, polish, simplify, or critique a website, web app, page, component, dashboard, landing page, game, or design system, or its hierarchy, navigation, CSS consistency, UI copy, or screenshots.
---

# Frontend Design

## Overview

Poor AI frontends come from designing without references, shipping the first draft, and redesigning only part of a product, so it looks like several developers disagreed. This skill critiques first, designs one system from real products, applies it to every screen, and reviews screenshots until nothing fails. Usability beats novelty, and every element must earn its place.

## When to Use

- Any new or changed user-facing UI. Full run (every step) for new UI, redesign, restyle, or polish, and whenever the skill is invoked by name. On an existing UI the design is evidence, not a constraint.
- Only a narrow request inside a sound UI (one button, field, or string) may skip steps 2 to 4 and follow the existing design system. It still runs steps 6 to 8.
- Not for backend-only work or whole-repo restructuring (`production-architecture`).

## Process

### Critique and Research

1. **Brief.** Subject, user, primary task, screens, constraints, success criteria. Infer and state any that are vague. Read `DESIGN.md` and the existing components and tokens.
2. **Critique the current UI**, before any design idea, as an end user trying to finish the primary task and then as a senior designer. If this conversation built the UI, do it in a fresh context (`AGENTS.md`, Critique First). Save it to `.agent-local/output/<task>/critique.md`:
   - Run [scripts/collect-page-facts.js](scripts/collect-page-facts.js) in every screen and state, and save the results. It returns the strings, controls, repeated actions, overflow, clipped elements, and small tap targets.
   - Screenshot every screen, and list each failure against [references/quality-bar.md](references/quality-bar.md) with its screen and severity.
   - Action inventory, built from those facts: a table of every action and destination with every control that triggers it. More than one visible control for one action on a screen is a defect.
   - CSS inventory from the tool in [references/css-consistency.md](references/css-consistency.md), never counted by reading files.

   Check: every screen and route appears in the critique, and each issue has an ID to close later.

3. **References.** Find 3 to 5 real, current references with `internet-research`: leading products in the domain, direct competitors, and one adjacent product known for excellent UX. Prefer shipping products over concept shots. Open each one and record what it does best, what it does poorly, and one idea worth taking. Also find maintained component libraries for the stack.

### Plan

4. **Plan** before coding, in the reply or `DESIGN.md`:
   - Direction: one sentence drawn from the subject's world, naming the reference ideas it combines and how it beats each.
   - Tokens: the full, small set within the budgets in [references/css-consistency.md](references/css-consistency.md), with light and dark values.
   - Layout: the first screen as an ASCII wireframe, responsive behaviour, and what is left out.
   - Hierarchy, per screen: rank every element as level 1 (seen first, plus the primary action), level 2 (headings, key data, secondary actions), or level 3 (metadata, help, tertiary actions), each differing from the next in at least two of size, weight, contrast, position, and space.
   - Navigation: one home per action and one route per destination. Name the cues: active navigation item, a page title matching its label, a back link below two levels.
   - Components: the primitives this UI needs, with states, and which old components each replaces.
   - Signature: at most one memorable idea tied to the subject.
   - Coverage: every screen, dialog, email, and state the system will be applied to.

   Then revise anything that could fit an unrelated brief, appears in Generic Tells, or leaves a critique item open. A visual direction named in the brief is followed exactly.

### Build

5. **Build** the tokens, then the components, then every screen in the coverage list. Read [references/custom-controls.md](references/custom-controls.md) before building any control, form, overlay, or scrollable panel. Delete each old style, token, and component as its last use goes. Check: no file uses a superseded token, class, or component, and the stylelint budget passes.
6. **Copy pass** per [references/copy-and-review.md](references/copy-and-review.md), read before writing any string. All user-facing text is Title Case. Check: [scripts/check_title_case.py](scripts/check_title_case.py) passes on the strings collected from every rendered screen.

### Review

7. **Review loop.** The first build is a draft. Never present it. Each round, screenshot every screen at 375px, 768px, and 1440px in light and dark modes, run the tests in [references/copy-and-review.md](references/copy-and-review.md), view all screens side by side as one product, and fix every failure. Stop only after a clean round, at least two rounds, then remove one element that does not earn its place.
8. **Save screenshots** per the same reference: viewport-only `docs/screenshots/<screen>-<width>px-<theme>.png` from the tracked capture script, also after any later change to a saved screen. Check: six files per screen.
9. **Record** tokens, components, patterns, references, and decisions in `DESIGN.md` per the `project-docs` template, close every critique item, and run Verification. New or changed flows get end-to-end tests (`production-architecture`).

After changing this skill, run the prompts in [evals/evals.json](evals/evals.json) (`skill-improvement`, step 7).

## Examples

Bad plan: `Modern, clean dashboard with a dark theme, gradient accents, and cards for each metric.` (fits any product, no references, no task)

Good plan (illustrative):

```text
Brief: clinic receptionists rebook missed appointments, 40 to 80 a day, mostly on a desktop beside a phone.
Critique: 31 issues. C-04: "Patients" opens from the sidebar, a header button, and a dashboard card. C-11: 47 colours, 19 font sizes, 6 button styles.
References: Linear (keyboard-first list), Calendly (clear slot picker), Superhuman (one-key triage). Avoiding: Calendly's multi-page flow, Linear's low-contrast metadata.
Direction: a calm clinical worklist, white and warm grey with one teal action colour, dense rows, nothing decorative.
First screen: missed-appointment queue (left, 60%), slot picker for the selected patient (right), "Rebook" as the single primary action.
Navigation: "Patients" lives only in the sidebar. Header button and card removed (closes C-04).
Signature: pressing R on a row opens the next three free slots inline.
Coverage: all 14 routes, 5 dialogs, and 2 emails. Old theme.css and Button2 deleted in the last phase.
```

## Common Rationalisations

| Rationalisation                              | Reality                                                  |
| -------------------------------------------- | -------------------------------------------------------- |
| "I can see what is wrong, skip the critique" | Unlisted problems survive the redesign. List them first. |
| "The main screens are done"                  | A half-applied redesign looks worse than the old one.    |
| "A second button makes it easier to find"    | Duplicates split attention. Fix the first one's place.   |
| "This screen needs its own shade"            | One exception becomes forty. Use or change a token.      |
| "I know good design, skip references"        | Without references the output regresses to the average.  |
| "It is an existing UI, so keep its design"   | A full run fixes what fails. Keeping it keeps flaws.     |
| "The first build is good enough to show"     | First builds fail hierarchy and copy. Loop until clean.  |

## Red Flags

- Design or code started with no critique list, or critique items with no closing note.
- Old and new styles, tokens, or components in the same product.
- Several visible controls for one action or destination on a screen.
- Raw colours, sizes, or spacing outside the tokens, or a budget raised to make the lint pass.
- `alert(`, `<select`, `title=`, or native picker types in the diff.
- UI copy in sentence case, lowercase, or all caps, or with exclamation marks.
- More than one filled primary button in a view, or no active navigation state.
- Presenting a UI without reading its screenshots, or after one round.

## Verification

- [ ] Critique saved before design work, covering every screen, and every item closed with evidence or a reason.
- [ ] 3 to 5 opened references recorded, the plan saying how it beats each.
- [ ] Every screen in the coverage list migrated, and a search for old tokens, classes, and components finds nothing.
- [ ] `collect-page-facts.js` run again on the result: no overflow, clipping, or small targets left without a reason, and one visible control per action on each screen.
- [ ] Wallace CSS counts before and after reported, and the stylelint budget passes in the check command.
- [ ] `check_title_case.py` passes on the collected strings, each exception named.
- [ ] Review loop ran at least two rounds, the last clean on every screen. Without browser tools, the visual result is reported unverified.
- [ ] Saved screenshots match the current UI, with none left for removed screens.
- [ ] Diff searched for the native UI patterns in [references/custom-controls.md](references/custom-controls.md), and nothing placeholder or fake remains.
- [ ] `DESIGN.md` matches the code. Console, build, lint, and tests pass where available.
