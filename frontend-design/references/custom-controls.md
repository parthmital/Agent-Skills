# Custom Controls, Keyboard Navigation, Tooltips, and Motion

Native browser UI varies across Chrome, Safari, Firefox, and mobile, so replace visible native controls with one custom, keyboard-first, accessible component system:

- `alert`, `confirm`, `prompt`: custom modals and toasts.
- `<select>`, `<datalist>`: custom listbox, menu, or combobox.
- Date, time, datetime-local, month, week, colour inputs: custom pickers.
- `title` tooltips: custom hover/focus tooltips (`role="tooltip"`).
- Validation bubbles: `novalidate` plus custom inline errors.
- Checkbox, radio, range, file, number spinner, search clear button, `<progress>`, `<meter>`: `appearance: none` or hidden native plumbing paired with a custom control.
- `<details>` and `<summary>` markers, `<dialog>`, popovers: custom disclosure, modal, or popover with its own backdrop, smooth transition, focus trap, and focus restoration.
- Focus rings (`:focus-visible`), selection colour, caret, placeholder, autofill background, scrollbars (panels, menus, code blocks), fonts, and spacing: styled explicitly with theme tokens.
- Drag previews and file pickers: custom drop zone and a custom button triggering the picker from code.

## Plumbing Rules

- Keep real `<input>` and `<textarea>` for text entry, fully restyled, so IME, autofill, spell check, password managers, and mobile keyboards work reliably.
- Visually hidden native controls for form submission or semantics and OS file/share/permission prompts triggered by custom controls are allowed plumbing.
- Build custom controls on the repository's accessible headless library, or adopt a maintained one suited to the framework (such as React Aria, Radix, Headless UI, Melt UI, Ark UI, or equivalent) instead of hand-rolling ARIA behaviour.

## Keyboard Navigation and Shortcuts

- Every interactive element is reachable in logical order with `Tab` / `Shift+Tab` and activated with `Enter` or `Space`.
- Composite widgets (tabs, menus, listboxes, toolbars, grids, radio groups, trees) support arrow keys, `Home`/`End`, and roving `tabindex` or `aria-activedescendant`.
- Overlays, menus, drawers, and tooltips close on `Escape`. Modals trap focus while open and restore focus to their trigger on close.
- Provide a skip-to-main-content link and keep focused elements unobscured by sticky headers, footers, or banners (`scroll-padding` per WCAG 2.4.11).
- Implement shortcuts cleanly with `aria-keyshortcuts`, avoid overriding browser, OS, or screen-reader shortcuts, disable shortcuts when their control is disabled, and provide a discoverable shortcuts modal or legend.

## Hover and Focus Tooltips

- Every icon-only control, compact toolbar action, navigation item, or consequential button displays a custom tooltip on **both mouse hover and keyboard focus** (`role="tooltip"`, linked via `aria-describedby`).
- Tooltip copy uses **Title Case** and includes:
  - Clear **Name / Label** (what the control is)
  - Concise **Description** (what activating it changes or triggers, preventing accidental errors)
  - **Keyboard Shortcut** badge when bound (for example `R` or `Ctrl+S`)
- Follow WCAG 2.2 SC 1.4.13: dismissible with `Escape` without moving pointer or focus, hoverable (moving pointer onto the tooltip keeps it open), persistent until dismissed/blurred/unhovered, positioned with an arrow when adjacent controls sit near, and never obscuring the control or related inputs.
- Icons alone are rarely enough: show visible labels beside icons wherever space allows, and never hide essential form requirements solely inside a tooltip.

## Icons and Smooth Transitions

- Use one cohesive vector icon set across the entire app (matching stroke weight, corner radius, and optical size). Never mix icon packs or use emoji as icons.
- Apply smooth transitions (150 to 250ms eased) to every interactive state: hover, focus, active/press, selection, tab indicators, accordions, menus, tooltips, modals, drawers, toasts, and theme changes.
- Animate GPU-composited `transform` and `opacity` rather than layout properties (`top`, `left`, `width`, `height`), and honour `@media (prefers-reduced-motion: reduce)`.

## Pre-Finish Diff Check

Before finishing, search the diff for `alert(`, `confirm(`, `prompt(`, `title=`, `<select`, `<datalist`, native picker `type=` values, `<details`, `<dialog`, `<progress`, `<meter`, and forms without `novalidate`, and replace every hit that is not invisible plumbing.
