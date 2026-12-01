<template>
  <div
    ref="rootEl"
    class="profile-menu"
    :class="{ compact }"
    @keydown.esc="closeAndRefocus"
    @focusout="handleFocusOut"
  >
    <button
      ref="toggleEl"
      type="button"
      class="profile-button"
      aria-haspopup="true"
      :aria-expanded="isDropdownOpen ? 'true' : 'false'"
      :aria-label="compact ? currentUser.name : undefined"
      :title="compact ? currentUser.name : undefined"
      @click="toggleDropdown"
    >
      <div class="avatar" aria-hidden="true">
        {{ getInitials(currentUser.name) }}
      </div>
      <span v-if="!compact" class="profile-name">{{ currentUser.name }}</span>
      <svg
        v-if="!compact"
        aria-hidden="true"
        class="chevron"
        :class="{ 'chevron-open': isDropdownOpen }"
        width="16"
        height="16"
        viewBox="0 0 16 16"
        fill="none"
      >
        <path d="M4 6L8 10L12 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      </svg>
    </button>

    <div v-if="isDropdownOpen" class="dropdown-menu">
      <div class="dropdown-header">
        <div class="avatar-large" aria-hidden="true">
          {{ getInitials(currentUser.name) }}
        </div>
        <div class="user-info">
          <div class="user-name">{{ currentUser.name }}</div>
          <div class="user-email">{{ currentUser.email }}</div>
        </div>
      </div>

      <div class="dropdown-divider"></div>

      <button
        type="button"
        class="dropdown-item"
        @click="showProfileDetails"
      >
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
          <path d="M9 9C10.6569 9 12 7.65685 12 6C12 4.34315 10.6569 3 9 3C7.34315 3 6 4.34315 6 6C6 7.65685 7.34315 9 9 9Z" stroke="currentColor" stroke-width="1.5"/>
          <path d="M15 15C15 12.7909 12.3137 11 9 11C5.68629 11 3 12.7909 3 15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
        {{ t('profile.profileDetails') }}
      </button>

      <button
        type="button"
        class="dropdown-item"
        @click="showTasks"
      >
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
          <path d="M15 3H3C2.44772 3 2 3.44772 2 4V14C2 14.5523 2.44772 15 3 15H15C15.5523 15 16 14.5523 16 14V4C16 3.44772 15.5523 3 15 3Z" stroke="currentColor" stroke-width="1.5"/>
          <path d="M6 7L8 9L12 5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        {{ t('profile.myTasks') }}
        <span v-if="pendingTaskCount > 0" class="task-badge">{{ pendingTaskCount }}</span>
      </button>

      <div class="dropdown-divider"></div>

      <button
        type="button"
        class="dropdown-item logout"
        @click="handleLogout"
      >
        <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
          <path d="M7 15H4C3.44772 15 3 14.5523 3 14V4C3 3.44772 3.44772 3 4 3H7" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          <path d="M11 12L15 9M15 9L11 6M15 9H7" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        {{ t('profile.logout') }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useAuth } from '../composables/useAuth'
import { useI18n } from '../composables/useI18n'

// Presentational only: icon-rail mode shows the avatar alone and opens the menu to the right
defineProps({
  compact: { type: Boolean, default: false }
})

const { currentUser, logout, getInitials } = useAuth()
const { t } = useI18n()

const isDropdownOpen = ref(false)
const emit = defineEmits(['show-profile-details', 'show-tasks'])

const pendingTaskCount = computed(() => {
  return currentUser.value.tasks.filter(task => task.status === 'pending').length
})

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

// The clicked item is removed with the menu, so focus returns to the toggle
// first; a dialog opened from here then restores focus to a live element.
const showProfileDetails = () => {
  closeAndRefocus()
  emit('show-profile-details')
}

const showTasks = () => {
  closeAndRefocus()
  emit('show-tasks')
}

const handleLogout = () => {
  closeAndRefocus()
  logout()
}
</script>

<style scoped>
.profile-menu {
  position: relative;
}

.profile-button {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  width: 100%;
  min-height: var(--control-height);
  padding: var(--space-1) var(--space-2);
  background: transparent;
  border: var(--border-width) solid transparent;
  border-radius: var(--radius-md);
  cursor: pointer;
  font-family: inherit;
  text-align: left;
  transition: background-color var(--duration-fast) var(--ease-standard);
}

.profile-button:hover {
  background: var(--color-surface-hover);
}

.compact .profile-button {
  justify-content: center;
  padding: var(--space-1) 0;
}

.avatar {
  width: var(--space-8);
  height: var(--space-8);
  flex-shrink: 0;
  border-radius: var(--radius-full);
  background: var(--color-accent);
  color: var(--color-text-inverse);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-xs);
}

.profile-name {
  flex: 1;
  min-width: 0;
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--color-text);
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

/* Opens upward from the bottom of the sidebar */
.dropdown-menu {
  position: absolute;
  bottom: calc(100% + var(--space-2));
  left: 0;
  width: 280px;
  max-width: calc(100vw - var(--space-8));
  padding: var(--space-1) 0;
  background: var(--color-surface);
  border: var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-overlay);
  z-index: var(--z-dropdown);
  overflow: hidden;
}

/* Icon rail: open to the right of the rail, bottom-aligned with the avatar */
.compact .dropdown-menu {
  bottom: 0;
  left: calc(100% + var(--space-3));
}

.dropdown-header {
  padding: var(--space-3) var(--space-4);
  display: flex;
  gap: var(--space-3);
  align-items: center;
}

.avatar-large {
  width: var(--space-10);
  height: var(--space-10);
  border-radius: var(--radius-full);
  background: var(--color-accent);
  color: var(--color-text-inverse);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-base);
  flex-shrink: 0;
}

.user-info {
  flex: 1;
  min-width: 0;
}

.user-name {
  font-weight: var(--font-weight-semibold);
  color: var(--color-text);
  font-size: var(--font-size-base);
}

.user-email {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dropdown-divider {
  height: var(--border-width);
  background: var(--color-border);
  margin: var(--space-1) 0;
}

.dropdown-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-height: var(--control-height);
  padding: 0 var(--space-4);
  background: none;
  border: none;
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

.dropdown-item svg {
  color: var(--color-text-secondary);
  flex-shrink: 0;
}

.dropdown-item.logout,
.dropdown-item.logout svg {
  color: var(--color-danger-strong);
}

.dropdown-item.logout:hover {
  background: var(--color-danger-soft);
}

.task-badge {
  margin-left: auto;
  background: var(--color-accent);
  color: var(--color-text-inverse);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
  font-variant-numeric: tabular-nums;
  padding: 0 var(--space-2);
  border-radius: var(--radius-full);
  min-width: var(--space-5);
  text-align: center;
}

@media (max-width: 767px) {
  .profile-button,
  .dropdown-item {
    min-height: var(--tap-target);
  }

  /* Inside the phone drawer the menu stays within the drawer's width */
  .dropdown-menu {
    width: auto;
    right: 0;
  }
}
</style>
