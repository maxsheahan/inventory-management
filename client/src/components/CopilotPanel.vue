<template>
  <transition name="copilot-slide">
    <section
      v-if="isOpen"
      ref="panel"
      class="copilot-panel"
      role="dialog"
      :aria-modal="isPhone ? 'true' : 'false'"
      aria-labelledby="copilot-title"
      tabindex="-1"
      @keydown="onPanelKeydown"
    >
      <header class="copilot-header">
        <h2 id="copilot-title" class="copilot-title">{{ t('copilot.title') }}</h2>
        <button
          type="button"
          class="icon-button"
          :aria-label="t('copilot.close')"
          @click="close"
        >
          <svg viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true">
            <path d="M5 5l10 10M15 5L5 15" />
          </svg>
        </button>
      </header>

      <div ref="thread" class="copilot-thread" aria-live="polite">
        <!-- Empty state: what this does, plus one-click demo questions -->
        <div v-if="messages.length === 0" class="copilot-empty">
          <p class="empty-intro">{{ t('copilot.intro') }}</p>
          <p class="suggestions-label">{{ t('copilot.suggestionsLabel') }}</p>
          <ul class="suggestions">
            <li v-for="key in suggestionKeys" :key="key">
              <button
                type="button"
                class="suggestion"
                :disabled="loading"
                @click="send(t(`copilot.suggestions.${key}`))"
              >
                {{ t(`copilot.suggestions.${key}`) }}
              </button>
            </li>
          </ul>
        </div>

        <template v-for="msg in messages" :key="msg.id">
          <div v-if="msg.role === 'user'" class="turn turn-user">
            <span class="visually-hidden">{{ t('copilot.you') }}:</span>
            <p class="bubble-user">{{ msg.content }}</p>
          </div>

          <div v-else class="turn turn-assistant">
            <span class="visually-hidden">{{ t('copilot.assistant') }}:</span>
            <!-- Safe: renderMarkdown escapes all model text before adding its own tags -->
            <div class="answer" v-html="renderMarkdown(msg.content)"></div>
            <p v-if="msg.sources.length" class="looked-at">
              {{ t('copilot.lookedAt', { sources: msg.sources.map(toolLabel).join(', ') }) }}
            </p>

            <!-- Draft order: the human click below is the only way it gets placed -->
            <div v-if="msg.proposedOrder" class="order-card">
              <div class="order-card-head">
                <span class="review-badge">{{ t('copilot.order.badge') }}</span>
                <p class="order-note">{{ t('copilot.order.note') }}</p>
              </div>
              <div class="md-table-wrap">
                <table class="order-table">
                  <thead>
                    <tr>
                      <th>{{ t('copilot.order.sku') }}</th>
                      <th>{{ t('copilot.order.item') }}</th>
                      <th class="num">{{ t('copilot.order.qty') }}</th>
                      <th class="num">{{ t('copilot.order.lineTotal') }}</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="line in msg.proposedOrder.items" :key="line.sku">
                      <td class="sku">{{ line.sku }}</td>
                      <td>{{ translateProductName(line.name) }}</td>
                      <td class="num">{{ line.quantity.toLocaleString() }}</td>
                      <td class="num">{{ money(line.line_total) }}</td>
                    </tr>
                  </tbody>
                  <tfoot>
                    <tr>
                      <th scope="row" colspan="3">{{ t('copilot.order.total') }}</th>
                      <td class="num total">{{ money(msg.proposedOrder.total_cost) }}</td>
                    </tr>
                  </tfoot>
                </table>
              </div>
              <p v-if="msg.proposedOrder.reason" class="order-reason">
                <span class="order-reason-label">{{ t('copilot.order.reason') }}:</span>
                {{ msg.proposedOrder.reason }}
              </p>

              <div v-if="msg.order.created" class="order-created" role="status">
                <span>{{ t('copilot.order.created', { number: msg.order.created.order_number }) }}</span>
                <router-link to="/orders" class="order-link" @click="close">
                  {{ t('copilot.order.viewOrders') }}
                </router-link>
              </div>
              <template v-else>
                <p v-if="msg.order.error" class="inline-error" role="alert">{{ msg.order.error }}</p>
                <button
                  type="button"
                  class="btn-primary"
                  :disabled="msg.order.posting"
                  @click="createOrder(msg)"
                >
                  {{ msg.order.posting ? t('copilot.order.creating') : t('copilot.order.create') }}
                </button>
              </template>
            </div>
          </div>
        </template>

        <div v-if="loading" class="turn turn-assistant thinking" role="status">
          <span class="thinking-dots" aria-hidden="true"><span></span><span></span><span></span></span>
          {{ t('copilot.thinking') }}
        </div>

        <div v-if="askError" class="ask-error" role="alert">
          <p>{{ askError.message }}</p>
          <button type="button" class="btn-secondary" :disabled="loading" @click="retry">
            {{ t('copilot.retry') }}
          </button>
        </div>
      </div>

      <form class="copilot-input" @submit.prevent="send(draft)">
        <label for="copilot-question" class="visually-hidden">{{ t('copilot.inputLabel') }}</label>
        <textarea
          id="copilot-question"
          ref="input"
          v-model="draft"
          rows="2"
          :maxlength="MAX_CHARS"
          :placeholder="t('copilot.placeholder')"
          aria-describedby="copilot-input-hint"
          @keydown="onInputKeydown"
        ></textarea>
        <div class="input-row">
          <span id="copilot-input-hint" class="input-hint">
            <span v-if="nearLimit" class="char-count" :class="{ 'at-limit': draft.length >= MAX_CHARS }">
              {{ t('copilot.charCount', { count: draft.length, max: MAX_CHARS }) }}
            </span>
            <span v-else>{{ t('copilot.inputHint') }}</span>
          </span>
          <button type="submit" class="btn-primary" :disabled="!canSend">
            {{ t('copilot.send') }}
          </button>
        </div>
      </form>
    </section>
  </transition>
