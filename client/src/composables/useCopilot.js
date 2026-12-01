import { ref, readonly } from 'vue'

// Module-level state: one copilot panel for the whole app, opened from the
// sidebar trigger or the Cmd-K / Ctrl-K shortcut. The conversation lives here
// too, so closing and reopening the panel keeps the thread.
const isOpen = ref(false)
const messages = ref([])
// A question handed over by another page (Today's "Plan transfer"). The panel
// sends it as soon as it is open and idle, then clears it.
const pendingQuestion = ref(null)

// The element to hand focus back to when the panel closes
let returnFocusTo = null
let nextMessageId = 1

export function useCopilot() {
  const open = (trigger = null) => {
    if (isOpen.value) return
    returnFocusTo = trigger || document.activeElement
    isOpen.value = true
  }

  const close = () => {
    if (!isOpen.value) return
    isOpen.value = false
    const target = returnFocusTo
    returnFocusTo = null
    // The trigger may have been unmounted or hidden meanwhile (phone drawer)
    if (target && typeof target.focus === 'function' && target.isConnected) {
      target.focus()
    }
  }

  const toggle = (trigger = null) => {
    if (isOpen.value) close()
    else open(trigger)
  }

  const newMessageId = () => `msg-${nextMessageId++}`

  // Open the panel and queue a prepared question for it to send
  const ask = (question, trigger = null) => {
    const text = String(question || '').trim()
    if (!text) return
    pendingQuestion.value = text
    open(trigger)
  }

  // Read-and-clear, so a queued question is sent exactly once
  const takePendingQuestion = () => {
    const text = pendingQuestion.value
    pendingQuestion.value = null
    return text
  }

  return {
    isOpen: readonly(isOpen),
    messages,
    open,
    close,
    toggle,
    ask,
    pendingQuestion: readonly(pendingQuestion),
    takePendingQuestion,
    newMessageId
  }
}
