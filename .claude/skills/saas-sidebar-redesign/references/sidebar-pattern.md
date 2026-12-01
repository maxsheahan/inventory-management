# Sidebar pattern: desktop rail, tablet icon rail, phone drawer

One component (`AppSidebar.vue`) renders the navigation in every mode. The shell (`App.vue`) owns the mode state and the phone top bar. Read this before Step 4.

## Three modes by width

| Width | Mode | Default | User control |
|---|---|---|---|
| 1280 px and up | Full rail, icons and labels, `--sidebar-width` | expanded | collapse toggle, remembered |
| 768 to 1279 px | Icon rail, `--sidebar-width-collapsed` | collapsed | expand toggle, not remembered across resize into this band |
| under 768 px | Off-canvas drawer behind a menu button in a slim top bar | closed | menu button, Escape, backdrop, route change |

Why the middle band starts collapsed: at laptop and tablet widths a 240 px rail takes a sixth of the screen from data tables. The user can still expand it. The remembered preference applies only to the full band, so a narrow window never inherits an expanded rail it cannot afford.

Read the width with `window.matchMedia` listeners, not a resize handler and not `setTimeout`. Two queries: `(min-width: 1280px)` and `(max-width: 767px)`. Remove both listeners in `onUnmounted`.

## Shell layout

```
.app-shell            display: grid; grid-template-columns: auto 1fr; min-height: 100vh
  AppSidebar          position: sticky; top: 0; height: 100vh  (desktop and tablet)
  .app-main           min-width: 0  (lets tables scroll inside cards instead of widening the page)
    .app-topbar       phone only: menu button, app name, (optional) profile avatar
    .app-toolbar      global filters, sticky under the top edge
    main              router-view, padded with --page-padding-x/y, max-width --content-max-width
```

On phones the grid collapses to one column, the sidebar becomes `position: fixed`, translated off-screen (`transform: translateX(-100%)`), and slides in when open. Transition `transform` only.

## AppSidebar contents, top to bottom

1. Brand: app name (and logo if one exists). In icon mode, show a monogram tile, keep the full name in `aria-label` or `title`.
2. Nav groups. Data lives in one array in the component: `{ id, labelKey, items: [{ to, labelKey, icon }] }`. Group headings are small sentence-case text, hidden in icon mode (replace with a 1 px divider).
3. Spacer (`flex: 1`).
4. Footer: secondary controls (language switcher), then the profile menu pinned to the bottom.
5. Collapse toggle (desktop and tablet only), at the bottom edge or beside the brand.

## Nav item

- `<router-link>` with the existing `to`. Active when `$route.path === to` (match the old logic exactly; do not switch to prefix matching unless the old nav did).
- Active state: `--color-accent-soft` background, `--color-accent-text` text and icon, 3 px accent bar on the inline-start edge, `aria-current="page"` (router-link adds it on exact match; keep it).
- Hover: `--color-surface-hover`. Focus: `:focus-visible { box-shadow: var(--focus-ring) }`.
- Height at least 36 px desktop, `--tap-target` on phones.
- Icon mode: label visually hidden but still in the accessible name; add `title` for a hover tooltip.

## Icons

Inline SVG, 20 x 20 viewBox, `stroke="currentColor"`, `stroke-width="1.75"`, `fill="none"`, `aria-hidden="true"`. Keep the path strings in the nav data array so the template renders one `<svg>` with a `<path :d>` per item. No icon library unless the user approves one.

## Collapse persistence

```js
// Remember the user's expanded/collapsed choice for the full-width band only.
// Storage can throw (private mode, blocked site data), so every access is guarded.
const STORAGE_KEY = 'sidebar-collapsed'
function readCollapsed() {
  try { return localStorage.getItem(STORAGE_KEY) === '1' } catch (e) { return false }
}
function writeCollapsed(v) {
  try { localStorage.setItem(STORAGE_KEY, v ? '1' : '0') } catch (e) { /* non-essential preference */ }
}
```

## Drawer behavior (phones)

- Menu button: `aria-controls` the sidebar id, `aria-expanded` bound to open state, accessible name from i18n.
- When open: render a backdrop (`--z-backdrop`), set `aria-modal="true"` and `role="dialog"` on the sidebar, lock body scroll (`document.body.style.overflow = 'hidden'`, restored on close and on unmount), move focus to the first nav link.
- Close on: Escape keydown, backdrop click, any route change (`watch(() => route.path, close)`), and the close button inside the drawer.
- On close, return focus to the menu button.
- Never render the drawer's dialog semantics on desktop.

## Re-homed header components

- Dropdowns that used to open downward from a top bar must open upward (or to the side) from the sidebar footer: `bottom: 100%` instead of `top: 100%`, and check they are not clipped by `overflow: hidden` on the sidebar.
- In icon mode, the profile shows only the avatar and the language switcher shows only the globe icon. Their dropdowns open to the right of the rail.
- Keep each component's emits and props exactly as before. Add a presentational prop such as `compact` or `placement` only if needed, with a default that reproduces the old look.
