<template>
  <div
    ref="rootEl"
    class="language-switcher"
    :class="{ compact }"
    @keydown.esc="closeAndRefocus"
    @focusout="handleFocusOut"
  >
    <button
      ref="toggleEl"
      type="button"
      class="language-button"
      aria-haspopup="true"
      :aria-expanded="isDropdownOpen ? 'true' : 'false'"
      :aria-label="compact ? localeName : undefined"
      :title="compact ? localeName : undefined"
      @click="toggleDropdown"
    >
      <svg
        width="20"
        height="20"
        viewBox="0 0 20 20"
        fill="none"
        class="globe-icon"
        aria-hidden="true"
      >
        <circle cx="10" cy="10" r="7.5" stroke="currentColor" stroke-width="1.5"/>
        <path d="M3 10H17" stroke="currentColor" stroke-width="1.5"/>
        <path d="M10 3C10 3 7.5 5.5 7.5 10C7.5 14.5 10 17 10 17" stroke="currentColor" stroke-width="1.5"/>
        <path d="M10 3C10 3 12.5 5.5 12.5 10C12.5 14.5 10 17 10 17" stroke="currentColor" stroke-width="1.5"/>
      </svg>
      <span v-if="!compact" class="language-label">{{ localeName }}</span>
      <svg
        v-if="!compact"
        class="chevron"
        :class="{ 'chevron-open': isDropdownOpen }"
        width="16"
        height="16"
        viewBox="0 0 16 16"
        fill="none"
        aria-hidden="true"
      >
        <path d="M4 6L8 10L12 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      </svg>
    </button>

    <div v-if="isDropdownOpen" class="dropdown-menu">
      <button
        v-for="locale in availableLocales"
        :key="locale"
        type="button"
        class="dropdown-item"
        :class="{ active: currentLocale === locale }"
        @click="selectLanguage(locale)"
      >
        <span class="language-name">{{ getLanguageName(locale) }}</span>
        <svg
          v-if="currentLocale === locale"
          width="18"
          height="18"
          viewBox="0 0 18 18"
          fill="none"
          class="check-icon"
          aria-hidden="true"
        >
          <path d="M4 9L7.5 12.5L14 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useI18n } from '../composables/useI18n'

// Presentational only: icon-rail mode shows the globe alone and opens the menu to the right
defineProps({
  compact: { type: Boolean, default: false }
})

const { currentLocale, setLocale, availableLocales, localeName } = useI18n()

const isDropdownOpen = ref(false)

const languageNames = {
  en: 'English',
  ja: '日本語'
}

const getLanguageName = (locale) => {
  return languageNames[locale] || locale
}

const toggleDropdown = () => {
  isDropdownOpen.value = !isDropdownOpen.value
}

const rootEl = ref(null)
const toggleEl = ref(null)

// Escape closes the menu and hands focus back to the toggle.
const closeAndRefocus = () => {
  if (!isDropdownOpen.value) return
  isDropdownOpen.value = false
  toggleEl.value?.focus()
}

// Close when focus moves to an element outside the whole menu (Tab away).
// A null relatedTarget is ignored: Safari does not focus buttons on click, so
// null does not mean "left the menu"; outside clicks are handled below.
const handleFocusOut = (event) => {
  const next = event.relatedTarget
  if (next && rootEl.value && !rootEl.value.contains(next)) {
    isDropdownOpen.value = false
  }
}

const handleOutsideClick = (event) => {
  if (rootEl.value && !rootEl.value.contains(event.target)) {
    isDropdownOpen.value = false
  }
}

onMounted(() => document.addEventListener('click', handleOutsideClick))
onBeforeUnmount(() => document.removeEventListener('click', handleOutsideClick))

const selectLanguage = (locale) => {
  setLocale(locale)
  closeAndRefocus()
}
</script>

<style scoped>
.language-switcher {
  position: relative;
}

.language-button {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  width: 100%;
  min-height: var(--control-height);
  padding: 0 var(--space-3);
  background: var(--color-surface);
  border: var(--border);
  border-radius: var(--radius-md);
  cursor: pointer;
  font-family: inherit;
  font-size: var(--font-size-base);
  color: var(--color-text);
  transition: background-color var(--duration-fast) var(--ease-standard),
    border-color var(--duration-fast) var(--ease-standard);
}

.language-button:hover {
  background: var(--color-surface-hover);
  border-color: var(--color-border-strong);
}

.compact .language-button {
  justify-content: center;
  padding: 0;
  border-color: transparent;
  background: transparent;
}

.compact .language-button:hover {
  background: var(--color-surface-hover);
}

.globe-icon {
  color: var(--color-text-secondary);
  flex-shrink: 0;
}

.language-label {
  flex: 1;
  min-width: 0;
  text-align: left;
  font-weight: var(--font-weight-medium);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.chevron {
  color: var(--color-text-muted);
  flex-shrink: 0;
  /* Points up at rest because the menu opens upward from the sidebar footer */
  transform: rotate(180deg);
  transition: transform var(--duration-base) var(--ease-standard);
}

.chevron-open {
  transform: rotate(0deg);
}

/* Opens upward from the sidebar footer */
.dropdown-menu {
  position: absolute;
  bottom: calc(100% + var(--space-2));
  left: 0;
  right: 0;
  min-width: 160px;
  padding: var(--space-1);
  background: var(--color-surface);
  border: var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-overlay);
  z-index: var(--z-dropdown);
}

/* Icon rail: open to the right of the rail, bottom-aligned with the button */
.compact .dropdown-menu {
  bottom: 0;
  left: calc(100% + var(--space-3));
  right: auto;
}

.dropdown-item {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  min-height: var(--control-height);
  padding: 0 var(--space-3);
  background: none;
  border: none;
  border-radius: var(--radius-md);
  text-align: left;
  cursor: pointer;
  font-family: inherit;
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--color-text);
  transition: background-color var(--duration-fast) var(--ease-standard);
}

.dropdown-item:hover {
  background: var(--color-surface-hover);
}

.dropdown-item.active {
  background: var(--color-accent-soft);
  color: var(--color-accent-text);
}

.language-name {
  flex: 1;
}

.check-icon {
  color: var(--color-accent-text);
  flex-shrink: 0;
}

@media (max-width: 767px) {
  .language-button,
  .dropdown-item {
    min-height: var(--tap-target);
  }
}
</style>