</template>

<script>
import { ref, computed, watch, nextTick, onMounted, onUnmounted } from 'vue'
import { api } from '../api'
import { useCopilot } from '../composables/useCopilot'
import { useI18n } from '../composables/useI18n'
import { renderMarkdown } from '../utils/copilotMarkdown'
import { formatCurrencyWithDecimals } from '../utils/currency'

// Matches the server's question limit (MAX_QUESTION_CHARS in server/copilot.py)
const MAX_CHARS = 500
// Show the counter once the question is this close to the limit
const COUNTER_THRESHOLD = 400
// Turns of prior conversation sent as context; the server caps each at 4000 chars
const HISTORY_TURNS = 10
const HISTORY_CONTENT_MAX = 4000
const PHONE_QUERY = '(max-width: 640px)'
const FOCUSABLE = 'a[href], button:not([disabled]), textarea, input, select, [tabindex]:not([tabindex="-1"])'
const SUGGESTION_KEYS = ['belowReorder', 'backorders', 'q3Spend', 'restockDraft']

// FastAPI errors carry `detail` as a string (HTTPException) or a list of
// validation problems (422). Either way the user sees the server's words.
function errorMessage(err, t, fallbackKey) {
  if (!err?.response) return t('copilot.errorNetwork')
  const detail = err.response.data?.detail
  if (typeof detail === 'string' && detail) return detail
  if (Array.isArray(detail) && detail.length) {
    return detail.map((d) => d?.msg || String(d)).join('; ')
  }
  return t(fallbackKey)
}

