<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isOpen" class="modal-overlay" @click="close">
        <div
          ref="dialogEl"
          class="modal-container tasks-modal-container"
          role="dialog"
          aria-modal="true"
          aria-labelledby="tasks-modal-title"
          @click.stop
        >
          <div class="modal-header">
            <h3 id="tasks-modal-title" class="modal-title">{{ t('tasks.title') }}</h3>
            <button class="close-button" :aria-label="t('profileDetails.close')" @click="close">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                <path d="M15 5L5 15M5 5L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>

          <div class="modal-body">
            <!-- Add Task Form -->
            <div class="task-form">
              <div class="form-row">
                <div class="form-group flex-1">
                  <label for="task-title">{{ t('tasks.taskTitle') }}</label>
                  <input
                    id="task-title"
                    v-model="newTask.title"
                    type="text"
                    :placeholder="t('tasks.taskTitlePlaceholder')"
                    class="task-input"
                    @keyup.enter="handleAddTask"
                  />
                </div>
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label for="task-priority">{{ t('tasks.priority') }}</label>
                  <select
                    id="task-priority"
                    v-model="newTask.priority"
                    class="task-select"
                  >
                    <option value="high">{{ t('priority.high') }}</option>
                    <option value="medium">{{ t('priority.medium') }}</option>
                    <option value="low">{{ t('priority.low') }}</option>
                  </select>
                </div>

                <div class="form-group">
                  <label for="task-due-date">{{ t('tasks.dueDate') }}</label>
                  <input
                    id="task-due-date"
                    v-model="newTask.dueDate"
                    type="date"
                    class="task-input"
                  />
                </div>

                <div class="form-group-btn">
                  <button @click="handleAddTask" class="task-add-btn" :disabled="!newTask.title.trim() || !newTask.dueDate">
                    {{ t('tasks.addTask') }}
                  </button>
                </div>
              </div>
            </div>

            <!-- Inline save/load failure; role="alert" so screen readers announce it -->
            <div v-if="error" class="task-error" role="alert">{{ error }}</div>

            <div class="tasks-divider"></div>

            <!-- Tasks List -->
            <div v-if="sortedTasks.length === 0" class="no-tasks">
              {{ t('tasks.noTasks') }}
            </div>

            <div v-else class="tasks-list">
              <div
                v-for="task in sortedTasks"
                :key="task.id"
                class="task-item"
                :class="[`priority-${task.priority}`, { completed: task.status === 'completed' }]"
              >
                <div class="task-header">
                  <!-- Label wraps checkbox and title so clicking the title toggles it natively -->
                  <label class="task-check-title">
                    <input
                      type="checkbox"
                      :checked="task.status === 'completed'"
                      @change="handleToggle($event, task)"
                      class="task-checkbox"
                    />
                    <span class="task-title">{{ task.title }}</span>
                  </label>
                  <button
                    type="button"
                    @click="$emit('delete-task', task.id)"
                    class="task-delete-btn"
                    :title="t('tasks.deleteTask', { title: task.title })"
                    :aria-label="t('tasks.deleteTask', { title: task.title })"
                  >
                    ×
                  </button>
                </div>

                <div class="task-footer">
                  <span class="priority-badge" :class="task.priority">
                    {{ translatePriority(task.priority) }}
                  </span>
                  <div class="task-due-date">
                    <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
                      <rect x="2" y="3" width="10" height="9" rx="1" stroke="currentColor" stroke-width="1.2"/>
                      <path d="M4.5 1.5V4.5M9.5 1.5V4.5M2 6H12" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/>
                    </svg>
                    {{ formatDueDate(task.dueDate) }}
                  </div>
                  <span class="status-badge" :class="getStatusClass(task.dueDate, task.status)">
                    {{ getStatusText(task.dueDate, task.status) }}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div class="modal-footer">
            <button class="btn-secondary" @click="close">{{ t('profileDetails.close') }}</button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script>
