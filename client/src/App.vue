<template>
  <div class="app app-shell">
    <AppSidebar
      @show-profile-details="showProfileDetails = true"
      @show-tasks="showTasks = true"
    />
    <div class="app-main">
      <FilterBar />
      <main class="main-content">
        <router-view />
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      :error="taskError"
      @close="closeTasks"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import AppSidebar from './components/AppSidebar.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
// Design tokens: imported once here so every view and component can use var(--token)
import './styles/tokens.css'

export default {
  name: 'App',
  components: {
    AppSidebar,
    FilterBar,
    ProfileDetailsModal,
    TasksModal
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    // Translated message for the last failed task action, shown inside TasksModal
    const taskError = ref('')

    // Closing the modal drops any stale task error
    const closeTasks = () => {
      showTasks.value = false
      taskError.value = ''
    }

    // The task handlers below return true on success and false on failure, and
    // set taskError on failure, so the modal can react (e.g. keep the form filled).
    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
        return true
      } catch (err) {
        console.error('Failed to load tasks:', err)
        taskError.value = t('tasks.errors.load')
        return false
      }
    }

    // `done` lets the modal learn the result of an add (emits cannot return values)
    const addTask = async (taskData, done) => {
      taskError.value = ''
      let saved = false
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
        saved = true
      } catch (err) {
        console.error('Failed to add task:', err)
        taskError.value = t('tasks.errors.add')
      }
      if (typeof done === 'function') done(saved)
      return saved
    }

    const deleteTask = async (taskId) => {
      taskError.value = ''
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
        return true
      } catch (err) {
        console.error('Failed to delete task:', err)
        taskError.value = t('tasks.errors.delete')
        return false
      }
    }

    const toggleTask = async (taskId) => {
      taskError.value = ''
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
        return true
      } catch (err) {
        console.error('Failed to toggle task:', err)
        taskError.value = t('tasks.errors.toggle')
        return false
      }
    }

    onMounted(loadTasks)

    return {
      t,
      showProfileDetails,
      showTasks,
      tasks,
      taskError,
      closeTasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
/*
 * Global stylesheet. Every view relies on these class names (page-header,
 * stats-grid, stat-card, card, table, badge, loading, error), so the names stay
 * and only their styling moves onto the tokens in ./styles/tokens.css.
 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-sans);
  font-size: var(--font-size-base);
  line-height: var(--line-height-base);
  background: var(--color-bg);
  color: var(--color-text);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* One visible focus ring for every interactive element */
:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

/* Utility: hide visually, keep in the accessibility tree */
.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

/* App shell: sidebar column + main column */
.app-shell {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  min-height: 100vh;
}

.app-main {
  /* min-width: 0 lets wide tables scroll inside their card instead of widening the page */
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.main-content {
  flex: 1;
  width: 100%;
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: var(--page-padding-y) var(--page-padding-x);
}

/* Phones: the sidebar becomes a top bar row plus an off-canvas drawer */
@media (max-width: 767px) {
  .app-shell {
    grid-template-columns: minmax(0, 1fr);
    grid-template-rows: auto 1fr;
  }
}

/* Page header */
.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-tight);
  letter-spacing: var(--letter-spacing-tight);
  color: var(--color-text);
  margin-bottom: var(--space-1);
}

.page-header p {
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
}

/* KPI / stat cards */
.stats-grid {
  display: grid;
  /* 200px floor lets four stat cards share a row beside the icon rail at 1024px */
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-4);
  margin-bottom: var(--space-6);
}

.stat-card {
  background: var(--color-surface);
  padding: var(--space-5);
  border-radius: var(--radius-lg);
  border: var(--border);
}

.stat-label {
  color: var(--color-text-secondary);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  margin-bottom: var(--space-2);
}

.stat-value {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-tight);
  letter-spacing: var(--letter-spacing-tight);
  color: var(--color-text);
  font-variant-numeric: tabular-nums;
}

.stat-card.warning .stat-value {
  color: var(--color-warning-strong);
}

.stat-card.success .stat-value {
  color: var(--color-success-strong);
}

.stat-card.danger .stat-value {
  color: var(--color-danger-strong);
}

.stat-card.info .stat-value {
  color: var(--color-info-strong);
}

/* Cards */
.card {
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  padding: var(--space-5);
  border: var(--border);
  margin-bottom: var(--space-6);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-2) var(--space-4);
  margin-bottom: var(--space-4);
}

.card-title {
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-tight);
  color: var(--color-text);
}

/* Tables: the container scrolls, the page never does */
.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: var(--color-surface-muted);
  border-top: var(--border);
  border-bottom: var(--border);
}

th {
  text-align: left;
  padding: var(--space-2) var(--space-3);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-secondary);
  font-size: var(--font-size-xs);
  white-space: nowrap;
}

td {
  padding: var(--space-2) var(--space-3);
  border-top: var(--border);
  color: var(--color-text);
  font-size: var(--font-size-sm);
  font-variant-numeric: tabular-nums;
}

/* First column holds IDs and SKUs (ORD-2025-0004, TMP-201): keep them on one
   line; the table already scrolls inside its card when space runs out */
td:first-child {
  white-space: nowrap;
}

/* Badges: soft background plus the -strong text shade of the same status */
.badge {
  display: inline-block;
  padding: calc(var(--space-1) / 2) var(--space-2);
  border-radius: var(--radius-sm);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  line-height: var(--line-height-base);
  white-space: nowrap;
}

.badge.success,
.badge.increasing {
  background: var(--color-success-soft);
  color: var(--color-success-strong);
}

.badge.warning,
.badge.medium {
  background: var(--color-warning-soft);
  color: var(--color-warning-strong);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--color-danger-soft);
  color: var(--color-danger-strong);
}

.badge.info,
.badge.low {
  background: var(--color-info-soft);
  color: var(--color-info-strong);
}

.badge.stable {
  background: var(--color-surface-hover);
  color: var(--color-text-secondary);
}

/* Loading, error */
.loading {
  text-align: center;
  padding: var(--space-12) var(--space-4);
  color: var(--color-text-muted);
  font-size: var(--font-size-base);
}

.error {
  background: var(--color-danger-soft);
  border: var(--border-width) solid var(--color-danger-soft);
  color: var(--color-danger-strong);
  padding: var(--space-4);
  border-radius: var(--radius-md);
  margin: var(--space-4) 0;
  font-size: var(--font-size-base);
}

@media (max-width: 767px) {
  .card,
  .stat-card {
    padding: var(--space-4);
  }

  .stats-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
