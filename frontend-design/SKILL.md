---
name: frontend-design
description: Builds distinctive, minimal, intuitive, fully responsive frontend UI and UX by studying several real reference products first and designing to beat them, with a planned visual hierarchy, polished copy, custom accessible components, light and dark modes, and a screenshot review loop that never ships a first draft or a generic look. Use when the user asks to build, redesign, restyle, polish, or simplify any user-facing website, web app, page, component, dashboard, landing page, game, or design system, fix its visual hierarchy, navigation clarity, or UI copy, or update its screenshots.
---

# Frontend Design

## Overview

Generic AI frontends come from designing without references, flat hierarchy, and shipping the first draft. This skill grounds every design in real products from its domain, plans what the eye sees first, and reviews screenshots until nothing fails. Usability beats novelty, and every element must earn its place.

## When to Use

- Any new or changed user-facing UI. Full run (every step) for new UI, redesign, restyle, or polish, and whenever the skill is invoked by name. On an existing UI the design is evidence, not a constraint (step 1 audits it).
- Only a narrow request inside a sound UI (one button, field, or string) may skip steps 2 and 3 and follow the existing design system. It still runs steps 6 and 7.
- A change to a screen with saved screenshots re-captures them (step 8), however small the change.
- Not for backend-only work or whole-repo restructuring (`production-architecture`).

## Process

1. **Brief.** Subject, user, primary task, screens, constraints, success criteria. Infer and state any that are vague. Read `DESIGN.md` and the existing design system, component library, tokens, and patterns. On a full run, screenshot the current UI and list every failure against Quality Priorities and Generic Tells, hierarchy included. Reuse only what passes and redesign the rest.
2. **References.** Find 3 to 5 real, current references with `internet-research`: the leading products in the domain, strong direct competitors, and one adjacent product known for excellent UX. Prefer shipping products over concept shots (Dribbble and award galleries never alone). Open each one (with a browser tool when available) and record what it does best (layout, hierarchy, a control, density, onboarding, empty states), what it does poorly, and one idea worth taking. Also find maintained component libraries or templates for the stack.
3. **Plan** before coding, in the reply or `DESIGN.md`:
   - Direction: one sentence on the look and feel, drawn from the subject's world (materials, vernacular, users), naming which reference ideas it combines and how it beats each.
   - Tokens: 4 to 6 named colours with roles and light and dark values, a small type scale with one or two clearly distinct families, a spacing scale.
   - Layout: the first screen as an ASCII wireframe, responsive behaviour, and what is left out.
   - Hierarchy, per screen: rank every element as level 1 (what the user must see first, plus the primary action), level 2 (headings, key data, secondary actions), or level 3 (metadata, help, tertiary actions), each differing from the next in at least two of size, weight, contrast, position, and space. Name the wayfinding cues: active navigation item, a page title matching its navigation label, breadcrumbs or a back link below two levels.
   - Components: the primitives this UI needs, with states.
   - Signature: at most one memorable visual or interaction idea tied to the subject. Everything else stays disciplined.
4. **Critique the plan.** Revise anything that could fit an unrelated brief, appears in Generic Tells below, or gives two different levels the same treatment. If the brief names a visual direction, follow it exactly, even when it is one of those looks.
5. **Build** the plan in repo conventions, naming per `naming-conventions`. Before building any control, form, overlay, tooltip, or scrollable panel, read [references/custom-controls.md](references/custom-controls.md). Before writing any user-facing string, read [references/copy-and-review.md](references/copy-and-review.md) and follow its Copy rules. Workers build independent screens only when `subagent-delegation` shows it is cheaper, and the orchestrator keeps the plan, critique, and review.
6. **Copy pass** per the same reference. Check: every user-facing string in the diff is listed and passes.
7. **Review loop.** The first build is a draft. Never present it. Each round, screenshot every screen at 375px, 768px, and 1440px in light and dark modes (full-page allowed), run the reference's tests (blur, five-second, grayscale), and fix every failure. Stop only after a clean round, at least two rounds, then remove one element that does not earn its place.
8. **Save screenshots** per the reference: viewport-only `docs/screenshots/<screen>-<width>px-<theme>.png` from the tracked capture script. Check: six files per screen, each one viewport tall.
9. **Record** tokens, components, patterns, the references used, and decisions in `DESIGN.md` per the `project-docs` template. Run Verification.

## Quality Priorities

Check in this order. A higher item never trades away for a lower one.