import { ref, computed } from 'vue'
import { useI18n } from '../composables/useI18n'
import { useDialog } from '../composables/useDialog'

export default {
  name: 'TasksModal',
  props: {
    isOpen: {
      type: Boolean,
      required: true
    },
    tasks: {
      type: Array,
      default: () => []
    },
    // Translated failure message from the parent; empty when there is none
    error: {
      type: String,
      default: ''
    }
  },
  emits: ['close', 'add-task', 'delete-task', 'toggle-task'],
  setup(props, { emit }) {
    const { t, currentLocale } = useI18n()
    const newTask = ref({
      title: '',
      priority: 'medium',
      dueDate: ''
    })

    // Focus trap, Escape to close, focus restored to the opener
    const dialogEl = ref(null)
    useDialog({
      isOpen: computed(() => props.isOpen),
      panel: dialogEl,
      onClose: () => emit('close'),
      initialFocus: '#task-title'
    })

    const sortedTasks = computed(() => {
      // Don't sort - just return tasks in their current order (newest first)
      return [...props.tasks]
    })

    const close = () => {
      emit('close')
    }

    // The parent reports the save result through the callback, so the form is
    // cleared only after the task was actually saved.
    const handleAddTask = () => {
      if (newTask.value.title.trim() && newTask.value.dueDate) {
        emit('add-task', {
          title: newTask.value.title.trim(),
          priority: newTask.value.priority,
          dueDate: newTask.value.dueDate
        }, (saved) => {
          if (!saved) return
          newTask.value = {
            title: '',
            priority: 'medium',
            dueDate: ''
          }
        })
      }
    }

    // Put the box back to the saved state, then let the data decide: if the save
    // fails the box stays unchanged; if it succeeds the re-render checks it.
    const handleToggle = (event, task) => {
      event.target.checked = task.status === 'completed'
      emit('toggle-task', task.id)
    }

    const formatDueDate = (dateString) => {
      const date = new Date(dateString)
      const today = new Date()
      today.setHours(0, 0, 0, 0)
      const dueDate = new Date(date)
      dueDate.setHours(0, 0, 0, 0)

      const diffTime = dueDate - today
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))

      const isJapanese = currentLocale.value === 'ja'

      if (diffDays === 0) return isJapanese ? '今日' : 'today'
      if (diffDays === 1) return isJapanese ? '明日' : 'tomorrow'
      if (diffDays === -1) return isJapanese ? '昨日' : 'yesterday'
      if (diffDays < 0) return isJapanese ? `${Math.abs(diffDays)}日前` : `${Math.abs(diffDays)} days ago`
      if (diffDays < 7) return isJapanese ? `${diffDays}日後` : `in ${diffDays} days`

      const locale = isJapanese ? 'ja-JP' : 'en-US'
      return date.toLocaleDateString(locale, {
        month: 'short',
        day: 'numeric',
        year: date.getFullYear() !== today.getFullYear() ? 'numeric' : undefined
      })
    }

    const getStatusClass = (dueDate, status) => {
      if (status === 'completed') return 'completed'

      const today = new Date()
      today.setHours(0, 0, 0, 0)
      const due = new Date(dueDate)
      due.setHours(0, 0, 0, 0)

      const diffTime = due - today
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))

      if (diffDays < 0) return 'overdue'
      if (diffDays <= 1) return 'urgent'
      return 'upcoming'
    }

    const getStatusText = (dueDate, status) => {
      const isJapanese = currentLocale.value === 'ja'

      if (status === 'completed') return isJapanese ? '完了' : 'Completed'

      const statusClass = getStatusClass(dueDate, status)
      if (statusClass === 'overdue') return isJapanese ? '期限超過' : 'Overdue'
      if (statusClass === 'urgent') return isJapanese ? 'もうすぐ期限' : 'Due Soon'
      return isJapanese ? '予定' : 'Upcoming'
    }

    const translatePriority = (priority) => {
      const priorityMap = {
        'high': t('priority.high'),
        'medium': t('priority.medium'),
        'low': t('priority.low')
      }
      return priorityMap[priority] || priority
    }

    return {
      t,
      dialogEl,
      newTask,
      sortedTasks,
      close,
      handleAddTask,
      handleToggle,
      formatDueDate,
      getStatusClass,
      getStatusText,
      translatePriority
    }
  }
}
</script>

