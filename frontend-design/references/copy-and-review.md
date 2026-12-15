# Copy Rules, Hierarchy, and Review Loop

Read before writing any user-facing string or styling any screen (step 5), and again for the copy pass and review loop (steps 6 to 8).

## Copy Rules

- **Title Case everywhere:** write **all user-facing text** in Title Case: headings, page titles, navigation items, labels, buttons, tabs, menu items, column headers, tooltips, badges, placeholders, empty states, errors, toasts, and messages.
- **Title Case rules:**
  - Capitalise the first word, the last word, any word after a colon, and all major words (nouns, verbs, adjectives, adverbs, pronouns, subordinating conjunctions, and words of four or more letters).
  - Keep short articles (`a`, `an`, `the`), coordinating conjunctions (`and`, `but`, `or`, `nor`, `for`, `yet`, `so`), and short prepositions (`at`, `by`, `for`, `from`, `in`, `into`, `of`, `on`, `onto`, `per`, `to`, `via`, `vs`, `with`) lowercase unless they open or close the string or follow a colon.
  - Proper nouns, product names, and acronyms keep their official form (`GitHub`, `JavaScript`, `PDF`, `iOS`, `npm`).
  - Write true Title Case in source copy rather than using CSS `text-transform: capitalize`, which mis-cases minor words and acronyms. Never use sentence case, all-lowercase, or all-caps (`text-transform` included).
- **Punctuation:**
  - Messages and helper text are full sentences ending in a full stop.
  - Labels, buttons, headings, and tabs have no trailing full stop.
  - Use typographic apostrophes and quotes (’ “ ”) and a real ellipsis (…), ending a label with … only when it opens another step.
- **Wording:**
  - Name controls by action and object (`Save Changes`, `Delete Project`, never `Submit`, `OK`, or `Click Here`).
  - Keep one term per concept across the app.
  - Errors explain what failed and how to fix it. Empty states explain what appears there and offer the next action.
  - Never include meta-commentary about the UI's own design.
- **Polish:**
  - No exclamation marks, slang, emoji, filler (`Simply`, `Just`, `Please Note`), raw code identifiers (`user_id`, `null`, `ERR_500`), or `Untitled` placeholders.
  - Format numbers, dates, and units for the active locale.

Bad: `Oops!! Something went wrong :(`, `save Changes`, `ADD NEW USER`, `Email address is required.`, `Submit`, `user_email is required`

Good (illustrative):

```text
Could Not Save Changes. Check Your Connection, Then Select Save Changes Again.
Save Changes
Add User
Email Address Is Required.
Export Report as PDF…
```

## Hierarchy Example

Bad: every section is a white card with a 16px semibold heading, 14px body, and a filled teal button, so the eye has nowhere to land.

Good (illustrative):

```text
Level 1: "Missed Appointments (23)" at 28px bold, the queue below it, one filled "Rebook" button per selected row.
Level 2: section headings at 18px semibold, patient names at 16px medium, "Call Patient" as an outlined button.
Level 3: visit reason and last contact at 14px in the muted text token, "Archive" as a text link.
Wayfinding: "Worklist" highlighted in the sidebar and repeated as the page title.
Blur test: the queue heading and selected row still dominate at 6px blur.
```

## Copy Pass (Step 6)

List every user-facing string in the diff:

- Headings, page titles, and meta tags
- Navigation items, tabs, breadcrumbs, and menu items
- Labels, buttons, links, placeholders, and tooltips (name, description, and shortcut labels)
- `aria-label`, `aria-description`, and `alt` text
- Toasts, errors, validation messages, and empty states

Check every string against Copy Rules and rewrite every failure to Title Case.

## Review Loop Tests (Step 7)

Run on every screen at 375px, 768px, and 1440px in light and dark modes each round:

- **Deterministic CSS and accessibility checks:** run Project Wallace (`npx wallace <css> --json`) to confirm minimal variables, colours, font sizes, and declarations, plus `stylelint` and `axe-core` with zero violations.
- **Keyboard and tooltip walkthrough:** navigate the whole screen with `Tab`, `Shift+Tab`, arrow keys, `Enter`, `Space`, and `Escape`. Confirm focus is never obscured, shortcuts work, and hover/focus tooltips display Title Case name, description, and shortcut without blocking content.
- **Icon and transition check:** verify one consistent vector icon set across controls and smooth transitions (respecting `prefers-reduced-motion`) on every interactive state.
- **Blur test:** view the screenshot blurred (`filter: blur(6px)`). One Level 1 element dominates, groups read clearly, and Level 2 separates from Level 3.
- **Five-second test:** from the screenshot alone, identify purpose, primary action, and location without hesitation.
- **Grayscale:** hierarchy and state still read with colour removed.
- **Against the references:** clearer, denser where needed, and calmer where needed.

Fix every failure and repeat until a full round is clean (at least two rounds). Then remove one element that does not earn its place.

## Saving Screenshots (Step 8)

- Save final viewport-only captures to `docs/screenshots/` (or the repo's existing screenshot folder) as `<screen>-<width>px-<theme>.png` (`dashboard-375px-light.png`).
- Use one tracked script in `scripts/` taking URL, widths, themes, and output directory as arguments, deleting screenshots for removed screens.
- Viewport sizes: `375x812`, `768x1024`, and `1440x900` with `deviceScaleFactor: 2` and `fullPage: false` (leave full-page review captures in `.agent-local/`).
- Wait for fonts and data to load. Verify six files per screen, each with height equal to viewport height times scale factor.
