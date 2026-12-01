<template>
  <div
    class="sidebar-root"
    :class="[`mode-${mode}`, { 'is-collapsed': isCollapsed, 'is-open': drawerOpen }]"
  >
    <!-- Phone only: slim app bar that opens the drawer -->
    <header v-if="isPhone" class="app-topbar">
      <button
        ref="menuButton"
        type="button"
        class="icon-button"
        aria-controls="app-sidebar"
        :aria-expanded="drawerOpen ? 'true' : 'false'"
        :aria-label="t('nav.openMenu')"
        @click="openDrawer"
      >
        <svg viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true">
          <path d="M3.5 5.5h13M3.5 10h13M3.5 14.5h13" />
        </svg>
      </button>
      <span class="topbar-brand">{{ t('nav.companyName') }}</span>
    </header>

    <div
      v-if="isPhone && drawerOpen"
      class="sidebar-backdrop"
      aria-hidden="true"
      @click="closeDrawer()"
    ></div>

    <!-- Dialog semantics exist only while the phone drawer is open -->
    <aside
      id="app-sidebar"
      ref="panel"
      class="sidebar"
      :role="isDrawerDialog ? 'dialog' : undefined"
      :aria-modal="isDrawerDialog ? 'true' : undefined"
      :aria-label="isDrawerDialog ? t('nav.mainNav') : undefined"
    >
      <div class="sidebar-brand">
        <span class="brand-tile" aria-hidden="true">CC</span>
        <span class="brand-text" :class="{ 'visually-hidden': isCollapsed }">
          <span class="brand-name">{{ t('nav.companyName') }}</span>
          <!-- Subtitle re-homed from the old top bar under the company name -->
          <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
        </span>
        <button
          v-if="isPhone"
          type="button"
          class="icon-button close-button"
          :aria-label="t('nav.closeMenu')"
          @click="closeDrawer()"
        >
          <svg viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true">
            <path d="M5 5l10 10M15 5L5 15" />
          </svg>
        </button>
      </div>

      <nav class="sidebar-nav" :aria-label="t('nav.mainNav')">
        <div v-for="group in navGroups" :key="group.id" class="nav-group">
          <p
            :id="`nav-group-${group.id}`"
            class="nav-group-label"
            :class="{ 'visually-hidden': isCollapsed }"
          >
            {{ t(group.labelKey) }}
          </p>
          <ul class="nav-list" :aria-labelledby="`nav-group-${group.id}`">
            <li v-for="item in group.items" :key="item.to">
              <router-link
                :to="item.to"
                class="nav-item"
                :class="{ active: isActive(item.to) }"
                :title="isCollapsed ? itemTitle(item) : undefined"
              >
                <svg class="nav-icon" viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path :d="item.icon" />
                </svg>
                <span class="nav-label" :class="{ 'visually-hidden': isCollapsed }">
                  {{ itemLabel(item) }}
                </span>
                <!-- Open-item count for Today; a corner dot-count on the icon rail -->
                <template v-if="item.showCount && actionCount > 0">
                  <span class="nav-badge" aria-hidden="true">{{ actionCount }}</span>
                  <span class="visually-hidden">{{ t('nav.todayOpen', { count: actionCount }) }}</span>
                </template>
              </router-link>
            </li>
          </ul>
        </div>
      </nav>

      <div class="sidebar-footer">
        <!-- Opens the "Ask the floor" copilot; same styling as nav items -->
        <button
          ref="copilotButton"
          type="button"
          class="nav-item copilot-trigger"
          aria-haspopup="dialog"
          :aria-expanded="copilotOpen ? 'true' : 'false'"
          :aria-keyshortcuts="shortcutAria"
          :title="isCollapsed ? `${t('copilot.trigger')} (${shortcutLabel})` : undefined"
          @click="openCopilot"
        >
          <svg class="nav-icon" viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path :d="copilotIcon" />
          </svg>
          <span class="nav-label" :class="{ 'visually-hidden': isCollapsed }">
            {{ t('copilot.trigger') }}
          </span>
          <kbd v-if="!isCollapsed && !isPhone" class="shortcut-hint" aria-hidden="true">{{ shortcutLabel }}</kbd>
        </button>
        <button
          v-if="!isPhone"
          type="button"
          class="nav-item collapse-toggle"
          :aria-label="isCollapsed ? t('nav.expand') : t('nav.collapse')"
          :aria-expanded="isCollapsed ? 'false' : 'true'"
          :title="isCollapsed ? t('nav.expand') : undefined"
          @click="toggleCollapse"
        >
          <svg class="nav-icon collapse-icon" viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M12.5 5L7.5 10l5 5" />
          </svg>
          <span class="nav-label" :class="{ 'visually-hidden': isCollapsed }" aria-hidden="true">
            {{ isCollapsed ? t('nav.expand') : t('nav.collapse') }}
          </span>
        </button>
        <LanguageSwitcher :compact="isCollapsed" />
        <ProfileMenu
          :compact="isCollapsed"
          @show-profile-details="forwardProfileEvent('show-profile-details')"
          @show-tasks="forwardProfileEvent('show-tasks')"
        />
      </div>
    </aside>
  </div>