<style scoped>
/*
 * Presentation only: every value comes from src/styles/tokens.css, except the
 * overlay scrim (slate-900 at 45%, specified by the spacing checklist) and
 * fixed component dimensions noted inline.
 */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: var(--color-backdrop);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: var(--z-modal);
  padding: var(--space-4);
}

/* Flex column: header and footer stay put, only .modal-body scrolls */
.modal-container {
  background: var(--color-surface);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-overlay);
  max-width: 700px; /* existing per-modal width, kept */
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  font-family: var(--font-sans);
  color: var(--color-text);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
  padding: var(--space-4) var(--space-6);
  border-bottom: var(--border);
  background: var(--color-surface);
  flex-shrink: 0;
}

.modal-title {
  margin: 0;
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-tight);
  letter-spacing: var(--letter-spacing-tight);
  color: var(--color-text);
  min-width: 0;
  overflow-wrap: anywhere;
}

.close-button {
  width: var(--control-height);
  height: var(--control-height);
  padding: 0;
  margin-right: calc(var(--space-2) * -1); /* optically align the icon with the body edge */
  background: transparent;
  border: none;
  border-radius: var(--radius-md);
  color: var(--color-text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background-color var(--duration-fast) var(--ease-standard),
    color var(--duration-fast) var(--ease-standard);
}

.close-button:hover {
  background: var(--color-surface-hover);
  color: var(--color-text);
}

.close-button:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

/* min-height: 0 lets the flex child shrink so overflow-y actually scrolls */
.modal-body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overscroll-behavior: contain;
  padding: var(--space-6);
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--space-3);
  padding: var(--space-4) var(--space-6);
  border-top: var(--border);
  flex-shrink: 0;
}

.btn-secondary {
  height: var(--control-height);
  padding: 0 var(--space-4);
  background: var(--color-surface);
  border: var(--border);
  border-radius: var(--radius-md);
  font-family: inherit;
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--color-text);
  cursor: pointer;
  transition: background-color var(--duration-fast) var(--ease-standard),
    border-color var(--duration-fast) var(--ease-standard);
}

.btn-secondary:hover {
  background: var(--color-surface-hover);
  border-color: var(--color-border-strong);
}

.btn-secondary:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

/* Tasks modal is wider than the 700px base */
.tasks-modal-container {
  max-width: 900px;
}

/* Task Form */
.task-form {
  padding: var(--space-5);
  margin-bottom: var(--space-6);
  background: var(--color-surface-muted);
  border: var(--border);
  border-radius: var(--radius-lg);
}

.form-row {
  display: flex;
  gap: var(--space-4);
  margin-bottom: var(--space-4);
}

.form-row:last-child {
  margin-bottom: 0;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  flex: 1;
  min-width: 0;
}

.form-group.flex-1 {
  flex: 1;
}

.form-group-btn {
  display: flex;
  align-items: flex-end;
}

.task-form label {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-secondary);
}

.task-input,
.task-select {
  width: 100%;
  height: var(--control-height);
  padding: 0 var(--space-3);
  background: var(--color-surface);
  border: var(--border-width) solid var(--color-border-control);
  border-radius: var(--radius-md);
  font-family: inherit;
  font-size: var(--font-size-base);
  color: var(--color-text);
  transition: border-color var(--duration-fast) var(--ease-standard),
    box-shadow var(--duration-fast) var(--ease-standard);
}

.task-input::placeholder {
  color: var(--color-text-muted);
}