1. Accessibility: 4.5:1 text contrast (3:1 large text and UI) in both themes, accessible names, visible focus, full keyboard reach, reduced-motion support, no meaning carried by colour alone.
2. Touch and interaction: 44px targets with 8px spacing, instant press feedback, no hover-only actions, loading and disabled states.
3. Layout: responsive from 320px to wide desktop and 200% zoom, no horizontal scroll, no clipped or overflowing text, reserved space for media (no layout shift).
4. Task flow: the first screen is the actual tool, app, or game unless a landing page was asked for. One primary action per view, fewest steps, progressive disclosure for advanced controls.
5. Hierarchy: one dominant element per view, at most two large. At most three text sizes plus one display size, each step at least 1.25 times the last, headings also heavier or higher contrast. Space inside a group is at most half the space between groups, and headings sit closer to their content than to the section above. Space before borders or backgrounds. One accent colour for the primary action and current location, red only for errors and destructive actions, secondary actions visibly quieter.
6. Content: real domain objects and labels, meaningful empty, error, and loading states, visible form labels (never placeholder-only) with errors beside the field.
7. Visual system: theme tokens only (no raw hex in components), one icon set, a type scale (body at least 16px on mobile, 14px minimum in dense tools, never sized by viewport width), line length under about 80 characters, every state styled.
8. Motion: 150 to 250ms eased transitions that clarify state or direct manipulation, one orchestrated moment at most.

## Generic Tells

Never use these by default, because they mark a frontend as AI-generated. Derive palette, layout, type, and motion from the subject and the references instead:

- Palettes: purple-blue gradients, warm cream with a serif and terracotta accent, near-black with acid green or neon, glassmorphism, glowing orbs and blobs.
- Layout: SaaS grids of identical rounded cards with the same soft shadow, nested cards, a card per section, oversized empty heroes, fake dashboards.
- Type and copy: a big hero number with a small label and gradient accent, one highlighted word in a headline, decorative eyebrow labels, all-caps labels everywhere, "powerful insights" copy, arrows appended to every button, lorem ipsum.
- Content: fake metrics, testimonials, logos, or social proof, repeated icon tiles, emoji as icons.
- Motion: fade-and-slide-up on every section, hover lift on every card.

## Examples

Bad plan: `Modern, clean dashboard with a dark theme, gradient accents, and cards for each metric.` (fits any product, no references, no task)

Good plan (illustrative):

```text
Brief: clinic receptionists rebook missed appointments, 40 to 80 a day, mostly on a desktop beside a phone.
References: Linear (keyboard-first list, instant filters), Calendly (clear slot picker), Superhuman (triage flow, one action per row), NHS app (plain-language states). Taking: Linear's list density and shortcuts, Calendly's slot grid, Superhuman's one-key triage. Avoiding: Calendly's multi-page flow, Linear's low-contrast metadata.
Direction: a calm clinical worklist, white and warm grey with one teal action colour, dense rows, nothing decorative.
First screen: missed-appointment queue (left, 60%), slot picker for the selected patient (right), "Rebook" as the single primary action.
Signature: pressing R on a row opens the next three free slots inline, so most rebookings take two keystrokes.
```

Bad and Good hierarchy: see [references/copy-and-review.md](references/copy-and-review.md).

## Common Rationalisations

| Rationalisation                            | Reality                                                 |
| ------------------------------------------ | ------------------------------------------------------- |
| "I know good design, skip references"      | Without references the output regresses to the average. |
| "Copy the best reference closely"          | Take ideas, not layouts or branding. Beat each one.     |
| "A native `<select>` is accessible enough" | It differs per browser and breaks the system.           |
| "Sample metrics make it feel complete"     | Fake data is the clearest AI tell and misleads users.   |
| "It looks right at desktop width"          | Most breakage is at 375px, tablet, and 200% zoom.       |
| "Dark mode can come later"                 | Retrofits mean hunting hard-coded colours. Token both.  |
| "The first build is good enough to show"   | First builds fail hierarchy and copy. Loop until clean. |
| "Consistent means styling it all alike"    | Consistency is per level. Sameness erases hierarchy.    |
| "It is an existing UI, so keep its design" | A full run fixes what fails. Keeping it keeps flaws.    |
| "A full-page capture shows everything"     | Users see one viewport. Full-page is for review only.   |

## Red Flags

- No references named for a full run, or references that were never opened.
- A full run that keeps an existing UI's hierarchy, tokens, or layout with no audit showing they pass.
- `alert(`, `<select`, `title=`, or native picker types in the diff.
- Raw hex, `rgb(`, or named colours outside the theme tokens.
- A saved screenshot older than its screen's last change or taller than its viewport, or a missing width or theme.
- UI copy in lowercase, Title Case, or all caps, or with exclamation marks.
- Sections or buttons that look alike regardless of importance, more than one filled primary button in a view, or no active navigation state.
- Presenting a UI without reading its screenshots, after one round, or without a blur test.

## Verification

- [ ] Full runs: 3 to 5 opened references recorded per step 2, the plan saying how it beats each, and every step 1 audit failure fixed.
- [ ] Plan ranks each screen into three distinct levels and names its wayfinding cues.
- [ ] Review loop ran at least two rounds, the last clean on every screen. Without browser tools, the visual result is reported unverified.
- [ ] Step 8 screenshots match the current UI, with none left for removed screens.
- [ ] Copy pass listed every user-facing string, each passing.
- [ ] Quality Priorities checked in order, and the diff searched for the native UI patterns in [references/custom-controls.md](references/custom-controls.md).
- [ ] No Generic Tells the brief did not ask for, nothing placeholder or fake, and one element removed after review.
- [ ] `DESIGN.md` matches the code. Console, build, lint, and tests pass where available, and anything unverified is stated.
