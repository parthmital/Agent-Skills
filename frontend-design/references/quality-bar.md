# Quality Bar

Read for the critique (step 2), the plan (step 4), and every review round (step 7).

## Quality Priorities

Check in this order. A higher item never trades away for a lower one.

1. Accessibility: 4.5:1 text contrast (3:1 large text and UI) in both themes, accessible names, visible focus, full keyboard reach, reduced-motion support, no meaning carried by colour alone.
2. Touch and interaction: 44px targets with 8px spacing, instant press feedback, no hover-only actions, loading and disabled states.
3. Layout: responsive from 320px to wide desktop and 200% zoom, no horizontal scroll, no clipped or overflowing text, reserved space for media (no layout shift).
4. Task flow: the first screen is the actual tool, app, or game unless a landing page was asked for. One primary action per view, fewest steps, progressive disclosure for advanced controls.
5. Economy: one visible control per action and one route per destination on a screen. Keyboard shortcuts and a command palette may repeat an action, because they add nothing to the screen. Remove buttons, cards, and text that no task needs.
6. Hierarchy: one dominant element per view, at most two large. At most three text sizes plus one display size on a screen, each step at least 1.25 times the last, headings also heavier or higher contrast. Space inside a group is at most half the space between groups. Space before borders or backgrounds. One accent colour for the primary action and current location, red only for errors and destructive actions, secondary actions visibly quieter.
7. Consistency: the same thing looks, reads, and behaves the same on every screen. One button, field, table, dialog, and empty-state pattern, one icon set, theme tokens only.
8. Content: real domain objects and labels, meaningful empty, error, and loading states, visible form labels (never placeholder-only) with errors beside the field. Body text at least 16px on mobile and 14px in dense tools, lines under about 80 characters.
9. Motion: 150 to 250ms eased transitions that clarify state or direct manipulation, one orchestrated moment at most.

## Generic Tells

Never use these by default, because they mark a frontend as AI-generated. Derive palette, layout, type, and motion from the subject and the references instead:

- Palettes: purple-blue gradients, warm cream with a serif and terracotta accent, near-black with acid green or neon, glassmorphism, glowing orbs and blobs.
- Layout: grids of identical rounded cards with the same soft shadow, nested cards, a card per section, oversized empty heroes, fake dashboards.
- Type and copy: a big hero number with a small label and gradient accent, one highlighted word in a headline, decorative eyebrow labels, all-caps labels, "Powerful Insights" copy, arrows appended to every button, lorem ipsum.
- Content: fake metrics, testimonials, logos, or social proof, repeated icon tiles, emoji as icons.
- Motion: fade-and-slide-up on every section, hover lift on every card.
