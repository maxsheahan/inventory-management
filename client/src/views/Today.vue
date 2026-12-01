<script setup>
import { ref, reactive, computed, nextTick, onMounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { useCopilot } from '../composables/useCopilot'
import { useActionQueue } from '../composables/useActionQueue'
import { formatCurrency, formatCurrencyWithDecimals, convertAmount } from '../utils/currency'

// Above this many dollars a value reads better compact ($3.18M, not $3,183,102)
const COMPACT_THRESHOLD_USD = 1_000_000
const SKELETON_IDS = ['sk-1', 'sk-2', 'sk-3']

const {
  t,
  currentLocale,
  currentCurrency,
  translateProductName,
  translateCustomerName,
  translateWarehouse
} = useI18n()
const { ask } = useCopilot()
const { items, asOf, loading, loaded, error, openItems, doneItems, load, markDone, restore } = useActionQueue()

const showDone = ref(false)
// Restock posting state per action id: { posting, error }
const orderState = reactive({})
// Last order created from this page; outlives its card, which the reload removes
const createdOrder = ref(null)
const summaryEl = ref(null)

const intlLocale = computed(() => (currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'))

const money = (usd) => {
  const amount = Number(usd) || 0
  if (amount < COMPACT_THRESHOLD_USD) return formatCurrency(amount, currentCurrency.value)
  // Compact number with the same symbol the rest of the app uses ($ or the half-width yen)
  const symbol = currentCurrency.value === 'JPY' ? '¥' : '$'
  const compact = new Intl.NumberFormat(intlLocale.value, { notation: 'compact', maximumFractionDigits: 2 })
  return `${symbol}${compact.format(convertAmount(amount, currentCurrency.value))}`
}
const unitPrice = (usd) => formatCurrencyWithDecimals(Number(usd) || 0, currentCurrency.value, 2)
const qty = (n) => (Number(n) || 0).toLocaleString(intlLocale.value)

const asOfLabel = computed(() => {
  if (!asOf.value) return ''
  // Date-only string: pin to local midnight so it never shifts a day across time zones
  const date = new Date(`${asOf.value}T00:00:00`)
  if (isNaN(date.getTime())) return asOf.value
  return date.toLocaleDateString(intlLocale.value, { month: 'short', day: 'numeric', year: 'numeric' })
})

const summary = computed(() => {
  const count = openItems.value.length
  if (count === 0) return t('today.summaryNone')
  const decisions = count === 1 ? t('today.summaryOne') : t('today.summaryMany', { count })
  const urgent = openItems.value.filter((item) => item.severity === 'high').length
  return urgent ? `${decisions}${t('today.listSeparator')}${t('today.summaryUrgent', { count: urgent })}` : decisions
})

// "166 PCB-002, 40 MTR-100" in the viewer's language
const lineList = (lines) =>
  lines.map((line) => t('today.lineItem', { quantity: qty(line.quantity), sku: line.sku })).join(t('today.listSeparator'))

// Turn one server item (structured facts) into the words and action its card shows
function describe(item) {
  const d = item.data || {}
  const base = {
    id: item.id,
    kind: item.kind,
    severity: ['high', 'medium', 'low'].includes(item.severity) ? item.severity : 'low',
    valueText: money(item.value),
    valueLabel: t(`today.valueLabel.${item.kind}`),
    note: null,
    lines: null,
    reviewNote: null
  }

  if (item.kind === 'transfer_backorder') {
    const lines = Array.isArray(d.lines) ? d.lines : []
    // An order can draw from more than one warehouse; name each source once
    const source = [...new Set(lines.map((l) => translateWarehouse(l.from_warehouse)))].join(t('today.listSeparator'))
    const params = {
      order: d.order_number,
      source,
      customer: translateCustomerName(d.customer),
      items: lineList(lines),
      warehouse: translateWarehouse(d.warehouse),
      value: money(d.total_value)
    }
    return {
      ...base,
      title: t('today.transferBackorder.title', params),
      why: t('today.transferBackorder.why', params),
      primary: { type: 'ask', label: t('today.actions.planTransfer'), question: t('today.transferBackorder.question', params) }
    }
  }

  if (item.kind === 'overdue_backorders') {
    return {
      ...base,
      title: d.count === 1
        ? t('today.overdueBackorders.titleOne')
        : t('today.overdueBackorders.title', { count: qty(d.count) }),
      why: t('today.overdueBackorders.why', {
        value: money(d.total_value),
        order: d.oldest_order_number,
        customer: translateCustomerName(d.oldest_customer),
        days: qty(d.oldest_days_overdue)
      }),
      primary: { type: 'link', label: t('today.actions.viewOrders'), to: '/orders' }
    }
  }

  if (item.kind === 'low_stock') {
    const params = {
      sku: d.sku,
      warehouse: translateWarehouse(d.warehouse),
      onHand: qty(d.quantity_on_hand),
      reorder: qty(d.reorder_point),
      shortfall: qty(d.shortfall),
      source: d.transfer_from ? translateWarehouse(d.transfer_from) : ''
    }
    return {
      ...base,
      title: t('today.lowStock.title', params),
      why: t('today.lowStock.why', params),
      note: d.transfer_from ? t('today.lowStock.transferFrom', params) : null,
      // A spare-stock source makes this a transfer; without one, send them to inventory
      primary: d.transfer_from
        ? { type: 'ask', label: t('today.actions.planTransfer'), question: t('today.lowStock.question', params) }
        : { type: 'link', label: t('today.actions.viewInventory'), to: '/inventory' }
    }
  }

  if (item.kind === 'restock_rising') {
    const lines = Array.isArray(d.items) ? d.items : []
    return {
      ...base,
      title: lines.length === 1
        ? t('today.restockRising.titleOne')
        : t('today.restockRising.title', { count: lines.length }),
      why: t('today.restockRising.why', { value: money(d.total_cost) }),
      lines: lines.map((line) => ({
        sku: line.sku,
        name: translateProductName(line.name),
        detail: t('today.restockRising.line', { quantity: qty(line.quantity), unitCost: unitPrice(line.unit_cost) }),
        total: money(line.line_total)
      })),
      reviewNote: t('today.restockRising.reviewNote', { value: money(d.total_cost) }),
      primary: { type: 'order', label: t('today.actions.createOrder') },
      order: { budget: d.total_cost, items: lines.map((line) => ({ sku: line.sku, quantity: line.quantity })) }
    }
  }

  // Unknown kind from a newer server: still listed, so nothing silently disappears
  return { ...base, title: item.kind, why: '', primary: null }
}

const openCards = computed(() => openItems.value.map(describe))
const doneCards = computed(() => doneItems.value.map(describe))

const planTransfer = (card, event) => ask(card.primary.question, event.currentTarget)

const createOrder = async (card) => {
  const state = orderState[card.id] || (orderState[card.id] = { posting: false, error: null })
  if (state.posting) return
  state.posting = true
  state.error = null
  try {
    // Budget = the reviewed total; the server re-prices and refuses anything above it
    createdOrder.value = await api.createRestockOrder(card.order)
    // The server drops SKUs already on an order, so this card shrinks or disappears
    await load()
  } catch (err) {
    console.error('Restock order failed:', err)
    const detail = err?.response?.data?.detail
    state.error = typeof detail === 'string' && detail ? detail : t('today.orderError')
  } finally {
    state.posting = false
  }
}

// Hide the card, then move focus to the card that takes its place so a
// keyboard user is not dropped back at the top of the page
const done = (card) => {
  const index = openCards.value.findIndex((c) => c.id === card.id)
  markDone(card.id)
  nextTick(() => {
    const next = openCards.value[index] || openCards.value[index - 1]
    const target = next ? document.getElementById(`action-${next.id}`) : summaryEl.value
    target?.focus()
  })
}

onMounted(() => load())
</script>

<template>
  <div class="today">
    <div class="page-header today-header">
      <h2>{{ t('today.title') }}</h2>
      <p v-if="asOfLabel" class="as-of">{{ t('today.asOf', { date: asOfLabel }) }}</p>
      <p
        v-if="loaded && !error"
        ref="summaryEl"
        class="summary"
        tabindex="-1"
        aria-live="polite"
      >
        {{ summary }}
      </p>
    </div>

    <!-- Loading: only before the first answer; later reloads keep the list on screen -->
    <div v-if="loading && !loaded" class="queue" role="status" :aria-label="t('today.loadingLabel')">
      <div v-for="id in SKELETON_IDS" :key="id" class="action-card skeleton" aria-hidden="true">
        <div class="sk-line sk-short"></div>
        <div class="sk-line sk-title"></div>
        <div class="sk-line sk-long"></div>
      </div>
    </div>

    <div v-else-if="error && !loaded" class="error today-error" role="alert">
      <p>{{ t('today.error') }}</p>
      <button type="button" class="btn btn-secondary" :disabled="loading" @click="load">
        {{ t('today.retry') }}
      </button>
    </div>

    <template v-else-if="loaded">
      <div v-if="createdOrder" class="order-created" role="status">
        <span>{{ t('today.orderCreated', { number: createdOrder.order_number }) }}</span>
        <router-link to="/orders">{{ t('today.actions.viewOrders') }}</router-link>
      </div>

      <!-- Empty: nothing at all from the server, or everything marked done -->
      <div v-if="openCards.length === 0" class="empty-state">
        <svg viewBox="0 0 20 20" width="32" height="32" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M10 17.5a7.5 7.5 0 1 0 0-15 7.5 7.5 0 0 0 0 15zM6.75 10.25l2.25 2.25 4.25-4.5" />
        </svg>
        <p class="empty-title">{{ items.length ? t('today.allDoneTitle') : t('today.emptyTitle') }}</p>
        <p class="empty-body">{{ items.length ? t('today.allDoneBody') : t('today.emptyBody') }}</p>
      </div>

      <TransitionGroup v-else tag="ol" name="queue" class="queue">
        <li
          v-for="card in openCards"
          :id="`action-${card.id}`"
          :key="card.id"
          class="action-card"
          :class="`sev-${card.severity}`"
          tabindex="-1"
          :aria-labelledby="`action-title-${card.id}`"
        >
          <div class="card-main">
            <div class="card-meta">
              <span class="badge" :class="card.severity">{{ t(`today.severity.${card.severity}`) }}</span>
              <span class="kind">{{ t(`today.kind.${card.kind}`) }}</span>
            </div>
            <h3 :id="`action-title-${card.id}`" class="action-title">{{ card.title }}</h3>
            <p v-if="card.why" class="why">{{ card.why }}</p>
            <p v-if="card.note" class="note">{{ card.note }}</p>

            <ul v-if="card.lines" class="restock-lines">
              <li v-for="line in card.lines" :key="line.sku" class="restock-line">
                <span class="line-sku">{{ line.sku }}</span>
                <span class="line-name">{{ line.name }}</span>
                <span class="line-detail">{{ line.detail }}</span>
                <span class="line-total">{{ line.total }}</span>
              </li>
            </ul>
            <p v-if="card.reviewNote" class="review-note">{{ card.reviewNote }}</p>
            <p v-if="orderState[card.id]?.error" class="inline-error" role="alert">{{ orderState[card.id].error }}</p>
          </div>

          <div class="card-side">
            <p class="stake">
              <span class="stake-value">{{ card.valueText }}</span>
              <span class="stake-label">{{ card.valueLabel }}</span>
            </p>
            <div class="card-actions">
              <button
                v-if="card.primary?.type === 'ask'"
                type="button"
                class="btn btn-primary"
                aria-haspopup="dialog"
                @click="planTransfer(card, $event)"
              >
                {{ card.primary.label }}
              </button>
              <button
                v-else-if="card.primary?.type === 'order'"
                type="button"
                class="btn btn-primary"
                :disabled="orderState[card.id]?.posting"
                @click="createOrder(card)"
              >
                {{ orderState[card.id]?.posting ? t('today.actions.creating') : card.primary.label }}
              </button>
              <router-link
                v-else-if="card.primary?.type === 'link'"
                :to="card.primary.to"
                class="btn btn-primary"
              >
                {{ card.primary.label }}
              </router-link>
              <button type="button" class="btn btn-secondary" @click="done(card)">
                {{ t('today.actions.done') }}
              </button>
            </div>
          </div>
        </li>
      </TransitionGroup>

      <!-- Done items: hidden for this viewer only, restorable -->
      <div v-if="doneCards.length" class="done-section">
        <button
          type="button"
          class="done-toggle"
          :aria-expanded="showDone ? 'true' : 'false'"
          aria-controls="done-list"
          @click="showDone = !showDone"
        >
          {{ showDone ? t('today.hideDone') : t('today.showDone', { count: doneCards.length }) }}
        </button>
        <ul v-if="showDone" id="done-list" class="done-list" :aria-label="t('today.doneHeading')">
          <li v-for="card in doneCards" :key="card.id" class="done-item">
            <span class="done-title">{{ card.title }}</span>
            <button type="button" class="btn btn-secondary btn-sm" @click="restore(card.id)">
              {{ t('today.actions.restore') }}
            </button>
          </li>
        </ul>
      </div>
    </template>
  </div>
</template>

<style scoped>
.today {
  /* Two thirds of the content width (960px): a to-do list reads better narrow */
  max-width: calc(var(--content-max-width) * 2 / 3);
}

.today-header .as-of {
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
}

.today-header .summary {
  margin-top: var(--space-2);
  color: var(--color-text);
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-medium);
}

.summary:focus {
  outline: none;
}

/* Ranked list */
.queue {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.action-card {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: var(--space-4) var(--space-6);
  padding: var(--space-5) var(--space-5) var(--space-5) var(--space-6);
  background: var(--color-surface);
  border: var(--border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.action-card:focus {
  outline: none;
}

.action-card:focus-visible {
  box-shadow: var(--focus-ring);
}

/* Severity marker: a colored bar on the inline-start edge */
.action-card::before {
  content: '';
  position: absolute;
  inset-block: 0;
  inset-inline-start: 0;
  width: var(--space-1);
  background: var(--color-info);
}

.action-card.sev-high::before {
  background: var(--color-danger);
}

.action-card.sev-medium::before {
  background: var(--color-warning);
}

.action-card.skeleton::before {
  background: var(--color-border);
}

.card-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-2);
  margin-bottom: var(--space-2);
}

.kind {
  color: var(--color-text-muted);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
}

.action-title {
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-tight);
  color: var(--color-text);
  overflow-wrap: anywhere;
}

.why {
  margin-top: var(--space-1);
  color: var(--color-text-secondary);
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}

.note {
  margin-top: var(--space-1);
  color: var(--color-success-strong);
  font-weight: var(--font-weight-medium);
}

/* Restock lines: compact four-column rows */
.restock-lines {
  list-style: none;
  margin-top: var(--space-3);
  border-top: var(--border);
}

.restock-line {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto auto;
  gap: var(--space-3);
  align-items: baseline;
  padding: var(--space-2) 0;
  border-bottom: var(--border);
  font-size: var(--font-size-sm);
  font-variant-numeric: tabular-nums;
}

.line-sku {
  font-weight: var(--font-weight-medium);
  color: var(--color-text);
  white-space: nowrap;
}

.line-name {
  color: var(--color-text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.line-detail {
  color: var(--color-text-muted);
  white-space: nowrap;
}

.line-total {
  color: var(--color-text);
  font-weight: var(--font-weight-medium);
  text-align: right;
  white-space: nowrap;
}

.review-note {
  margin-top: var(--space-3);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  background: var(--color-warning-soft);
  color: var(--color-warning-strong);
  font-size: var(--font-size-sm);
}

.inline-error {
  margin-top: var(--space-2);
  color: var(--color-danger-strong);
  font-size: var(--font-size-sm);
}

/* Right column: dollars at stake above the actions */
.card-side {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--space-4);
  min-width: 0;
}

.stake {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  line-height: var(--line-height-tight);
}

.stake-value {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text);
  font-variant-numeric: tabular-nums;
}

.stake-label {
  color: var(--color-text-muted);
  font-size: var(--font-size-xs);
}

.card-actions {
  display: flex;
  gap: var(--space-2);
}

/* Buttons (scoped: the app has no global button classes) */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: var(--control-height);
  padding: 0 var(--space-4);
  border-radius: var(--radius-md);
  font-family: inherit;
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  text-decoration: none;
  white-space: nowrap;
  cursor: pointer;
  transition: background-color var(--duration-fast) var(--ease-standard),
    border-color var(--duration-fast) var(--ease-standard);
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-primary {
  border: var(--border-width) solid var(--color-accent);
  background: var(--color-accent);
  color: var(--color-text-inverse);
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-accent-hover);
  border-color: var(--color-accent-hover);
}

.btn-secondary {
  border: var(--border-width) solid var(--color-border-strong);
  background: var(--color-surface);
  color: var(--color-text-secondary);
}

.btn-secondary:hover:not(:disabled) {
  background: var(--color-surface-hover);
  color: var(--color-text);
}

.btn-sm {
  height: var(--control-height-sm);
  padding: 0 var(--space-3);
  font-size: var(--font-size-sm);
}

/* Success banner after Create order */
.order-created {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2) var(--space-3);
  margin-bottom: var(--space-4);
  padding: var(--space-3) var(--space-4);
  border: var(--border-width) solid var(--color-success);
  border-radius: var(--radius-md);
  background: var(--color-success-soft);
  color: var(--color-success-strong);
  font-weight: var(--font-weight-medium);
}

