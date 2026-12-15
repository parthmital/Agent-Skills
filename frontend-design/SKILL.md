---
name: frontend-design
description: Builds distinctive, focused, keyboard-first, responsive UI and UX by auditing existing UIs exhaustively with deterministic tools (Project Wallace, axe-core), studying real references, enforcing Title Case copy, consistent icons, descriptive shortcut tooltips, smooth transitions, light and dark modes, and screenshot loops. Use when building, redesigning, restyling, polishing, auditing, or simplifying any user-facing website, app, page, component, dashboard, landing page, game, or design system, fixing hierarchy, navigation, keyboard support, tooltips, or UI copy, or updating screenshots.
---

# Frontend Design

## Overview

Generic AI frontends fail from ungrounded layouts, flat hierarchy, plain-text walls, missing keyboard and tooltip affordances, CSS variable sprawl, and shipping first drafts. This skill pairs deterministic CSS and accessibility tools with reference study, exhaustive end-user and senior-designer critiques before large edits, and iterative screenshot review.

## When to Use

- Any new or changed user-facing UI.
- Full run (all steps) for new UIs, any **large edit** (redesign, restyle, polish, multi-screen/component rework, layout or nav overhaul), and whenever invoked by name.
- Existing UI design is evidence to critique exhaustively, never a baseline to keep blindly.
- Only an isolated tweak inside an already sound UI (one button, field, or string) may skip steps 2 to 4 and follow existing tokens, still running steps 6 to 8.
- Changes to screens with saved screenshots re-capture them in step 8.
- Not for backend-only work or repo restructuring (`production-architecture`).

## Process

1. **Brief and Exhaustive Critique.**
   - Define subject, users, primary task, screens, constraints, and success criteria. Read `DESIGN.md`, tokens, styles, and components.
   - Before any large edit or full run on an existing UI, run deterministic tools first:
     - Project Wallace (`npx wallace <css> --json` or `@projectwallace/css-analyzer`) to list all CSS properties, custom properties/variables, unique colours, font sizes, font families, and specificity.
     - `stylelint`, `axe-core` / `@axe-core/playwright`, and screenshots at 375px, 768px, and 1440px in light and dark modes.
   - Write an **exhaustive critique** across every screen, tab, state, and control from two viewpoints before editing:
     - **End-user:** unclear actions, missing labels/descriptions, unlabelled icons, missing tooltips or keyboard shortcuts, keyboard dead ends, error-prone flows, clutter.
     - **Senior-designer:** flat hierarchy, CSS variable bloat, contrast gaps, inconsistent icons, missing transitions, layout shift, overflow, Quality Priorities failures, Generic Tells.
   - Reuse only what passes and redesign everything that fails.
2. **References.**
   - Find 3 to 5 real shipping products with `internet-research` (domain leaders, direct competitors, one UX-leading adjacent product), never concept galleries alone.
   - Open each and note strengths, flaws, one idea to beat, plus stack component, icon, and accessible-primitive libraries.
3. **Plan** before coding, in the reply or `DESIGN.md`:
   - **Direction:** one domain-rooted sentence naming combined reference ideas and how this beats each.
   - **Lean tokens:** fewest possible CSS variables (4 to 6 named colours with light/dark values, 1 or 2 type families, compact spacing/radius/motion scale).
   - **Icons and layout:** one cohesive vector icon set across controls, first-screen wireframe, responsive rules, active nav state, matching page titles, and breadcrumbs below two levels.
   - **Hierarchy per screen:** Level 1 (dominant focus and single primary action), Level 2 (headings, key data, secondary actions), Level 3 (metadata, help, tertiary actions), differing by at least two of size, weight, contrast, position, and space.
   - **Keyboard, tooltips, motion, and signature:** tab order, composite-widget arrows, conflict-free shortcuts (`aria-keyshortcuts`), hover/focus tooltips (Title Case name, action description, shortcut), transition timings, and at most one signature idea.
4. **Critique the Plan:** reject generic patterns, flat levels, variable bloat, missing icons/transitions, or incomplete keyboard/tooltip plans. Honour explicit brief directions.
5. **Build** per `naming-conventions`, driven by steps 1 and 3:
   - Read [references/custom-controls.md](references/custom-controls.md) for controls, keyboard nav, tooltips, icons, and transitions.
   - Read [references/copy-and-review.md](references/copy-and-review.md) before writing user-facing copy.
   - Delegate independent screens only when `subagent-delegation` shows it is cheaper, keeping planning, critique, and review inline.
6. **Copy Pass** per [references/copy-and-review.md](references/copy-and-review.md): list every user-facing string in the diff and verify **Title Case** and wording rules.
7. **Deterministic Audit and Review Loop:** treat the first build as a draft. Each round run Project Wallace (`wallace`), `stylelint`, `axe-core`, keyboard/tooltip walkthroughs, and 375px/768px/1440px light/dark screenshots (blur, five-second, grayscale tests). Repeat until a clean round (at least two rounds), then remove one unneeded element.
8. **Save Screenshots** per [references/copy-and-review.md](references/copy-and-review.md): viewport-only `docs/screenshots/<screen>-<width>px-<theme>.png` via a tracked script (six per screen).
9. **Record** tokens, icon set, shortcuts, patterns, references, and decisions in `DESIGN.md` per `project-docs`, then run Verification.

## Quality Priorities

Check in order, as higher items never trade for lower ones:

