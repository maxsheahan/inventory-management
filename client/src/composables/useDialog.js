import { watch, nextTick, onBeforeUnmount } from 'vue'

const FOCUSABLE =
  'a[href], button:not([disabled]), select:not([disabled]), input:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'

// Open dialogs, oldest first. Only the top one reacts to Escape and Tab, so a
// dialog opened on top of another does not close or trap both at once.
const openDialogs = []

/**
 * Shared dialog behavior: move focus in on open, trap Tab inside the panel,
 * call onClose on Escape, and give focus back to the opener on close.
 *
 * isOpen: ref/computed boolean; panel: template ref of the dialog element;
 * initialFocus: optional selector inside the panel (default: first focusable);
 * shouldRestoreFocus: return false to skip handing focus back (the caller is
 * moving focus somewhere else itself); restoreTarget: optional function
 * returning the element to refocus instead of the one focused at open (Safari
 * does not focus a button on click, so the opener can be <body>).
 */
export function useDialog({
  isOpen,
  panel,
  onClose,
  initialFocus,
  shouldRestoreFocus = () => true,
  restoreTarget
}) {
  let opener = null
  let active = false
  const token = {}

  const getFocusable = () => (panel.value ? Array.from(panel.value.querySelectorAll(FOCUSABLE)) : [])

  const onKeydown = (event) => {
    if (openDialogs[openDialogs.length - 1] !== token) return
    if (event.key === 'Escape') {
      onClose()
      return
    }
    if (event.key !== 'Tab' || !panel.value) return
    const focusable = getFocusable()
    if (focusable.length === 0) {
      event.preventDefault()
      return
    }
    const first = focusable[0]
    const last = focusable[focusable.length - 1]
    // Wrap at the ends; also pull focus back in if it somehow sits outside the panel
    if (!panel.value.contains(document.activeElement)) {
      event.preventDefault()
      first.focus()
    } else if (event.shiftKey && document.activeElement === first) {
      event.preventDefault()
      last.focus()
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault()
      first.focus()
    }
  }

  const activate = () => {
    if (active) return
    active = true
    // Captured before the panel renders, so this is still the opener
    opener = document.activeElement
    openDialogs.push(token)
    document.addEventListener('keydown', onKeydown)
    nextTick(() => {
      if (!panel.value) return
      const target = (initialFocus && panel.value.querySelector(initialFocus)) || getFocusable()[0]
      if (target) {
        target.focus()
      } else {
        // Nothing focusable inside: focus the panel itself so Escape still works
        panel.value.setAttribute('tabindex', '-1')
        panel.value.focus()
      }
    })
  }

  const deactivate = (restore) => {
    if (!active) return
    active = false
    document.removeEventListener('keydown', onKeydown)
    const index = openDialogs.indexOf(token)
    if (index !== -1) openDialogs.splice(index, 1)
    const target = (restoreTarget && restoreTarget()) || opener
    opener = null
    if (restore && target && target.isConnected && typeof target.focus === 'function') {
      target.focus()
    }
  }

  watch(isOpen, (open) => (open ? activate() : deactivate(shouldRestoreFocus())), { immediate: true })

  // Unmounted while open: clean up listeners but do not steal focus
  onBeforeUnmount(() => deactivate(false))
}
