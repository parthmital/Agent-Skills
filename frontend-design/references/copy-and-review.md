# Copy Rules, Hierarchy, and Review Loop

Read before writing any user-facing string or styling any screen (step 5) and again for the copy pass and review loop (steps 6 to 8).

## Copy Rules

- Casing: sentence case for every heading, label, button, tab, menu item, column header, and message. Always capitalise the first word, never start a string in lowercase unless it begins with a name whose official form is lowercase (iOS, npm), and never use Title Case or all caps (CSS `text-transform` included). Proper nouns, product names, and acronyms keep their official form (GitHub, JavaScript, PDF, iOS).
- Punctuation: messages and helper text are full sentences ending in a full stop. Labels, buttons, headings, and tabs have none. Use typographic apostrophes and quotes (’ “ ”) and a real ellipsis (…), and end a label with … only when it opens a further step.
- Wording: name controls by their action and object ("Save changes", "Delete project", never "Submit", "OK", or "Click here"). One term per concept across the whole app. Errors say what went wrong and how to fix it. Empty states say what will appear and offer the next action. No text about the UI's own design.
- Polish: no exclamation marks, slang, emoji, filler ("simply", "just", "please note"), developer jargon or raw identifiers (`user_id`, `null`, `ERR_500`), or "Untitled" placeholders. Numbers, dates, and units are formatted for the locale.

Bad: `Oops!! Something went wrong :(`, `save Changes`, `ADD NEW USER`, `Submit`, `user_email is required`

Good (illustrative):

```text
Could not save changes. Check your connection, then select Save changes again.
Save changes
Add user
Email address is required.
```

## Hierarchy Example

Bad: every section is a white card with a 16px semibold heading, 14px body, and a filled teal button, so the eye has nowhere to land.

Good (illustrative):

```text
Level 1: "Missed appointments (23)" at 28px bold, the queue below it, one filled "Rebook" button per selected row.
Level 2: section headings at 18px semibold, patient names at 16px medium, "Call patient" as an outlined button.
Level 3: visit reason and last contact at 14px in the muted text token, "Archive" as a text link.
Wayfinding: "Worklist" highlighted in the sidebar and repeated as the page title.
Blur test: the queue heading and selected row still dominate at 6px blur.
```

## Copy Pass (Step 6)

List every user-facing string in the diff: headings, labels, buttons, links, navigation, placeholders, tooltips, `aria-label` and `alt` text, toasts, errors, empty states, page titles, and meta tags. Check each against the rules above and rewrite every failure.

## Review Loop Tests (Step 7)

Run on every screen, at 375px, 768px, and 1440px, in light and dark modes, each round:

- Blur test: view the screenshot blurred (CSS `filter: blur(6px)` on the page, or blur the image). Exactly one level 1 element dominates, groups are visible as groups, and level 2 is distinct from level 3. If everything blurs into the same grey texture, the hierarchy failed.
- Five-second test: from the unblurred screenshot alone, name the screen's purpose, its primary action, and where the user is in the app. Any hesitation is a failure.
- Grayscale: hierarchy and state still read with colour removed.
- Against the references: clearer, denser where it should be, calmer where it should be.
- Generic Tells, Quality Priorities, and Copy rules: none broken.

Fix every failure, then start a new round. Stop only when a full round finds nothing, after at least two rounds. Then remove one element that does not earn its place.

## Saving Screenshots (Step 8)

Save the final set to `docs/screenshots/` (or the repository's existing screenshot folder) as kebab-case `<screen>-<width>px-<theme>.png` files, for example `dashboard-375px-light.png`, one file per screen, width, and theme. Re-capture a screen whenever a change alters it, and delete the files of removed screens. Capture with one tracked script in `scripts/`, created on first use and reused for every re-capture, that takes the URL, widths, themes, and output folder as arguments.

Saved screenshots are for people reading the README, so each shows exactly what a user sees on a device of that width: viewport only, never a full-page scroll capture (in Playwright, leave `fullPage` unset or `false`). Use these viewport sizes: 375x812, 768x1024, and 1440x900, with the browser context set to `deviceScaleFactor: 2` for sharp images. Wait for fonts and data to load, and capture the screen at its natural top, or scrolled to the part that shows the screen's purpose when the top alone does not. Full-page captures stay in the review loop and `.agent-local/` for agents and developers. Check: every screen has all six files, and each image's height equals its viewport height times the scale factor.