</template>

<script>
import { ref, computed, watch, nextTick, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from '../composables/useI18n'
import LanguageSwitcher from './LanguageSwitcher.vue'
import ProfileMenu from './ProfileMenu.vue'
import { useCopilot } from '../composables/useCopilot'
import { useActionQueue } from '../composables/useActionQueue'

// Icon paths for a 20x20 viewBox, stroked with currentColor
const ICONS = {
  overview: 'M3.5 3.5h5v6h-5zM11.5 3.5h5v4h-5zM11.5 10.5h5v6h-5zM3.5 12.5h5v4h-5z',
  // Calendar page with a check mark: today's decisions
  today: 'M4 5h12v11.5H4zM4 8.5h12M7.5 3v3M12.5 3v3M7.5 12.5l2 2 3.5-3.5',
  inventory: 'M3 6.5L10 3l7 3.5v7L10 17l-7-3.5zM3 6.5L10 10l7-3.5M10 10v7',
  orders: 'M6 3.5h8a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-11a1 1 0 0 1 1-1zM8 7.5h4M8 10.5h4M8 13.5h2.5',
  restocking: 'M15.5 8.5A6 6 0 0 0 4.8 6.5M4.5 3.5v3h3M4.5 11.5a6 6 0 0 0 10.7 2M15.5 16.5v-3h-3',
  demand: 'M3 15l4.5-4.5 3 3L17 6.5M12.5 6.5H17V11',
  finance: 'M3.5 6.5h13v10h-13zM3.5 6.5l9-3v3M13 11.5h1.5',
  reports: 'M4 16.5v-6M8 16.5v-12M12 16.5v-8M16 16.5v-4',
  // Speech bubble with three dots: the copilot
  copilot: 'M4.5 4h11a1.5 1.5 0 0 1 1.5 1.5v7a1.5 1.5 0 0 1-1.5 1.5H9l-3.5 3v-3h-1A1.5 1.5 0 0 1 3 12.5v-7A1.5 1.5 0 0 1 4.5 4zM7 9h.01M10 9h.01M13 9h.01'
}

// Apple platforms show the Command key; everyone else gets Ctrl
const IS_APPLE = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent)

// Single source for the nav. Routes and label keys match the old top nav exactly.
// "Reports" has no i18n key in the locale files, so it stays a literal label.
const NAV_GROUPS = [
  {
    id: 'overview',
    labelKey: 'nav.groups.overview',
    items: [
      { to: '/today', labelKey: 'nav.today', icon: ICONS.today, showCount: true },
      { to: '/', labelKey: 'nav.overview', icon: ICONS.overview }
    ]
  },
  {
    id: 'operations',
    labelKey: 'nav.groups.operations',
    items: [
      { to: '/inventory', labelKey: 'nav.inventory', icon: ICONS.inventory },
      { to: '/orders', labelKey: 'nav.orders', icon: ICONS.orders },
      { to: '/restocking', labelKey: 'nav.restocking', icon: ICONS.restocking },
      { to: '/demand', labelKey: 'nav.demandForecast', icon: ICONS.demand }
    ]
  },
  {
    id: 'finance',
    labelKey: 'nav.groups.finance',
    items: [
      { to: '/spending', labelKey: 'nav.finance', icon: ICONS.finance },
      { to: '/reports', label: 'Reports', icon: ICONS.reports }
    ]
  }
]

