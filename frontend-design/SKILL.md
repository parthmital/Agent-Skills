---
name: frontend-design
description: Designs and verifies user-facing interfaces on supported platforms. Use when planning UI technology, matching a reference, recreating a frontend, or building or changing screens, components, visual style, copy, navigation, accessibility, motion or screenshots.
---

# Frontend Design

## Process

1. Define the user task, affected screens and states, supported viewports, input methods, and themes.
   - For a required match, apply [reference matching](#reference-matching) before choosing a framework or changing shared components.
   - Use the brief and existing product constraints.
   - Keep a desktop-only app desktop-only.
2. Review existing design evidence. Inspect affected flows and shared components. Use [the review tools](#review) when they answer a gap in the evidence.
3. For changes to visual direction or interaction design, start with the named product, brand, or audience context.
   - Reuse relevant findings and use comparable products for unresolved interaction patterns.
   - For a game launcher, draw visual cues from the game and use other launchers to study install or update flows.
4. Build the smallest design change that meets the scope.
   - Establish one clear primary action and hierarchy. Use existing tokens and components where they fit. Add a token only for a recurring role.
   - If the project uses Storybook, inspect or exercise the affected component states with stories and interaction tests. [Storybook interaction tests](https://storybook.js.org/docs/writing-tests/interaction-testing).
   - Follow [Controls, Keyboard Navigation, Tooltips, and Motion](#controls-keyboard-navigation-tooltips-and-motion) for affected controls, accessibility, keyboard behaviour, tooltips, icons, and motion.
   - Follow [Copy Rules, Hierarchy, and Review Loop](#copy-rules-hierarchy-and-review-loop) for changed copy, review, and screenshots.
5. Exercise the changed user task on representative supported configurations.
   - Include affected empty, loading, error, and success states.
   - For interactive controls, verify keyboard operation and focus in the running UI.
   - Fix observed defects and recheck affected states and shared behaviours.
6. Update existing design docs or screenshots when the change makes them stale. Create new artefacts only when the deliverable needs them.

## Reference Matching

- Identify the authoritative version and required screens, states and configurations. Preserve reference copy, layout, assets and interactions wherever they override design defaults.
- Capture the original or use supplied baselines. Control viewport, scale, fonts, theme, data and animation timing. Resolve missing references before dependent work.
- Test the hardest representative screen and interaction in the proposed renderer on each materially different target. Use real controls and assets.
- Compare native or browser captures against the reference. For pixel-perfect work require identical dimensions and zero differing decoded pixels unless explicitly agreed otherwise.
- Keep references, actual captures and diffs. Investigate mismatches without masking regions, increasing tolerances or replacing the original baseline.
- Verify behaviour separately. Repeat across the required scope before claiming parity. Report untested cases.

## Design Criteria

- Make primary actions, secondary controls, and metadata visually distinct. Use spacing, size, weight, and contrast to establish hierarchy.
- Use the established icon set and accessible names. Keep visible labels when space permits.
- Check keyboard access, focus order and restoration, contrast, and reduced motion on affected controls.
- Use descriptive actions and useful empty and error states. Apply the copy rules linked from step 4.
- Derive palette, typography, imagery, and motion from the subject and product constraints. Avoid filler and decorative patterns without a purpose.

## Copy Rules, Hierarchy, and Review Loop

- Apply to affected copy, screens, and saved captures.

### Copy Rules

- Follow the project's copy convention. For a new UI without one, use Title Case for UI labels and follow these rules.
- **Title Case rules:**
  - Capitalise the first and last words and any word after a colon.
  - Capitalise nouns, verbs, adjectives, adverbs, pronouns and subordinating conjunctions. Use the exceptions below for minor words.
  - Except in those positions, keep these words lowercase.
    - Articles such as `a`, `an`, and `the`.
    - Coordinating conjunctions such as `and`, `but`, `or`, `nor`, `for`, `yet`, and `so`.
    - Short prepositions such as `at`, `by`, `for`, `from`, `in`, `into`, `of`, `on`, `onto`, `per`, `to`, `via`, `vs`, and `with`.
  - Proper nouns, product names, and acronyms keep their official form (`GitHub`, `JavaScript`, `PDF`, `iOS`, `npm`).
  - Write true Title Case in source copy rather than using CSS `text-transform: capitalize`, which mis-cases minor words and acronyms.
  - Never use sentence case, all-lowercase, or all-caps (`text-transform` included).
- **Punctuation:**
  - Messages and helper text are full sentences ending in a full stop.
  - Labels, buttons, headings, and tabs have no trailing full stop.
  - Use typographic apostrophes and quotes (’ “ ”) and a real ellipsis (…).
  - End a label with … only when it opens another step.
- **Wording:**
  - Name controls by action and object (`Save Changes`, `Delete Project`, never `Submit`, `OK`, or `Click Here`).
  - Keep one term per concept across the app.
  - Errors explain what failed and how to fix it. Empty states explain what appears there and offer the next action.
  - Never include meta-commentary about the UI's own design.
- **Polish:**
  - No exclamation marks, slang, emoji, filler (`Simply`, `Just`, `Please Note`), raw code identifiers (`user_id`, `null`, `ERR_500`), or `Untitled` placeholders.
  - Format numbers, dates, and units for the active locale.

- **Bad**: `Oops!! Something went wrong :(`, `save Changes`, `ADD NEW USER`, `Email address is required.`, `Submit`, `user_email is required`

- Good copy (illustrative):

```text
Could Not Save Changes. Check Your Connection, Then Select Save Changes Again.
Save Changes
Add User
Email Address Is Required.
Export Report as PDF…
```

### Copy Pass

- Review changed visible and assistive strings against the copy rules. Keep a separate inventory only if the audit requires it.
- Use configured Vale rules for enforceable terminology and Playwright role or accessible-name assertions for changed controls.
- Review hierarchy, wording, and fit in context. [Vale](https://vale.sh/docs/), [Playwright accessibility testing](https://playwright.dev/docs/accessibility-testing).

### Review

- Select supported viewport, theme, and input cases that can expose a defect. Reuse matching evidence.
- Inspect computed styles and accessibility properties in Chrome DevTools. [DevTools](https://developer.chrome.com/docs/devtools/).
- Use Project Wallace for CSS inventory. [Project Wallace](https://www.projectwallace.com/).
- Run Stylelint for configured CSS rules. [Stylelint rules](https://stylelint.io/user-guide/rules/selector-class-pattern/).
- Use axe with Playwright for automated accessibility checks and Playwright input and emulation for keyboard flows, viewports, and themes.
- Confirm focus order, restoration, and behaviour directly. [Accessibility testing](https://playwright.dev/docs/accessibility-testing), [Playwright configuration](https://playwright.dev/docs/test-use-options).
- Check focus, tooltips, contrast, hierarchy, overflow, and motion as applicable. Use blur, grayscale, or a five-second review when judging visual hierarchy.
- Stop on a clean pass. Recheck only invalidated cases.

### Saving Screenshots

- When needed, replace stale captures or add requested ones in the existing docs screenshot folder.
- Reuse the existing capture script. Create one only when captures need to be repeated.
- For browser regressions, use Playwright screenshot assertions with the same browser, OS, fonts, and fixture data as the baseline.
- Review intentional visual changes before accepting a new baseline. [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots).
- Capture representative supported viewport and theme combinations. Use viewport-only images unless the deliverable requires a full page.
- Wait for fonts and data before capture. Confirm image paths, viewport dimensions, and appearance.

## Controls, Keyboard Navigation, Tooltips, and Motion

- Keep working native controls by default. Use custom controls when the task needs behaviour or presentation native controls cannot provide.
- Reuse the project's accessible components. Preserve native text entry, autofill, form semantics, and OS permission or file dialogs.
- Use one design system within the supported browsers and devices. Change shared controls only when the requested work affects them.

### Keyboard Navigation and Shortcuts

- Every interactive element is reachable in logical order with `Tab` / `Shift+Tab` and activated with `Enter` or `Space`.
- Composite widgets (tabs, menus, listboxes, toolbars, grids, radio groups, trees) support arrow keys, `Home`/`End`, and roving `tabindex` or `aria-activedescendant`.
- Overlays, menus, drawers, and tooltips close on `Escape`. Modals trap focus while open and restore focus to their trigger on close.
- For affected page shells, provide a skip-to-main-content link. Keep focused elements unobscured by sticky headers, footers, or banners (`scroll-padding` per WCAG 2.4.11).
- Add `aria-keyshortcuts` to existing or requested shortcuts.
- Preserve browser, OS, and screen-reader shortcuts.
- Disable a shortcut when its control is disabled.
- Make shortcuts discoverable in a modal or legend.

### Hover and Focus Tooltips

- Give icon-only controls accessible names. When a tooltip adds information, show it on hover and keyboard focus (`role="tooltip"`, linked via `aria-describedby`).
- Follow the project's copy style. Include the relevant items:
  - Clear **Name / Label** (what the control is)
  - Concise **Description** (what activating it changes or triggers, preventing accidental errors)
  - **Keyboard Shortcut** badge when bound (for example `R` or `Ctrl+S`)
- Follow WCAG 2.2 SC 1.4.13 for tooltip behaviour.
  - Dismiss with `Escape` without moving the pointer or focus.
  - Keep the tooltip open on hover until dismissal, blur, or pointer exit.
- Use an arrow near adjacent controls.
- Keep the control and related inputs visible.
- Icons alone are rarely enough: show visible labels beside icons wherever space allows, and never hide essential form requirements solely inside a tooltip.

### Icons and Smooth Transitions

- Use one cohesive vector icon set across the entire app (matching stroke weight, corner radius, and optical size).
- Never mix icon packs or use emoji as icons.
- Use existing motion tokens. Add a transition when it clarifies a state change.
- Animate GPU-composited `transform` and `opacity` rather than layout properties (`top`, `left`, `width`, `height`), and honour `@media (prefers-reduced-motion: reduce)`.

## Verification

- [ ] For required matches, report the reference, tested configurations, pixel differences where applicable and interaction results.
- [ ] Record the changed journey, states, and supported configurations exercised. Cite matching test results or capture direct observations.
- [ ] Record any accessibility, keyboard, or copy checks that remain open.
- [ ] Screenshots and design notes updated where needed.
