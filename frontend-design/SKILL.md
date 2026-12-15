---
name: frontend-design
description: Designs and verifies user-facing interfaces on supported platforms. Use when building or changing screens, components, visual style, copy, navigation, accessibility, motion, or UI screenshots for a site, app, game, launcher, or dashboard.
---

# Frontend Design

## Process

1. Define the user task, affected screens and states, supported viewports, input methods, and themes.
   - Use the brief and existing product constraints.
   - Keep a desktop-only app desktop-only.
2. Review existing design evidence. Inspect affected flows and shared components. Use [the review tools](references/copy-and-review.md#review) when they answer a gap in the evidence.
3. For changes to visual direction or interaction design, start with the named product, brand, or audience context.
   - Reuse relevant findings and use comparable products for unresolved interaction patterns.
   - For a game launcher, draw visual cues from the game and use other launchers to study install or update flows.
4. Build the smallest design change that meets the scope.
   - Establish one clear primary action and hierarchy. Use existing tokens and components where they fit. Add a token only for a recurring role.
   - If the project uses Storybook, inspect or exercise the affected component states with stories and interaction tests. [Storybook interaction tests](https://storybook.js.org/docs/writing-tests/interaction-testing).
   - Follow [references/custom-controls.md](references/custom-controls.md) for affected controls, accessibility, keyboard behaviour, tooltips, icons, and motion.
   - Follow [references/copy-and-review.md](references/copy-and-review.md) for changed copy, review, and screenshots.
5. Exercise the changed user task on representative supported configurations.
   - Include affected empty, loading, error, and success states.
   - For interactive controls, verify keyboard operation and focus in the running UI.
   - Fix observed defects and recheck affected states and shared behaviours.
6. Update existing design docs or screenshots when the change makes them stale. Create new artefacts only when the deliverable needs them.

## Design Criteria

- Make primary actions, secondary controls, and metadata visually distinct. Use spacing, size, weight, and contrast to establish hierarchy.
- Use the established icon set and accessible names. Keep visible labels when space permits.
- Check keyboard access, focus order and restoration, contrast, and reduced motion on affected controls.
- Use descriptive actions and useful empty and error states. Apply the copy rules linked from step 4.
- Derive palette, typography, imagery, and motion from the subject and product constraints. Avoid filler and decorative patterns without a purpose.

## Verification

- [ ] Record the changed journey, states, and supported configurations exercised. Cite matching test results or capture direct observations.
- [ ] Record any accessibility, keyboard, or copy checks that remain open.
- [ ] Screenshots and design notes updated where needed.