const DESKTOP_QUERY = '(min-width: 1280px)'
const PHONE_QUERY = '(max-width: 767px)'
const STORAGE_KEY = 'sidebar-collapsed'
const FOCUSABLE = 'a[href], button:not([disabled]), select, input, [tabindex]:not([tabindex="-1"])'

// Remember the user's expanded/collapsed choice for the full-width band only.
// Storage can throw (private mode, blocked site data), so every access is guarded.
function readCollapsed() {
  try {
    return localStorage.getItem(STORAGE_KEY) === '1'
  } catch (e) {
    return false
  }
}

function writeCollapsed(value) {
  try {
    localStorage.setItem(STORAGE_KEY, value ? '1' : '0')
  } catch (e) {
    // Non-essential preference; the sidebar still works without it
  }
}

export default {
  name: 'AppSidebar',
  components: { LanguageSwitcher, ProfileMenu },
  emits: ['show-profile-details', 'show-tasks'],
  setup(props, { emit }) {
    const { t } = useI18n()
    const route = useRoute()

    const desktopMq = window.matchMedia(DESKTOP_QUERY)
    const phoneMq = window.matchMedia(PHONE_QUERY)

    const isDesktop = ref(desktopMq.matches)
    const isPhone = ref(phoneMq.matches)
    const desktopCollapsed = ref(readCollapsed())
    // The 768-1279 band always starts as an icon rail; expanding it is not persisted
    const tabletExpanded = ref(false)
    const drawerOpen = ref(false)

    const menuButton = ref(null)
    const copilotButton = ref(null)
    const { isOpen: copilotOpen, open: openCopilotPanel } = useCopilot()
    const panel = ref(null)

    // Badge count shares state with the Today page, so it stays in sync
    const { openCount: actionCount, ensureLoaded: ensureActionsLoaded } = useActionQueue()

    const mode = computed(() => {
      if (isPhone.value) return 'phone'
      return isDesktop.value ? 'desktop' : 'tablet'
    })

    const isCollapsed = computed(() => {
      if (mode.value === 'phone') return false
      if (mode.value === 'desktop') return desktopCollapsed.value
      return !tabletExpanded.value
    })

    const isDrawerDialog = computed(() => isPhone.value && drawerOpen.value)

    const isActive = (to) => route.path === to
    const itemLabel = (item) => (item.labelKey ? t(item.labelKey) : item.label)
    // Icon-rail tooltip carries the count the hidden label would have shown
    const itemTitle = (item) =>
      item.showCount && actionCount.value > 0
        ? `${itemLabel(item)} (${actionCount.value})`
        : itemLabel(item)

    const toggleCollapse = () => {
      if (mode.value === 'desktop') {
        desktopCollapsed.value = !desktopCollapsed.value
        writeCollapsed(desktopCollapsed.value)
      } else {
        tabletExpanded.value = !tabletExpanded.value
      }
    }

    const openDrawer = () => {
      drawerOpen.value = true
    }

    const closeDrawer = ({ restoreFocus = true } = {}) => {
      if (!drawerOpen.value) return
      drawerOpen.value = false
      if (restoreFocus) {
        nextTick(() => menuButton.value?.focus())
      }
    }

    const getFocusable = () => {
      if (!panel.value) return []
      return Array.from(panel.value.querySelectorAll(FOCUSABLE))
    }

    // Escape closes the drawer; Tab wraps inside it so focus cannot fall behind the backdrop
    const onDocumentKeydown = (event) => {
      if (event.key === 'Escape') {
        closeDrawer()
        return
      }
      if (event.key !== 'Tab') return
      const focusable = getFocusable()
      if (focusable.length === 0) return
      const first = focusable[0]
      const last = focusable[focusable.length - 1]
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault()
        last.focus()
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault()
        first.focus()
      }
    }

    // Body scroll lock: remember the previous inline value so we restore, not overwrite
    let previousBodyOverflow = null
    const lockScroll = () => {
      if (previousBodyOverflow !== null) return
      previousBodyOverflow = document.body.style.overflow
      document.body.style.overflow = 'hidden'
    }
    const unlockScroll = () => {
      if (previousBodyOverflow === null) return
      document.body.style.overflow = previousBodyOverflow
      previousBodyOverflow = null
    }

    watch(drawerOpen, (open) => {
      if (open) {
        lockScroll()
        document.addEventListener('keydown', onDocumentKeydown)
        nextTick(() => {
          const firstLink = panel.value?.querySelector('.nav-item')
          firstLink?.focus()
        })
      } else {
        unlockScroll()
        document.removeEventListener('keydown', onDocumentKeydown)
      }
    })

    // Navigating from inside the drawer closes it
    watch(() => route.path, () => closeDrawer())

    // Profile menu actions open App-level modals. Close the drawer first (without
    // pulling focus back to the menu button) so the drawer's Escape handler does
    // not fight the modal sitting on top of it.
    const forwardProfileEvent = (eventName) => {
      closeDrawer({ restoreFocus: false })
      emit(eventName)
    }

    // On phones the trigger sits inside the drawer, which closes first; focus
    // then returns to the menu button, the last visible control.
    const openCopilot = () => {
      if (isPhone.value) {
        closeDrawer({ restoreFocus: false })
        openCopilotPanel(menuButton.value)
      } else {
        openCopilotPanel(copilotButton.value)
      }
    }

    const onDesktopChange = (event) => {
      isDesktop.value = event.matches
      // Entering the middle band from above always starts as an icon rail
      tabletExpanded.value = false
    }

    const onPhoneChange = (event) => {
      isPhone.value = event.matches
      tabletExpanded.value = false
      // Widening past phone width: the drawer no longer exists, so close it silently
      if (!event.matches) closeDrawer({ restoreFocus: false })
    }

    onMounted(() => {
      ensureActionsLoaded()
      desktopMq.addEventListener('change', onDesktopChange)
      phoneMq.addEventListener('change', onPhoneChange)
    })

    onUnmounted(() => {
      desktopMq.removeEventListener('change', onDesktopChange)
      phoneMq.removeEventListener('change', onPhoneChange)
      document.removeEventListener('keydown', onDocumentKeydown)
      unlockScroll()
    })

    return {
      t,
      navGroups: NAV_GROUPS,
      mode,
      isPhone,
      isCollapsed,
      isDrawerDialog,
      drawerOpen,
      menuButton,
      copilotButton,
      copilotOpen,
      copilotIcon: ICONS.copilot,
      shortcutLabel: IS_APPLE ? '\u2318K' : 'Ctrl K',
      shortcutAria: IS_APPLE ? 'Meta+K' : 'Control+K',
      openCopilot,
      panel,
      isActive,
      itemLabel,
      itemTitle,
      actionCount,
      toggleCollapse,
      openDrawer,
      closeDrawer,
      forwardProfileEvent
    }
  }
}
</script>

