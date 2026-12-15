---
name: frontend-design
description: Designs, edits, and verifies user-facing UI for its supported platforms. Use for any UI change, styling, websites, apps, launchers, games, dashboards, components, visual design, layout, navigation, keyboard access, tooltips, copy, motion, accessibility, and screenshots. Researches the product, subject, or brand first when visual direction is in scope.
---

# Frontend Design

## Process

1. Define the user task, affected screens and states, supported viewports, input methods, and themes. Use the brief and existing product constraints. Keep a desktop-only app desktop-only.
2. Review existing design evidence. Inspect affected flows and shared components. Use [the review tools](references/copy-and-review.md#review) when they answer a gap in the evidence.
3. Research references if the task changes visual direction or interaction design.
   - Start with the named game, product, brand, or audience context. Study its official interface, typography, palette, imagery, and motion where relevant.
   - Use comparable products for unresolved interaction patterns. A launcher for a particular game takes its visual cues from that game and can use other launchers for install or update flows.
   - Stop once the relevant choices have enough evidence. Reuse suitable research already done.
4. Build the smallest design change that meets the scope.
   - Establish one clear primary action and hierarchy. Use existing tokens and components where they fit. Add a token only for a recurring role.
   - If the project uses Storybook, inspect or exercise the affected component states with stories and interaction tests. [Storybook interaction tests](https://storybook.js.org/docs/writing-tests/interaction-testing).
   - Follow [references/custom-controls.md](references/custom-controls.md) for affected controls, accessibility, keyboard behaviour, tooltips, icons, and motion.
   - Follow [references/copy-and-review.md](references/copy-and-review.md) for changed copy, review, and screenshots.
5. Verify affected states on supported configurations. Fix observed defects and recheck only the affected states and shared behaviours.
6. Update existing design docs or screenshots when the change makes them stale. Create new artefacts only when the deliverable needs them.

## Design Criteria

- Make primary actions, secondary controls, and metadata visually distinct. Use spacing, size, weight, and contrast to establish hierarchy.
- Use the established icon set and accessible names. Keep visible labels when space permits.
- Check keyboard access, focus order and restoration, contrast, and reduced motion on affected controls.
- Use descriptive actions, useful empty and error states, and project copy style. Use Title Case for UI labels when establishing this skill's default style.
- Derive palette, typography, imagery, and motion from the subject and product constraints. Avoid filler and decorative patterns without a purpose.

## Verification

- [ ] Affected workflows, visual states, and supported viewport and theme configurations verified.
- [ ] Relevant accessibility, keyboard, and copy checks passed. Reused evidence still matches.
- [ ] Screenshots and design notes updated where needed.