.task-input:focus-visible,
.task-select:focus-visible {
  outline: none;
  border-color: var(--color-accent);
  box-shadow: var(--focus-ring);
}

.task-select {
  cursor: pointer;
}

/* Primary action: solid accent replaces the old purple gradient and hover lift */
.task-add-btn {
  height: var(--control-height);
  padding: 0 var(--space-4);
  background: var(--color-accent);
  color: var(--color-text-inverse);
  border: none;
  border-radius: var(--radius-md);
  font-family: inherit;
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  cursor: pointer;
  white-space: nowrap;
  transition: background-color var(--duration-fast) var(--ease-standard);
}

.task-add-btn:hover:not(:disabled) {
  background: var(--color-accent-hover);
}

.task-add-btn:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.task-add-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.task-error {
  margin-bottom: var(--space-4);
  padding: var(--space-3) var(--space-4);
  background: var(--color-danger-soft);
  border: 1px solid var(--color-danger);
  border-radius: var(--radius-md);
  color: var(--color-danger-strong);
  font-size: var(--font-size-sm);
}

.tasks-divider {
  height: var(--border-width);
  margin: var(--space-6) 0;
  background: var(--color-border);
}

.no-tasks {
  padding: var(--space-10) var(--space-4);
  text-align: center;
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
}

.tasks-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.task-item {
  padding: var(--space-3) var(--space-4);
  background: var(--color-surface);
  border: var(--border);
  border-radius: var(--radius-lg);
  transition: border-color var(--duration-fast) var(--ease-standard);
}

.task-item:hover {
  border-color: var(--color-border-strong);
}

/* Left edge carries priority (status meaning), so it stays colored; 3px is a fixed rule width */
.task-item.priority-high {
  border-left: 3px solid var(--color-danger);
}

.task-item.priority-medium {
  border-left: 3px solid var(--color-warning);
}

.task-item.priority-low {
  border-left: 3px solid var(--color-info);
}

.task-item.completed {
  opacity: 0.6;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-3);
  margin-bottom: var(--space-2);
}

.task-check-title {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  flex: 1;
  min-width: 0;
}

/* 18px native checkbox: fixed control size */
.task-checkbox {
  width: 18px;
  height: 18px;
  margin: 0;
  cursor: pointer;
  accent-color: var(--color-accent);
  flex-shrink: 0;
}

.task-checkbox:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
  border-radius: var(--radius-sm);
}

.task-title {
  flex: 1;
  min-width: 0;
  cursor: pointer;
  user-select: none;
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  line-height: var(--line-height-base);
  color: var(--color-text);
  overflow-wrap: anywhere;
}

.task-item.completed .task-title {
  text-decoration: line-through;
  color: var(--color-text-muted);
}

/* Ghost button: the red fill read as an alarm on every row; danger shows on hover only */
.task-delete-btn {
  width: var(--control-height-sm);
  height: var(--control-height-sm);
  padding: 0;
  background: transparent;
  border: none;
  border-radius: var(--radius-md);
  color: var(--color-text-muted);
  font-family: inherit;
  font-size: var(--font-size-lg);
  line-height: 1;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background-color var(--duration-fast) var(--ease-standard),
    color var(--duration-fast) var(--ease-standard);
}

.task-delete-btn:hover {
  background: var(--color-danger-soft);
  color: var(--color-danger-strong);
}

.task-delete-btn:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.task-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2) var(--space-3);
  padding-left: calc(18px + var(--space-3)); /* align with the title, past the checkbox */
}

.task-due-date {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  font-variant-numeric: tabular-nums;
}

.task-due-date svg {
  color: var(--color-text-muted);
}

.status-badge {
  margin-left: auto;
}

.priority-badge {
  display: inline-block;
  padding: 2px var(--space-2); /* 2px vertical per the badge spec */
  border-radius: var(--radius-sm);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  line-height: var(--line-height-base);
  white-space: nowrap;
  flex-shrink: 0;
}