<style scoped>
/* Desktop and tablet: sticky full-height column in the shell grid */
.sidebar-root {
  position: sticky;
  top: 0;
  height: 100vh;
  z-index: var(--z-sidebar);
}

.sidebar {
  display: flex;
  flex-direction: column;
  height: 100%;
  width: var(--sidebar-width);
  background: var(--color-surface);
  border-right: var(--border);
  transition: width var(--duration-base) var(--ease-standard);
}

.is-collapsed .sidebar {
  width: var(--sidebar-width-collapsed);
}

/* Brand */
.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  /* min-height, not height: the subtitle may wrap to a second line (ja is longer) */
  min-height: var(--topbar-height);
  padding: var(--space-2) var(--space-4);
  border-bottom: var(--border);
  flex-shrink: 0;
}

.is-collapsed .sidebar-brand {
  justify-content: center;
  padding: 0;
}

.brand-tile {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: var(--space-8);
  height: var(--space-8);
  flex-shrink: 0;
  border-radius: var(--radius-md);
  background: var(--color-accent);
  color: var(--color-text-inverse);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
}

.brand-text {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
  line-height: var(--line-height-tight);
}

.brand-name {
  /* Wraps rather than truncates: the phone drawer loses width to its close button */
  overflow-wrap: anywhere;
}

.brand-name {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  letter-spacing: var(--letter-spacing-tight);
  color: var(--color-text);
}

.brand-subtitle {
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
}

/* Nav */
.sidebar-nav {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: var(--space-2) var(--space-3);
}

.nav-group + .nav-group {
  margin-top: var(--space-2);
}

.is-collapsed .nav-group + .nav-group {
  /* Group headings are hidden in icon mode; a divider separates groups instead */
  margin-top: var(--space-2);
  padding-top: var(--space-2);
  border-top: var(--border);
}

