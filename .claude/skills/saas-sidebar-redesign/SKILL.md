---
name: saas-sidebar-redesign
description: Use when a Vue 3 app looks dated or cramped and needs to look like a professional SaaS product. Redesigns the UI, moves a top nav to a collapsible left sidebar nav with a mobile drawer, sets up CSS design tokens, and tightens spacing, without touching routes, data or logic. Triggers include "redesign the UI", "SaaS look", "sidebar nav", "modernize the interface", "make it look professional".
---

# SaaS Sidebar Redesign (Vue 3)

Turns a Vue 3 app with a top navigation bar into a calm, modern SaaS interface: a collapsible left sidebar, one design-token layer, consistent spacing, and a dedicated phone layout. Presentation only. Every route, filter, modal, language and currency switch must behave exactly as before.

## When to use

- The user asks to redesign, modernize, or professionalize a Vue 3 interface, or asks for a sidebar nav or SaaS look.
- Not for React or plain HTML apps (the patterns transfer, the file conventions do not).
- Not for new features. If the request changes data, routes or API calls, split that work out first.

## Required reads (obligatory, do not skip)

Read each file at the step that names it. Skipping a reference is the main way this skill fails.

1. `references/token-template.css` at Step 3.
2. `references/sidebar-pattern.md` at Step 4.
3. `references/spacing-checklist.md` at Steps 5 and 7.
4. `references/inventory-management-example.md` before Step 1 if the target app is inventory-management, and as a worked example otherwise.
5. The repo's own `CLAUDE.md` files (root and `client/`) before any edit. Their rules outrank this skill.

## Step sequence

### Step 0. Guard the workspace

- Confirm the branch the user named. Create it from the base they named. If another session works in the same checkout, use `git worktree add` instead of switching branches under it, and run the dev server on a free port.
- Record the dev URL, API URL and every route from the router file.
- Take BEFORE screenshots of every route at 1440 px wide and at 320 x 600 CSS px. Save them under a scratch folder, never in the repo. A desktop browser window cannot shrink to 320 px, so copy `references/qa-viewport.html` into the app's `public/` folder (`?w=320&h=600&p=/route`, add `&s=0.9` to fit 1440 on a smaller screen) and delete it before any commit.

### Step 1. Audit before changing anything

Write `docs/ui-audit.md` (or a scratch file if the user does not want it committed) covering:

- Layout shell: the file that holds the nav (often `App.vue`), its global styles, sticky elements, max widths.
- Nav: every link, its route, its label source (i18n key or hard-coded), and its active-state logic.
- Top-bar residents: every component that lives in the header besides links (language switcher, profile menu, filter bar, search). Each gets a planned new home.
- Views and shared components: count of hard-coded hex colors, px values, shadows and gradients per file (a one-line grep loop is enough).
- Existing tokens: any CSS custom properties, and the de facto palette, radius, shadow and type sizes in use.
- Responsive state: every `@media` query. Note pages that overflow at 320 px.
- Behavior inventory to protect: routes, filters, modals, language switch, currency switch, keyboard paths.

Do not edit any file until the audit is written. Show the user the re-home plan for top-bar residents.

### Step 2. Plan the re-homing

For each top-bar resident, pick a home and write it in the audit:

- Profile or user menu: pinned to the sidebar bottom. Dropdown opens upward.
- Language or theme switcher: sidebar footer, above the profile.
- Global filters: a toolbar at the top of the content area, not in the sidebar. On phones, behind a "Filters" disclosure button.
- Search: top of content area or sidebar top, never dropped.

### Step 2b. Pick a visual direction with the user

If the `frontend-design` skill is available, apply its two-pass method: name the product's subject and audience, draft a compact plan (palette, type, layout, principles), check it against the generic defaults that skill lists (identical cards with one radius, ALL-CAPS eyebrow labels, gradient washes), and revise. Then ask the user through `AskUserQuestion` with two or three directions, each with an ASCII preview, a recommendation, and its strongest counter-argument. Never pick the direction silently.

### Step 3. Token layer