export default {
  name: 'CopilotPanel',
  setup() {
    const { t, currentCurrency, translateProductName } = useI18n()
    const { isOpen, messages, close, newMessageId, pendingQuestion, takePendingQuestion } = useCopilot()

    const panel = ref(null)
    const thread = ref(null)
    const input = ref(null)
    const draft = ref('')
    const loading = ref(false)
    // { message, question } for the last failed ask, so Retry can resend it
    const askError = ref(null)

    const phoneMq = window.matchMedia(PHONE_QUERY)
    const isPhone = ref(phoneMq.matches)
    const onPhoneChange = (e) => { isPhone.value = e.matches }

    const nearLimit = computed(() => draft.value.length >= COUNTER_THRESHOLD)
    const canSend = computed(() => !loading.value && draft.value.trim().length > 0)

    const money = (amount) => formatCurrencyWithDecimals(Number(amount) || 0, currentCurrency.value, 2)
    const toolLabel = (name) => {
      const key = `copilot.tools.${name}`
      const label = t(key)
      // Unknown tool: fall back to a readable version of its name
      return label === key ? name.replace(/_/g, ' ') : label
    }

    const scrollToBottom = () => {
      nextTick(() => {
        if (thread.value) thread.value.scrollTop = thread.value.scrollHeight
      })
    }

    // Plain-text history of the turns before the current question
    const buildHistory = (priorMessages) =>
      priorMessages.slice(-HISTORY_TURNS).map((m) => ({
        role: m.role,
        content: String(m.content).slice(0, HISTORY_CONTENT_MAX)
      }))

    const ask = async (question) => {
      // The question is already the last message; history is everything before it
      const history = buildHistory(messages.value.slice(0, -1))
      loading.value = true
      askError.value = null
      scrollToBottom()
      try {
        const data = await api.askCopilot(question, history)
        // Dedupe tool names so "Looked at" lists each source once, in call order
        const sources = [...new Set((data.tool_calls || []).map((c) => c.name))]
        const order = data.proposed_order
        messages.value.push({
          id: newMessageId(),
          role: 'assistant',
          content: data.answer || '',
          sources,
          proposedOrder: order && Array.isArray(order.items) && order.items.length ? order : null,
          order: { posting: false, error: null, created: null }
        })
      } catch (err) {
        console.error('Copilot request failed:', err)
        askError.value = { message: errorMessage(err, t, 'copilot.errorGeneric'), question }
      } finally {
        loading.value = false
        scrollToBottom()
      }
    }

    const send = (text) => {
      const question = String(text || '').trim().slice(0, MAX_CHARS)
      if (!question || loading.value) return
      // A new question replaces any failed one: drop the orphaned user turn
      if (askError.value) {
        dropFailedTurn()
        askError.value = null
      }
      messages.value.push({ id: newMessageId(), role: 'user', content: question })
      draft.value = ''
      ask(question)
    }

    // The failed question stays on screen as the last user turn until retried or replaced
    const dropFailedTurn = () => {
      const last = messages.value[messages.value.length - 1]
      if (last && last.role === 'user') messages.value.pop()
    }

    const retry = () => {
      if (!askError.value || loading.value) return
      ask(askError.value.question)
    }

    const createOrder = async (msg) => {
      if (msg.order.posting || msg.order.created) return
      msg.order.posting = true
      msg.order.error = null
      try {
        const order = msg.proposedOrder
        // Budget = the draft's own total; the server re-prices every line and
        // refuses if its total exceeds this, so the user gets exactly what they reviewed.
        msg.order.created = await api.createRestockOrder({
          budget: order.total_cost,
          items: order.items.map((line) => ({ sku: line.sku, quantity: line.quantity }))
        })
      } catch (err) {
        console.error('Restock order failed:', err)
        msg.order.error = errorMessage(err, t, 'copilot.order.error')
      } finally {
        msg.order.posting = false
      }
    }

    const onInputKeydown = (event) => {
      // Enter sends, Shift+Enter is a newline; ignore Enter while an IME is composing (ja)
      if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
        event.preventDefault()
        send(draft.value)
      }
    }

    const onPanelKeydown = (event) => {
      if (event.key === 'Escape') {
        event.stopPropagation()
        close()
        return
      }
      // Full-screen sheet on phones acts as a modal: Tab wraps inside it
      if (event.key !== 'Tab' || !isPhone.value || !panel.value) return
      const focusable = Array.from(panel.value.querySelectorAll(FOCUSABLE))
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

    // Esc also closes when focus has wandered back to the page (desktop is non-modal)
    const onDocumentKeydown = (event) => {
      if (event.key === 'Escape' && !event.defaultPrevented) close()
    }

    let previousBodyOverflow = null
    watch(isOpen, (open) => {
      if (open) {
        document.addEventListener('keydown', onDocumentKeydown)
        if (isPhone.value) {
          previousBodyOverflow = document.body.style.overflow
          document.body.style.overflow = 'hidden'
        }
        nextTick(() => {
          input.value?.focus()
          scrollToBottom()
        })
      } else {
        document.removeEventListener('keydown', onDocumentKeydown)
        if (previousBodyOverflow !== null) {
          document.body.style.overflow = previousBodyOverflow
          previousBodyOverflow = null
        }
      }
    })

    // Another page queued a question (Today's "Plan transfer"). Send it once the
    // panel is open and not mid-answer; if an answer is in flight, the loading
    // watcher retries when it lands. The user's unsent draft is kept.
    const flushPendingQuestion = () => {
      if (!isOpen.value || loading.value || !pendingQuestion.value) return
      const keepDraft = draft.value
      send(takePendingQuestion())
      draft.value = keepDraft
    }
    watch([pendingQuestion, isOpen, loading], flushPendingQuestion, { immediate: true })

    onMounted(() => phoneMq.addEventListener('change', onPhoneChange))
    onUnmounted(() => {
      phoneMq.removeEventListener('change', onPhoneChange)
      document.removeEventListener('keydown', onDocumentKeydown)
    })

    return {
      t,
      MAX_CHARS,
      suggestionKeys: SUGGESTION_KEYS,
      isOpen,
      isPhone,
      messages,
      panel,
      thread,
      input,
      draft,
      loading,
      askError,
      nearLimit,
      canSend,
      money,
      toolLabel,
      translateProductName,
      renderMarkdown,
      send,
      retry,
      createOrder,
      close,
      onInputKeydown,
      onPanelKeydown
    }
  }
}
</script>