.nav-group-label {
  padding: var(--space-3) var(--space-3) var(--space-1);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-muted);
}

.nav-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  width: 100%;
  min-height: var(--control-height);
  padding: 0 var(--space-3);
  border: none;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-text-secondary);
  font-family: inherit;
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  text-align: left;
  text-decoration: none;
  cursor: pointer;
  transition: background-color var(--duration-fast) var(--ease-standard),
    color var(--duration-fast) var(--ease-standard);
}

.nav-item:hover {
  background: var(--color-surface-hover);
  color: var(--color-text);
}

.nav-item.active {
  background: var(--color-accent-soft);
  color: var(--color-accent-text);
}

/* 3px accent bar on the inline-start edge of the active item */
.nav-item.active::before {
  content: '';
  position: absolute;
  inset-inline-start: 0;
  top: var(--space-2);
  bottom: var(--space-2);
  width: calc(var(--border-width) * 3);
  border-radius: var(--radius-full);
  background: var(--color-accent);
}

.nav-icon {
  flex-shrink: 0;
}

.nav-badge {
  flex-shrink: 0;
  min-width: var(--space-5);
  padding: 0 calc(var(--space-1) * 1.5);
  border-radius: var(--radius-full);
  background: var(--color-surface-hover);
  color: var(--color-text-secondary);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  line-height: var(--space-5);
  text-align: center;
  font-variant-numeric: tabular-nums;
}

.nav-item.active .nav-badge {
  background: var(--color-accent);
  color: var(--color-text-inverse);
}

/* Icon rail: the count rides the icon's top-right corner */
.is-collapsed .nav-badge {
  position: absolute;
  top: calc(var(--space-1) / 2);
  right: calc(var(--space-1) / 2);
  min-width: var(--space-4);
  padding: 0 var(--space-1);
  line-height: var(--space-4);
  font-size: calc(var(--font-size-xs) * 0.85);
  background: var(--color-accent);
  color: var(--color-text-inverse);
}

.nav-label {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.is-collapsed .nav-item {
  justify-content: center;
  padding: 0;
}

/* Footer: collapse toggle, language, profile pinned to the bottom */
.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-3);
  border-top: var(--border);
  flex-shrink: 0;
}

.shortcut-hint {
  flex-shrink: 0;
  padding: 0 var(--space-1);
  border: var(--border);
  border-radius: var(--radius-sm);
  font-family: inherit;
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
}

.collapse-icon {
  transition: transform var(--duration-base) var(--ease-standard);
}

.is-collapsed .collapse-icon {
  transform: rotate(180deg);
}

/* Shared square icon button (menu, close) */
.icon-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: var(--tap-target);
  height: var(--tap-target);
  flex-shrink: 0;
  border: none;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: background-color var(--duration-fast) var(--ease-standard);
}

.icon-button:hover {
  background: var(--color-surface-hover);
  color: var(--color-text);
}

/* Phones: slim top bar plus off-canvas drawer */
.mode-phone.sidebar-root {
  height: auto;
  z-index: var(--z-topbar);
}

.app-topbar {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  height: var(--topbar-height);
  padding: 0 var(--space-2);
  background: var(--color-surface);
  border-bottom: var(--border);
}

.topbar-brand {
  min-width: 0;
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-backdrop {
  position: fixed;
  inset: 0;
  z-index: var(--z-backdrop);
  background: var(--color-backdrop);
}

.mode-phone .sidebar {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  height: 100vh;
  height: 100dvh;
  max-width: calc(100vw - var(--space-12));
  z-index: var(--z-drawer);
  transform: translateX(-100%);
  /* Hidden drawer must not be reachable by Tab; visibility flips after the slide-out */
  visibility: hidden;
  transition: transform var(--duration-base) var(--ease-standard),
    visibility 0s linear var(--duration-base);
}

.mode-phone.is-open .sidebar {
  transform: translateX(0);
  visibility: visible;
  box-shadow: var(--shadow-overlay);
  transition: transform var(--duration-base) var(--ease-standard),
    visibility 0s linear 0s;
}

.mode-phone .sidebar-brand {
  padding: 0 var(--space-2) 0 var(--space-4);
}

.close-button {
  margin-inline-start: auto;
}

.mode-phone .nav-item {
  min-height: var(--tap-target);
}
</style>
