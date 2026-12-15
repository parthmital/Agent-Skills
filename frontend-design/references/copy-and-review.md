# Copy Rules, Hierarchy, and Review Loop

- Apply to affected copy, screens, and saved captures.

## Copy Rules

- Follow the project's copy convention. For a new UI without one, use Title Case for UI labels and follow these rules.
- **Title Case rules:**
  - Capitalise the first and last words and any word after a colon.
  - Capitalise nouns, verbs, adjectives, adverbs, pronouns, subordinating conjunctions, and words of four or more letters.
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

## Copy Pass

- Review changed visible and assistive strings against the copy rules. Keep a separate inventory only if the audit requires it.
- Use configured Vale rules for enforceable terminology and Playwright role or accessible-name assertions for changed controls.
- Review hierarchy, wording, and fit in context. [Vale](https://vale.sh/docs/), [Playwright accessibility testing](https://playwright.dev/docs/accessibility-testing).

## Review

- Select supported viewport, theme, and input cases that can expose a defect. Reuse matching evidence.
- Inspect computed styles and accessibility properties in Chrome DevTools. [DevTools](https://developer.chrome.com/docs/devtools/).
- Use Project Wallace for CSS inventory. [Project Wallace](https://www.projectwallace.com/).
- Run Stylelint for configured CSS rules. [Stylelint rules](https://stylelint.io/user-guide/rules/selector-class-pattern/).
- Use axe with Playwright for automated accessibility checks and Playwright input and emulation for keyboard flows, viewports, and themes.
- Confirm focus order, restoration, and behaviour directly. [Accessibility testing](https://playwright.dev/docs/accessibility-testing), [Playwright configuration](https://playwright.dev/docs/test-use-options).
- Check focus, tooltips, contrast, hierarchy, overflow, and motion as applicable. Use blur, grayscale, or a five-second review when judging visual hierarchy.
- Stop on a clean pass. Recheck only invalidated cases.

## Saving Screenshots

- When needed, replace stale captures or add requested ones in the existing docs screenshot folder.
- Reuse the existing capture script. Create one only when captures need to be repeated.
- For browser regressions, use Playwright screenshot assertions with the same browser, OS, fonts, and fixture data as the baseline.
- Review intentional visual changes before accepting a new baseline. [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots).
- Capture representative supported viewport and theme combinations. Use viewport-only images unless the deliverable requires a full page.
- Wait for fonts and data before capture. Confirm image paths, viewport dimensions, and appearance.