1. **Accessibility and Full Keyboard Navigation:** 4.5:1 text contrast (3:1 large/UI) in both themes, unobscured `:focus-visible` rings, complete `Tab`/arrow/`Enter`/`Space`/`Escape` support, modal focus traps/restoration, skip links, `aria-keyshortcuts`, and `prefers-reduced-motion`.
2. **Tooltips, Labels, and Touch:** 44px targets with 8px spacing, instant press feedback, no hover-only actions, and custom hover/focus tooltips (`role="tooltip"`, `aria-describedby`, never `title=`) showing Title Case name, action description, and shortcut (WCAG 1.4.13). Pair icons with visible labels where space allows.
3. **Layout:** responsive 320px to desktop and 200% zoom, zero horizontal scroll, clipped text, or layout shift.
4. **Task Flow:** open directly on the real app/tool/game (unless landing page asked), one primary action per view, fewest steps, progressive disclosure.
5. **Hierarchy:** one dominant Level 1 element (at most two large), up to three text sizes plus one display size (1.25x+ ratio), tight inner spacing, space before borders, one accent colour, red for errors/destructive actions.
6. **Icons and Title Case Content:** one consistent vector icon set across nav, buttons, tabs, menus, inputs, badges, empty states, and alerts. All user-facing text in **Title Case**, meaningful empty/error/loading states, visible labels with inline errors.
7. **Lean Visual System:** theme tokens only (no raw hex), fewest CSS variables verified by Project Wallace, 16px+ mobile body (14px+ dense tools), ~80-char line cap, all states styled.
8. **Smooth Motion:** every interactive control and state change uses 150 to 250ms eased transitions, animating `transform` and `opacity` without layout thrash.

## Generic Tells

Derive palette, layout, type, icons, and motion from references, never these defaults:

- Purple-blue gradients, cream/serif/terracotta, dark/neon-green, glassmorphism, glowing orbs.
- Uniform SaaS card grids, nested cards, oversized empty heroes, fake dashboards or metrics.
- Gradient hero numbers, highlighted headline words, decorative eyebrows, all-caps or sentence-case UI copy, button arrows, lorem ipsum.
- Repeated icon tiles, emoji as icons, text-only interfaces lacking consistent icons.
- Section-wide fade-slide-ups, card hover-lifts, abrupt un-transitioned state snaps.

## Examples

Bad plan: `Modern, clean dashboard with dark theme, gradient accents, and metric cards.` (generic, no critique, references, hierarchy, or keyboard plan)

Good plan (illustrative):

```text
Critique: 14 unlabelled icon buttons cause errors, 42 redundant CSS colour variables in wallace output, flat card grid, no shortcuts, abrupt tab snaps.
References: Linear (shortcuts, density), Calendly (slot picker), Superhuman (triage flow), NHS App (clear states).
Direction: Calm clinical worklist in white and warm grey, one teal action token, Lucide icons with labels, 180ms transitions.
Hierarchy: Level 1 "Missed Appointments (23)" + "Rebook"; Level 2 patient rows + "Call Patient"; Level 3 metadata + "Archive".
Tooltips: Custom hover/focus tooltips with Title Case name, description, and shortcut (e.g. "Rebook Appointment: Open Next Three Free Slots [R]").
```

## Common Rationalisations

| Rationalisation                      | Reality                                                                     |
| ------------------------------------ | --------------------------------------------------------------------------- |
| "Skip references and critique"       | Without both, UIs regress to generic templates and rework.                  |
| "Inspect CSS variables manually"     | Project Wallace audits CSS variables and values deterministically for free. |
| "Icons alone look cleaner"           | Unlabelled icons cause errors. Pair labels and descriptive tooltips.        |
| "Mouse hover tooltips are enough"    | Keyboard users need focus-triggered, Escape-dismissible tooltips too.       |
| "Sentence case reads more naturally" | This skill mandates Title Case for all user-facing text.                    |
| "Transitions are optional polish"    | Smooth transitions clarify state changes on every interaction.              |
| "First build is good enough"         | First builds fail hierarchy, copy, and edge states. Loop until clean.       |

## Red Flags

- Starting a large edit without an exhaustive end-user and senior-designer critique first.
- Skipping deterministic tools (`wallace`, `stylelint`, `axe-core`, browser checks) to audit CSS or a11y by hand.
- Any user-facing UI string in sentence case, lowercase, all caps, or with exclamation marks.
- Unreachable keyboard controls, missing `:focus-visible`, or missing tooltips with name, description, and shortcut.
- Emoji as icons, mixed icon packs, text-heavy UI lacking icons, or abrupt state changes without transitions.
- `alert(`, `<select`, `title=`, or raw hex outside tokens, or shipping before two clean multi-viewport review rounds.

## Verification

- [ ] Large edits and full runs: exhaustive end-user and senior-designer critique recorded first, plus 3 to 5 opened references.
- [ ] Deterministic audit: Project Wallace confirms lean CSS variables/tokens, and `stylelint` plus `axe-core` pass.
- [ ] Copy pass: every user-facing string listed and verified in **Title Case**.
- [ ] Keyboard and tooltips: full keyboard navigation, unobscured focus, shortcuts, and hover/focus tooltips showing Title Case name, description, and shortcut.
- [ ] Icons and motion: one consistent icon set across controls, and smooth transitions everywhere respecting `prefers-reduced-motion`.
- [ ] Review loop ran at least two rounds (blur, five-second, grayscale), one element removed, and step 8 screenshots saved.
- [ ] `DESIGN.md` matches code, Quality Priorities pass, and build, lint, console, and E2E tests pass.
