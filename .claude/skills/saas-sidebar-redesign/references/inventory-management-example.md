# Worked example: inventory-management (Catalyst Components)

The first run of this skill, 2026-12-01, on the Base Camp demo repo (Vue 3 + Vite client, FastAPI on :8001). Use it as a model for the order of work and the decisions, not as code to copy.

## Workspace

- A parallel session was building a Restocking feature uncommitted in the main checkout on `new_features`. Switching branches there would have moved its HEAD. The run used `git worktree add ../inventory-management-ui-redesign -b ui-redesign new_features`, ran Vite on :3001, and read the shared API on :8001 GET-only.
- The two sessions messaged each other before every commit, restart or rebase. When Restocking was committed (553c04c), `ui-redesign` fast-forwarded onto it before any redesign edit, so Restocking was redesigned too and there was nothing to merge.

## Screenshots in the user's own Chrome

Chrome on macOS will not shrink a window below about 500 px, and the screen was 1352 px wide, so neither 320 nor 1440 could be a real window size. A QA-only harness page in `client/public/_qa-viewport.html` renders the app in an iframe of exact CSS size (`?w=320&h=600&p=/route`), with an optional `s=0.9` scale so the 1440 px layout fits on screen. Media queries inside the iframe see the true width. The harness is same-origin, so `iframe.contentDocument.documentElement.scrollWidth` measures horizontal overflow. Delete the harness before any commit.

Baseline measured: every route scrolled to 1287 px at a 320 px width; the client had no `@media` query at all.

## Audit findings that shaped the plan

- App.vue's unscoped style block was the global stylesheet; every view relied on `.card`, `.stat-card`, `.badge`, table and page-header classes. The redesign kept every class name and restyled them onto tokens, so views changed less.
- Seven routes. "Reports" had no i18n key; it stayed a literal rather than adding a translation nobody asked for.
- Currency is tied to language (ja shows JPY). There is no separate currency control, so "switch currency" is tested by switching language.
- Pre-existing defects were recorded and left alone: `/api/tasks` 404, unregistered `PurchaseOrderModal`, "++50.0%" on Demand.

## Re-homing

| Was in top bar | Went to |
|---|---|
| Brand | Sidebar top, "CC" monogram in icon rail |
| LanguageSwitcher | Sidebar footer above profile, globe only in icon rail, opens upward |
| ProfileMenu | Pinned to sidebar bottom, avatar only in icon rail, opens upward |
| FilterBar | Sticky toolbar at the top of the content column; behind a "Filters" button with a count on phones |

## Direction

frontend-design two-pass method, then `AskUserQuestion` with three ASCII previews: light rail with signal blue, graphite rail, industrial teal. The user picked light rail with signal blue (closest to the existing brand). All three dropped ALL-CAPS labels for sentence case and used tabular numerals.

## Delegation

The repo requires `.vue` edits to go through its `vue-expert` agent. Four agents ran in parallel with disjoint file sets: shell (App.vue, AppSidebar, LanguageSwitcher, ProfileMenu, FilterBar), views A (Dashboard, Inventory, Orders, Restocking), views B (Spending, Demand, Reports), modals (six components). Tokens and new i18n keys were written first by the lead, so every agent worked against the same names. An independent review agent read the combined diff afterwards for behavior changes.

## Sidebar groups used

- Overview: Overview
- Operations: Inventory, Orders, Restocking, Demand Forecast
- Finance: Finance, Reports

## What the first run caught after the agents reported done

- The build failed although every agent reported its files returned 200 from the dev server: FilterBar declared two names twice. Now a guardrail: run the build yourself.
- The subtitle under the company name was dropped. Restored under the name in the full rail.
- Five KPI cards fell into 4 + 1 at 1440 px once the 240 px rail took width. At 1280 px and up the KPI row is five columns with the value one type step smaller.
- Four stat cards fell into 3 + 1 beside the icon rail at 1024 px. The global stat-grid floor went from 220 to 200 px.
- IDs wrapped mid-token ("ORD-2025-" / "0004"). First table column is now `white-space: nowrap`; tables already scroll inside their cards.
- The review agent found that opening Tasks or Profile from the phone drawer left the drawer open under the modal, so Escape closed the hidden drawer. Profile actions now close the drawer first.
- Measured after: `scrollWidth` 320 on all seven routes at 320 px (was 1287); console shows only the two pre-existing issues.
