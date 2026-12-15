# Copy Rules, Hierarchy, and Review Loop

- Apply to affected copy, screens, and saved captures.

## Copy Rules

- Follow the project's copy convention. For a new UI without one, use Title Case for UI labels and follow these rules.
- **Title Case rules:**
  - Capitalise the first word, the last word, any word after a colon, and all major words (nouns, verbs, adjectives, adverbs, pronouns, subordinating conjunctions, and words of four or more letters).
  - Keep short articles (`a`, `an`, `the`), coordinating conjunctions (`and`, `but`, `or`, `nor`, `for`, `yet`, `so`), and short prepositions (`at`, `by`, `for`, `from`, `in`, `into`, `of`, `on`, `onto`, `per`, `to`, `via`, `vs`, `with`) lowercase unless they open or close the string or follow a colon.
  - Proper nouns, product names, and acronyms keep their official form (`GitHub`, `JavaScript`, `PDF`, `iOS`, `npm`).
  - Write true Title Case in source copy rather than using CSS `text-transform: capitalize`, which mis-cases minor words and acronyms.
  - Never use sentence case, all-lowercase, or all-caps (`text-transform` included).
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

## Review

- Select supported viewport, theme, and input cases that can expose a defect. Reuse matching evidence.
- Use Project Wallace, stylelint, axe, or browser checks where they add coverage. Verify shared controls once per materially different context.
- Check focus, tooltips, contrast, hierarchy, overflow, and motion as applicable. Use blur, grayscale, or a five-second review when judging visual hierarchy.
- Stop on a clean pass. Recheck only invalidated cases.

## Saving Screenshots

- When needed, replace stale captures or add requested ones in the existing docs screenshot folder.
- Reuse the existing capture script. Create one only when captures need to be repeated.
- Capture representative supported viewport and theme combinations. Use viewport-only images unless the deliverable requires a full page.
- Wait for fonts and data before capture. Confirm image paths, viewport dimensions, and appearance.
