# Spacing and layout checklist

Apply at Step 5 (views) and check again at Step 7 (phones). Every value comes from `tokens.css`.

## Page header

- Title `--font-size-xl`, `--font-weight-semibold`, `--letter-spacing-tight`, `--color-text`.
- Description one line, `--font-size-base`, `--color-text-secondary`, `--space-1` under the title.
- Header block `margin-bottom: --space-6`. Page actions (buttons) sit to the right on desktop, wrap under the title on phones.
- No eyebrow labels above titles.

## Cards

- `background: --color-surface; border: --border; border-radius: --radius-lg; box-shadow: none` (or `--shadow-xs`). No colored left borders as decoration unless the color carries status meaning.
- Padding `--space-5` desktop, `--space-4` phones.
- Card header: title `--font-size-md` semibold, optional action on the right, `--space-4` below. A divider only when the body is a table.
- Hover effects only on cards that are clickable.

## KPI / stat cards

- Label `--font-size-sm`, `--font-weight-medium`, `--color-text-secondary`, sentence case (no `text-transform: uppercase`).
- Value `--font-size-2xl`, semibold, `font-variant-numeric: tabular-nums`.
- Status color on the value only when the number IS the status. Otherwise neutral text.

## Grids

- Stat grids: `repeat(auto-fit, minmax(220px, 1fr))`, gap `--space-4`. Phones: one column, or two columns only when values are short.
- Section gap between card rows `--space-6`.

## Tables

- Wrap every table in a container with `overflow-x: auto` inside its card, so a wide table scrolls in place and never widens the page.
- Header row `--color-surface-muted`, text `--font-size-xs` medium `--color-text-secondary`, sentence case.
- Cell padding `--space-2` vertical, `--space-3` horizontal (compact). Row divider `--border`.
- Numbers right-aligned with `tabular-nums`. IDs and SKUs `--font-weight-medium`.
- Row hover `--color-surface-hover` only on rows that open something.

## Form controls and buttons

- Height `--control-height` (desktop), `--tap-target` on phones. Radius `--radius-md`.
- Inputs and selects: `--color-surface`, `1px solid --color-border-control`, text `--font-size-base`.
- Primary button: `--color-accent` background, `--color-text-inverse` text, hover `--color-accent-hover`. Secondary: surface with `--border`. Ghost: transparent.
- Every interactive element: `:focus-visible { outline: none; box-shadow: var(--focus-ring) }`.
- Disabled: `opacity: 0.5; cursor: not-allowed`, never color alone.

## Badges

- `--font-size-xs`, medium, `--radius-sm`, padding `2px --space-2`, sentence case. Soft background plus the `-strong` text shade from the same status.

## Empty, loading and error states

- Loading: centered muted text or a skeleton block inside the card that will hold the data, at the card's final height so the page does not jump.
- Empty: one sentence saying what is missing and what to do, inside the card.
- Error: `--color-danger-soft` background, `--color-danger-strong` text, `--radius-md`, says what failed. Keep the existing message text and logic; restyle only.

## Modals

- Overlay `--color-backdrop`, panel `--radius-xl`, `--shadow-overlay`, padding `--space-6`, max-width per existing modal.
- Phones: full-width sheet, `max-height: 100dvh`, internal scroll, close button reachable without scrolling.

## Phone pass (320 x 600)

- `document.documentElement.scrollWidth <= 320` on every route.
- Page padding `--space-4`. Charts keep their viewBox and scale to width.
- Filter toolbar collapses behind a "Filters" button; the active-filter count shows on the button.
- Tap targets at least 44 px. Text never below 12 px.