.priority-badge::first-letter {
  text-transform: uppercase;
}

.priority-badge.high {
  background: var(--color-danger-soft);
  color: var(--color-danger-strong);
}

.priority-badge.medium {
  background: var(--color-warning-soft);
  color: var(--color-warning-strong);
}

.priority-badge.low {
  background: var(--color-info-soft);
  color: var(--color-info-strong);
}

.status-badge {
  display: inline-block;
  padding: 2px var(--space-2); /* 2px vertical per the badge spec */
  border-radius: var(--radius-sm);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  line-height: var(--line-height-base);
  white-space: nowrap;
  flex-shrink: 0;
}

.status-badge::first-letter {
  text-transform: uppercase;
}

.status-badge.overdue {
  background: var(--color-danger-soft);
  color: var(--color-danger-strong);
}

.status-badge.urgent {
  background: var(--color-warning-soft);
  color: var(--color-warning-strong);
}

.status-badge.upcoming {
  background: var(--color-info-soft);
  color: var(--color-info-strong);
}

.status-badge.completed {
  background: var(--color-success-soft);
  color: var(--color-success-strong);
}

/* Modal transition animations (durations drop to 0 under reduced motion via tokens) */
.modal-enter-active,
.modal-leave-active {
  transition: opacity var(--duration-base) var(--ease-standard);
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .modal-container,
.modal-leave-active .modal-container {
  transition: transform var(--duration-base) var(--ease-standard);
}

.modal-enter-from .modal-container,
.modal-leave-to .modal-container {
  transform: scale(0.97);
}

/*
 * Phones: the panel becomes a bottom sheet. Full width, at most the dynamic
 * viewport height (100vh first as a fallback for browsers without dvh),
 * rounded top corners only. The header stays reachable because only
 * .modal-body scrolls inside the flex column.
 */
@media (max-width: 767px) {
  .modal-overlay {
    padding: 0;
    align-items: flex-end;
  }

  .modal-container {
    max-width: 100%;
    width: 100%;
    max-height: 100vh;
    max-height: 100dvh;
    border-radius: var(--radius-xl) var(--radius-xl) 0 0;
  }

  .modal-header {
    padding: var(--space-2) var(--space-2) var(--space-2) var(--space-4);
  }

  .close-button {
    width: var(--tap-target);
    height: var(--tap-target);
    margin-right: 0;
  }

  .modal-body {
    padding: var(--space-4);
  }

  /* Clear the iPhone home indicator */
  .modal-footer {
    padding: var(--space-3) var(--space-4) calc(var(--space-3) + env(safe-area-inset-bottom));
  }

  .modal-footer .btn-secondary {
    flex: 1;
    height: var(--tap-target);
  }

  /* Sheet slides up instead of scaling */
  .modal-enter-from .modal-container,
  .modal-leave-to .modal-container {
    transform: translateY(var(--space-6));
  }

  .task-form {
    padding: var(--space-4);
  }

  /* Form stacks to one column; Add spans the full width */
  .form-row {
    flex-direction: column;
    gap: var(--space-3);
  }

  .form-group-btn,
  .task-add-btn {
    width: 100%;
  }

  /*
   * 16px (--font-size-md) inputs stop iOS Safari from zooming the page on
   * focus; heights grow to the 44px tap target.
   */
  .task-input,
  .task-select {
    height: var(--tap-target);
    font-size: var(--font-size-md);
  }

  .task-add-btn {
    height: var(--tap-target);
  }

  .task-item {
    padding: var(--space-2) var(--space-2) var(--space-3) var(--space-3);
  }

  /* Bigger checkbox and delete target for thumbs */
  .task-checkbox {
    width: 22px;
    height: 22px;
  }

  .task-delete-btn {
    width: var(--tap-target);
    height: var(--tap-target);
  }

  .task-footer {
    padding-left: calc(22px + var(--space-3));
  }
}
</style>