<style scoped>
.copilot-panel {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  z-index: var(--z-drawer);
  display: flex;
  flex-direction: column;
  width: 440px;
  max-width: 100vw;
  height: 100vh;
  height: 100dvh;
  background: var(--color-surface);
  border-left: var(--border);
  box-shadow: var(--shadow-overlay);
}

.copilot-panel:focus {
  outline: none;
}

.copilot-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  min-height: var(--topbar-height);
  padding: 0 var(--space-2) 0 var(--space-4);
  border-bottom: var(--border);
  flex-shrink: 0;
}

.copilot-title {
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-semibold);
  letter-spacing: var(--letter-spacing-tight);
  color: var(--color-text);
}

.icon-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: var(--tap-target);
  height: var(--tap-target);
  border: none;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-text-secondary);
  cursor: pointer;
}

.icon-button:hover {
  background: var(--color-surface-hover);
  color: var(--color-text);
}

/* Thread */
.copilot-thread {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: var(--space-4);
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.copilot-empty {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.empty-intro {
  color: var(--color-text-secondary);
  line-height: var(--line-height-base);
}

.suggestions-label {
  margin-top: var(--space-2);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-muted);
}

.suggestions {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.suggestion {
  width: 100%;
  min-height: var(--control-height);
  padding: var(--space-2) var(--space-3);
  border: var(--border);
  border-radius: var(--radius-md);
  background: var(--color-surface);
  color: var(--color-text);
  font-family: inherit;
  font-size: var(--font-size-base);
  text-align: left;
  line-height: var(--line-height-tight);
  cursor: pointer;
  transition: background-color var(--duration-fast) var(--ease-standard),
    border-color var(--duration-fast) var(--ease-standard);
}

.suggestion:hover:not(:disabled) {
  background: var(--color-surface-hover);
  border-color: var(--color-border-strong);
}

.turn-user {
  display: flex;
  justify-content: flex-end;
}

.bubble-user {
  max-width: 85%;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-lg);
  background: var(--color-accent-soft);
  color: var(--color-text);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.turn-assistant {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  /* Flex children default to min-width: auto, which lets a wide table push the
     panel sideways; 0 keeps wide tables scrolling inside their own wrapper */
  min-width: 0;
}

.turn-assistant > *,
.order-card > * {
  min-width: 0;
}

.answer {
  color: var(--color-text);
  line-height: var(--line-height-base);
  overflow-wrap: anywhere;
}

/* v-html content is not scoped-attributed, so reach it with :deep */
.answer :deep(p + p),
.answer :deep(p + ul),
.answer :deep(ul + p),
.answer :deep(.md-table-wrap + p),
.answer :deep(p + .md-table-wrap) {
  margin-top: var(--space-2);
}

.answer :deep(ul) {
  padding-left: var(--space-5);
}

.answer :deep(code) {
  padding: 0 var(--space-1);
  border-radius: var(--radius-sm);
  background: var(--color-surface-muted);
  font-size: var(--font-size-sm);
}

.md-table-wrap,
.answer :deep(.md-table-wrap) {
  overflow-x: auto;
  border: var(--border);
  border-radius: var(--radius-md);
}

.order-table,
.answer :deep(table) {
  width: 100%;
  border-collapse: collapse;
  font-size: var(--font-size-sm);
}

.order-table th,
.order-table td,
.answer :deep(th),
.answer :deep(td) {
  padding: var(--space-2) var(--space-3);
  text-align: left;
  border-bottom: var(--border);
  white-space: nowrap;
}

.order-table thead th,
.answer :deep(thead th) {
  background: var(--color-surface-muted);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-secondary);
}

.answer :deep(tbody tr:last-child td),
.order-table tbody tr:last-child td {
  border-bottom: none;
}

.order-table .num,
.answer :deep(.num) {
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.looked-at {
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
}

/* Proposed order */
.order-card {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  padding: var(--space-3);
  border: var(--border-width) solid var(--color-warning);
  border-radius: var(--radius-lg);
  background: var(--color-surface);
}

.order-card-head {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.review-badge {
  align-self: flex-start;
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-sm);
  background: var(--color-warning-soft);
  color: var(--color-warning-strong);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-semibold);
}

.order-note {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.order-table .sku {
  color: var(--color-text-secondary);
}

.order-table td:nth-child(2) {
  white-space: normal;
}

.order-table tfoot th,
.order-table tfoot td {
  border-top: var(--border);
  border-bottom: none;
  font-weight: var(--font-weight-semibold);
  color: var(--color-text);
}

.order-reason {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

.order-reason-label {
  font-weight: var(--font-weight-medium);
  color: var(--color-text);
}

.order-created {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  background: var(--color-success-soft);
  color: var(--color-success-strong);
  font-weight: var(--font-weight-medium);
}

.order-link {
  color: var(--color-accent-text);
  font-weight: var(--font-weight-medium);
}

.inline-error {
  font-size: var(--font-size-sm);
  color: var(--color-danger-strong);
}

/* Loading */
.thinking {
  flex-direction: row;
  align-items: center;
  gap: var(--space-2);
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
}

.thinking-dots {
  display: inline-flex;
  gap: var(--space-1);
}

.thinking-dots span {
  width: 6px;
  height: 6px;
  border-radius: var(--radius-full);
  background: var(--color-text-muted);
  animation: copilot-pulse 1.2s ease-in-out infinite;
}

.thinking-dots span:nth-child(2) { animation-delay: 0.15s; }
.thinking-dots span:nth-child(3) { animation-delay: 0.3s; }

@keyframes copilot-pulse {
  0%, 80%, 100% { opacity: 0.25; }
  40% { opacity: 1; }
}

@media (prefers-reduced-motion: reduce) {
  .thinking-dots span { animation: none; opacity: 0.6; }
}

.ask-error {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--space-2);
  padding: var(--space-3);
  border: var(--border-width) solid var(--color-danger);
  border-radius: var(--radius-md);
  background: var(--color-danger-soft);
  color: var(--color-danger-strong);
  font-size: var(--font-size-sm);
  overflow-wrap: anywhere;
}

/* Input */
.copilot-input {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-4) var(--space-4);
  border-top: var(--border);
  flex-shrink: 0;
}

.copilot-input textarea {
  width: 100%;
  min-height: 64px;
  max-height: 160px;
  resize: vertical;
  padding: var(--space-2) var(--space-3);
  border: var(--border-width) solid var(--color-border-control);
  border-radius: var(--radius-md);
  background: var(--color-surface);
  color: var(--color-text);
  font-family: inherit;
  /* 16px stops iOS Safari from zooming the page on focus */
  font-size: var(--font-size-md);
  line-height: var(--line-height-base);
}

.input-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
}