.order-created a {
  color: var(--color-success-strong);
  font-weight: var(--font-weight-semibold);
}

/* Empty / all-done */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-12) var(--space-4);
  background: var(--color-surface);
  border: var(--border);
  border-radius: var(--radius-lg);
  color: var(--color-success);
  text-align: center;
}

.empty-title {
  color: var(--color-text);
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-semibold);
}

.empty-body {
  color: var(--color-text-secondary);
}

.today-error {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
}

/* Done section */
.done-section {
  margin-top: var(--space-5);
}

.done-toggle {
  border: none;
  background: none;
  padding: var(--space-1) 0;
  color: var(--color-accent-text);
  font-family: inherit;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  cursor: pointer;
}

.done-toggle:hover {
  text-decoration: underline;
}

.done-list {
  list-style: none;
  margin-top: var(--space-2);
  border: var(--border);
  border-radius: var(--radius-lg);
  background: var(--color-surface-muted);
}

.done-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  padding: var(--space-2) var(--space-4);
}

.done-item + .done-item {
  border-top: var(--border);
}

.done-title {
  min-width: 0;
  color: var(--color-text-muted);
  text-decoration: line-through;
  overflow-wrap: anywhere;
}

/* Loading skeleton */
.skeleton {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.sk-line {
  height: var(--space-3);
  border-radius: var(--radius-sm);
  background: var(--color-surface-hover);
  animation: sk-pulse 1.2s ease-in-out infinite;
}

.sk-short { width: 20%; }
.sk-title { width: 55%; height: var(--space-4); }
.sk-long { width: 80%; }

@keyframes sk-pulse {
  50% { opacity: 0.5; }
}

/* Card leaves the list when marked done or ordered */
.queue-leave-active {
  transition: opacity var(--duration-base) var(--ease-standard),
    transform var(--duration-base) var(--ease-standard);
}

.queue-leave-to {
  opacity: 0;
  transform: translateX(var(--space-4));
}

.queue-move {
  transition: transform var(--duration-base) var(--ease-standard);
}

@media (prefers-reduced-motion: reduce) {
  .sk-line {
    animation: none;
  }
}

/* Phone layout (Max's phone is 320 wide): one column, full-width buttons */
@media (max-width: 640px) {
  .action-card {
    grid-template-columns: minmax(0, 1fr);
    gap: var(--space-3);
    padding: var(--space-4) var(--space-4) var(--space-4) var(--space-5);
  }

  .card-side {
    align-items: stretch;
  }

  /* Value sits inline under the copy instead of in a right column */
  .stake {
    flex-direction: row;
    align-items: baseline;
    gap: var(--space-2);
    order: -1;
  }

  .stake-value {
    font-size: var(--font-size-md);
  }

  .card-actions {
    flex-direction: column;
  }

  .card-actions .btn {
    width: 100%;
    height: var(--tap-target);
  }

  /* Four columns do not fit at 320: SKU and total on top, name and detail below */
  .restock-line {
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 0 var(--space-3);
  }

  .line-name {
    grid-column: 1;
    grid-row: 2;
  }

  .line-detail {
    grid-column: 2;
    grid-row: 2;
    text-align: right;
  }

  .line-total {
    grid-column: 2;
    grid-row: 1;
  }

  .done-item {
    padding: var(--space-2) var(--space-3);
  }
}
</style>
