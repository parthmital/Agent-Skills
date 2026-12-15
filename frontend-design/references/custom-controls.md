# Controls, Keyboard Navigation, Tooltips, and Motion

- Keep working native controls by default. Use custom controls when the task needs behaviour or presentation native controls cannot provide.
- Reuse the project's accessible components. Preserve native text entry, autofill, form semantics, and OS permission or file dialogs.
- Use one design system within the supported browsers and devices. Change shared controls only when the requested work affects them.

## Keyboard Navigation and Shortcuts

- Every interactive element is reachable in logical order with `Tab` / `Shift+Tab` and activated with `Enter` or `Space`.
- Composite widgets (tabs, menus, listboxes, toolbars, grids, radio groups, trees) support arrow keys, `Home`/`End`, and roving `tabindex` or `aria-activedescendant`.
- Overlays, menus, drawers, and tooltips close on `Escape`. Modals trap focus while open and restore focus to their trigger on close.
- For affected page shells, provide a skip-to-main-content link. Keep focused elements unobscured by sticky headers, footers, or banners (`scroll-padding` per WCAG 2.4.11).
- For existing or requested shortcuts, use `aria-keyshortcuts`, avoid overriding browser, OS, or screen-reader shortcuts, disable shortcuts when their control is disabled, and provide a discoverable shortcuts modal or legend.

## Hover and Focus Tooltips

- Give icon-only controls accessible names. When a tooltip adds information, show it on hover and keyboard focus (`role="tooltip"`, linked via `aria-describedby`).
- Follow the project's copy style. Include the relevant items:
  - Clear **Name / Label** (what the control is)
  - Concise **Description** (what activating it changes or triggers, preventing accidental errors)
  - **Keyboard Shortcut** badge when bound (for example `R` or `Ctrl+S`)
- Follow WCAG 2.2 SC 1.4.13: dismissible with `Escape` without moving pointer or focus, hoverable (moving pointer onto the tooltip keeps it open), persistent until dismissed/blurred/unhovered, positioned with an arrow when adjacent controls sit near, and never obscuring the control or related inputs.
- Icons alone are rarely enough: show visible labels beside icons wherever space allows, and never hide essential form requirements solely inside a tooltip.

## Icons and Smooth Transitions

- Use one cohesive vector icon set across the entire app (matching stroke weight, corner radius, and optical size). Never mix icon packs or use emoji as icons.
- Use existing motion tokens. Add a transition when it clarifies a state change.
- Animate GPU-composited `transform` and `opacity` rather than layout properties (`top`, `left`, `width`, `height`), and honour `@media (prefers-reduced-motion: reduce)`.