.input-hint {
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
}

.char-count {
  font-variant-numeric: tabular-nums;
}

.char-count.at-limit {
  color: var(--color-danger-strong);
  font-weight: var(--font-weight-medium);
}

/* Buttons */
.btn-primary,
.btn-secondary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: var(--control-height);
  padding: 0 var(--space-4);
  border-radius: var(--radius-md);
  font-family: inherit;
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  cursor: pointer;
  flex-shrink: 0;
  transition: background-color var(--duration-fast) var(--ease-standard);
}

.btn-primary {
  border: none;
  background: var(--color-accent);
  color: var(--color-text-inverse);
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-accent-hover);
}

.btn-secondary {
  border: var(--border-width) solid var(--color-border-strong);
  background: var(--color-surface);
  color: var(--color-text);
}

.btn-secondary:hover:not(:disabled) {
  background: var(--color-surface-hover);
}

.btn-primary:disabled,
.btn-secondary:disabled,
.suggestion:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.order-card .btn-primary {
  align-self: flex-start;
}

/* Slide in from the right */
.copilot-slide-enter-active,
.copilot-slide-leave-active {
  transition: transform var(--duration-base) var(--ease-standard);
}

.copilot-slide-enter-from,
.copilot-slide-leave-to {
  transform: translateX(100%);
}

/* Phones: a full-screen sheet */
@media (max-width: 640px) {
  .copilot-panel {
    width: 100vw;
    border-left: none;
    box-shadow: none;
  }

  .copilot-thread {
    padding: var(--space-3);
  }

  .copilot-input {
    padding: var(--space-3);
  }

  /* Tighter cells so the four-column order table fits a 320px screen */
  .order-table th,
  .order-table td,
  .answer :deep(th),
  .answer :deep(td) {
    padding: var(--space-2) var(--space-1);
  }

  /* At 320px the money column was clipped ("$1,230" for "$1,230.00");
     a slimmer card and smaller table text give it room without dropping a column. */
  .order-card {
    padding: var(--space-2);
  }

  .order-table {
    font-size: var(--font-size-xs);
  }

  .order-table .num {
    white-space: nowrap;
  }

  .suggestion,
  .btn-primary,
  .btn-secondary {
    min-height: var(--tap-target);
  }
}
</style>
