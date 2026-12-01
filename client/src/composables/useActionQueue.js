import { ref, computed } from 'vue'
import { api } from '../api'

// Module-level state: the Today page and the sidebar badge read the same queue,
// so marking an item done or reloading after an order updates both at once.
const DONE_STORAGE_KEY = 'today-done-ids'

const items = ref([])
const asOf = ref(null)
const loading = ref(false)
const loaded = ref(false)
const error = ref(null)
const doneIds = ref(readDoneIds())

// "Done" is a per-viewer preference. Storage can throw (private mode, blocked
// site data) or hold junk, so every access is guarded and falls back to empty.
function readDoneIds() {
  try {
    const parsed = JSON.parse(localStorage.getItem(DONE_STORAGE_KEY) || '[]')
    return Array.isArray(parsed) ? parsed.filter((id) => typeof id === 'string') : []
  } catch (e) {
    return []
  }
}

function writeDoneIds(ids) {
  try {
    localStorage.setItem(DONE_STORAGE_KEY, JSON.stringify(ids))
  } catch (e) {
    // Non-essential: the item still hides for this session
  }
}

// Only one request in flight; a second caller shares it
let inflight = null

export function useActionQueue() {
  const load = () => {
    if (inflight) return inflight
    loading.value = true
    error.value = null
    inflight = api
      .getActions()
      .then((data) => {
        items.value = Array.isArray(data?.items) ? data.items : []
        asOf.value = data?.as_of || null
        loaded.value = true
      })
      .catch((err) => {
        console.error('Failed to load action queue:', err)
        error.value = err
      })
      .finally(() => {
        loading.value = false
        inflight = null
      })
    return inflight
  }

  // Sidebar: fetch once for the badge, never refetch on every mount
  const ensureLoaded = () => (loaded.value || inflight ? inflight : load())

  const doneSet = computed(() => new Set(doneIds.value))
  const openItems = computed(() => items.value.filter((item) => !doneSet.value.has(item.id)))
  const doneItems = computed(() => items.value.filter((item) => doneSet.value.has(item.id)))
  const openCount = computed(() => openItems.value.length)

  const markDone = (id) => {
    if (doneSet.value.has(id)) return
    doneIds.value = [...doneIds.value, id]
    writeDoneIds(doneIds.value)
  }

  const restore = (id) => {
    doneIds.value = doneIds.value.filter((existing) => existing !== id)
    writeDoneIds(doneIds.value)
  }

  return {
    items,
    asOf,
    loading,
    loaded,
    error,
    openItems,
    doneItems,
    openCount,
    load,
    ensureLoaded,
    markDone,
    restore
  }
}
