# UI audit: inventory-management client (before redesign)

Written 2026-12-01 before any presentation change, on branch `ui-redesign` at 553c04c (new_features plus the Restocking feature). Produced by the `saas-sidebar-redesign` skill, Step 1.

## Layout shell

- `client/src/App.vue` holds the whole shell: a sticky 70 px white top bar (`.top-nav`, max-width 1600 px) with the brand, seven nav links, `LanguageSwitcher` and `ProfileMenu`; `FilterBar` sits under it as a second sticky band; `<main class="main-content">` wraps `router-view` at max-width 1600 px, padding 1.5rem 2rem.
- App.vue's unscoped `<style>` is the de facto global stylesheet: reset, body font and background, page header, stat cards, cards, tables, badges, loading and error blocks. Views rely on these global classes.
- There is no `@media` query anywhere in the client. Nothing adapts to phones.

## Navigation

| Order | Route | Label source | Component |
|---|---|---|---|
| 1 | `/` | `nav.overview` | Dashboard.vue |
| 2 | `/inventory` | `nav.inventory` | Inventory.vue |
| 3 | `/orders` | `nav.orders` | Orders.vue |
| 4 | `/spending` | `nav.finance` | Spending.vue |
| 5 | `/demand` | `nav.demandForecast` | Demand.vue |
| 6 | `/restocking` | `nav.restocking` | Restocking.vue |
| 7 | `/reports` | hard-coded "Reports" (no i18n key) | Reports.vue |

Active state: `:class="{ active: $route.path === '<path>' }"`, exact match. `views/Backlog.vue` exists but has no route (unused; left alone).

## Top-bar residents and their new homes

| Component | Today | New home |
|---|---|---|
| `LanguageSwitcher` | top bar, right | sidebar footer, above the profile; globe-only in the icon rail; dropdown opens upward |
| `ProfileMenu` | top bar, far right | pinned to the sidebar bottom; avatar-only in the icon rail; dropdown opens upward; emits unchanged (`show-profile-details`, `show-tasks`) |
| `FilterBar` | full-width sticky band under the top bar | sticky toolbar at the top of the content column; on phones, collapsed behind a "Filters" button that shows the active count |
| Brand (`nav.companyName`, `nav.subtitle`) | top bar, left | sidebar top; monogram tile in the icon rail |

## Hard-coded values per file

Counts from a grep of hex colors, px/rem literals, `box-shadow` and `gradient`:

| File | hex | px/rem | shadow | gradient |
|---|---|---|---|---|
| App.vue | 57 | 67 | 2 | 0 |
| views/Dashboard.vue | 59 | 117 | 4 | 1 |
| views/Spending.vue | 41 | 61 | 0 | 1 |
| views/Reports.vue | 25 | 43 | 2 | 2 |
| views/Demand.vue | 25 | 31 | 1 | 0 |
| views/Inventory.vue | 15 | 26 | 1 | 0 |
| views/Orders.vue | 6 | 25 | 1 | 0 |
| views/Restocking.vue | (new, not counted before rebase) | | | |
| components/TasksModal.vue | 43 | 69 | 2 | 1 |
| components/InventoryDetailModal.vue | 42 | 49 | 1 | 3 |
| components/BacklogDetailModal.vue | 33 | 46 | 1 | 1 |
| components/CostDetailModal.vue | 28 | 37 | 1 | 1 |
| components/ProductDetailModal.vue | 24 | 38 | 1 | 1 |
| components/ProfileMenu.vue | 21 | 34 | 1 | 2 |
| components/ProfileDetailsModal.vue | 18 | 35 | 2 | 1 |
| components/FilterBar.vue | 12 | 21 | 1 | 0 |
| components/LanguageSwitcher.vue | 12 | 16 | 1 | 0 |

## De facto tokens in use

- Palette: Tailwind slate (`#0f172a`, `#1e293b`, `#334155`, `#475569`, `#64748b`, `#e2e8f0`, `#f1f5f9`, `#f8fafc`), accent blue `#2563eb` with `#eff6ff` soft, status green `#059669`, orange `#ea580c`, red `#dc2626`.
- Radius: 6 px (nav, badges), 8 px (errors), 10 px (cards). Shadows: `0 1px 3px rgba(0,0,0,.05)` top bar, `0 4px 12px rgba(0,0,0,.06)` card hover.
- Type: Inter stack (not loaded, falls back to system), page title 1.875rem, stat value 2.25rem, labels 0.75 to 0.875rem uppercase with letter-spacing (21 `text-transform: uppercase` rules).
- No CSS custom properties exist.

## Phone width (320 x 600) before

Every route scrolls horizontally to 1287 px (measured: `document.documentElement.scrollWidth` on all seven routes). The nav runs off-screen, filters overflow, tables widen the page.

## Behavior to protect

- Routes and exact-match active logic above.
- Filters: Time Period, Location, Category, Order Status, Reset (disabled when nothing is set). Shared state in `composables/useFilters.js`.
- Modals: InventoryDetailModal (Inventory row), ProductDetailModal and BacklogDetailModal (Dashboard), CostDetailModal (Finance), ProfileDetailsModal and TasksModal (profile menu), Orders item expanders, Restocking Place Order.
- Language: en and ja via `composables/useI18n.js`. Currency follows the language (ja shows JPY via `utils/currency.js`); there is no separate currency control.
- Pre-existing defects, out of scope for a presentation pass and left as is: `/api/tasks` 404 on load; `PurchaseOrderModal` used in Dashboard.vue but never imported or registered; Demand shows "++50.0%" because the value is formatted with a "+" twice; the "Reports" nav label is not translated.

## Plan

Direction picked by the user: light rail, signal blue. Tokens in `client/src/styles/tokens.css`. New `components/AppSidebar.vue`. Three sidebar modes (full at 1280 px and up, icon rail from 768 to 1279 px, drawer below 768 px). Views and modals moved onto tokens, sentence-case labels, tabular numerals, and a phone layout with no page-level horizontal scroll.