Copy `references/token-template.css` to `src/styles/tokens.css` and import it once from the app shell. Adjust the accent to the brand color already in use. Keep one neutral slate scale, one accent, four status colors. Every color pair used for text must meet WCAG AA (4.5:1 body, 3:1 large text and UI borders).

### Step 4. Sidebar and shell

Follow `references/sidebar-pattern.md`:

- New `AppSidebar.vue` with logo or app name, grouped nav items with inline SVG icons, clear active state, collapse-to-icons toggle (persisted, wrapped in try/catch), profile area pinned bottom.
- Three modes by width: full rail at 1280 px and up, icons-only rail from 768 to 1279 px (starts collapsed, can expand), off-canvas drawer below 768 px.
- The drawer sits behind a menu button in a slim top app bar. Escape, backdrop and route change close it, focus moves in and back out, body scroll locks.
- Keep the existing route list and label keys. Group labels may add new i18n keys in every locale file.

### Step 5. Move views onto tokens

Work view by view. Replace hard-coded colors, spacing, radius, shadows and font sizes with tokens. Apply the page patterns from `references/spacing-checklist.md`: page header, card padding, grid gaps, table density, form controls, buttons, empty, loading and error states.

### Step 6. Polish without losing usability

- Subtle 1 px borders over heavy shadows. No gradients, no glows, no emojis.
- Visible focus rings (`:focus-visible`) on every interactive element.
- Every nav item reachable and operable by keyboard. `aria-current="page"` on the active link.
- No `transition: all`. Transition named properties only.

### Step 7. Dedicated phone layout

At 320 x 600 the app is designed, not squeezed: single-column stat grids, page header stacked, tables scroll inside their card (never the page), modals full-screen sheets, tap targets at least 40 px. No horizontal page scroll at 320 px.

## Guardrails

- Presentation only. No changes to routes, API calls, data shapes, filter logic, or business rules. If a template edit needs a new prop or emit, stop and ask.
- Repo rules win. If the repo requires delegating `.vue` edits to an agent (inventory-management does: `vue-expert`), delegate every created or significantly modified `.vue` file. Give each agent a disjoint file set and the token names.
- Follow the repo's component style (`export default { setup() }`, scoped styles, unique `v-for` keys) and comment non-obvious logic.
- No new dependency (icons, UI kits, CSS frameworks) without the user's approval.
- Public repo: no credentials, private URLs or personal data in code, docs or screenshots committed.
- Never commit or push until the user says so.
- After delegated agents report, run the production build yourself. A 200 from the dev server is not proof a file compiles: in the first run four agents reported 200 while one file had a duplicate declaration that broke the build.
- Every resident of the old top bar keeps a visible home, including small text such as a subtitle. Check the re-home table against the rendered sidebar, not against the agent's report.

## Verification checklist (all required before calling it done)

- [ ] BEFORE and AFTER screenshots of every route at 1440 px and 320 x 600, shown side by side locally.
- [ ] Every nav item clicked at both widths; active state correct on each.
- [ ] Every modal opened and closed.
- [ ] Language switched to the second locale and back; currency follows if the app ties them together.
- [ ] Every global filter changed once; data updates as before.
- [ ] Sidebar collapsed and expanded; state survives a reload.
- [ ] Icons-only rail at a 1024 px width: every icon has a tooltip and an accessible name.
- [ ] Mobile drawer opened and closed by button, by Escape, by backdrop, and by navigating.
- [ ] Keyboard pass: Tab through the nav, focus ring visible, Enter navigates.
- [ ] Console checked; no new errors (list any pre-existing ones by name).
- [ ] No horizontal scroll at 320 px on any route (`document.documentElement.scrollWidth <= 320`).
- [ ] Production build passes (`npx vite build`), run after the last edit.
- [ ] Each modal opened from inside the phone drawer closes the drawer first.
- [ ] An independent review agent read the full diff for behavior changes.

## Self-update rules

- When the user names something this skill should not do, add it to Guardrails in this file in the same session.
- At the end of a run, ask the user whether to save the before and after set as an example under `examples/`.
