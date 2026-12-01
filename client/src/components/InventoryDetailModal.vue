<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isOpen && inventoryItem" class="modal-overlay" @click="close">
        <div
          ref="dialogEl"
          class="modal-container"
          role="dialog"
          aria-modal="true"
          aria-labelledby="inventory-modal-title"
          @click.stop
        >
          <div class="modal-header">
            <h3 id="inventory-modal-title" class="modal-title">{{ t('modals.inventory.title') }}</h3>
            <button class="close-button" :aria-label="t('common.close')" @click="close">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                <path d="M15 5L5 15M5 5L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>

          <div class="modal-body">
            <div class="item-header">
              <div class="item-icon" :class="getStockIconClass()">
                <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
                  <rect x="8" y="12" width="32" height="28" rx="2" stroke="currentColor" stroke-width="2.5"/>
                  <path d="M16 8V16M32 8V16M8 20H40" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
                  <path d="M16 28H32M16 34H24" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
                </svg>
              </div>
              <div class="item-title-section">
                <h4 class="item-name">{{ translateProductName(inventoryItem.name) }}</h4>
                <div class="item-sku">{{ t('modals.sku', { sku: inventoryItem.sku }) }}</div>
              </div>
              <span class="stock-badge" :class="getStockStatusClass()">
                {{ getStockStatusLabel() }}
              </span>
            </div>

            <div class="stock-summary">
              <div class="summary-card primary">
                <div class="summary-label">{{ t('modals.inventory.quantityOnHand') }}</div>
                <div class="summary-value">{{ t('modals.units', { count: inventoryItem.quantity_on_hand }) }}</div>
              </div>
              <div class="summary-card" :class="getSummaryCardClass()">
                <div class="summary-label">{{ t('modals.inventory.stockLevel') }}</div>
                <div class="summary-value">{{ stockPercentage }}%</div>
                <div class="summary-subtitle">{{ t('modals.inventory.vsReorderPoint') }}</div>
              </div>
            </div>

            <div class="info-grid">
              <div class="info-item">
                <div class="info-label">{{ t('modals.inventory.category') }}</div>
                <div class="info-value">{{ inventoryItem.category }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.inventory.location') }}</div>
                <div class="info-value">{{ inventoryItem.location }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.inventory.reorderPoint') }}</div>
                <div class="info-value">{{ t('modals.units', { count: inventoryItem.reorder_point }) }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.inventory.unitsRemaining') }}</div>
                <div class="info-value">
                  <span :style="{ color: inventoryItem.quantity_on_hand <= inventoryItem.reorder_point ? 'var(--color-danger-strong)' : 'var(--color-success-strong)' }">
                    {{ t('modals.units', { count: inventoryItem.quantity_on_hand - inventoryItem.reorder_point }) }}
                  </span>
                </div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.inventory.unitCost') }}</div>
                <div class="info-value">{{ currencySymbol }}{{ inventoryItem.unit_cost.toFixed(2) }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.inventory.totalValue') }}</div>
                <div class="info-value total-value">
                  {{ currencySymbol }}{{ totalValue.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) }}
                </div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.inventory.warehouse') }}</div>
                <div class="info-value">{{ translateWarehouse(inventoryItem.location) }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.inventory.status') }}</div>
                <div class="info-value">
                  <span :class="['badge', getStockStatusClass()]">
                    {{ getStockStatusLabel() }}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div class="modal-footer">
            <button class="btn-secondary" @click="close">{{ t('common.close') }}</button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useDialog } from '../composables/useDialog'
import { useI18n } from '../composables/useI18n'

const { t, currentCurrency, translateProductName, translateWarehouse } = useI18n()

const currencySymbol = computed(() => {
  return currentCurrency.value === 'JPY' ? '¥' : '$'
})

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  inventoryItem: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['close'])

const totalValue = computed(() => {
  if (!props.inventoryItem) return 0
  return props.inventoryItem.quantity_on_hand * props.inventoryItem.unit_cost
})

const stockPercentage = computed(() => {
  if (!props.inventoryItem || props.inventoryItem.reorder_point === 0) return 0
  return Math.round((props.inventoryItem.quantity_on_hand / props.inventoryItem.reorder_point) * 100)
})

const close = () => {
  emit('close')
}

// Focus trap, Escape to close, focus restored to the opener
const dialogEl = ref(null)
useDialog({
  isOpen: computed(() => props.isOpen && !!props.inventoryItem),
  panel: dialogEl,
  onClose: close
})

const getStockStatus = () => {
  if (!props.inventoryItem) return 'Unknown'
  if (props.inventoryItem.quantity_on_hand <= props.inventoryItem.reorder_point) {
    return 'Low Stock'
  } else if (props.inventoryItem.quantity_on_hand <= props.inventoryItem.reorder_point * 1.5) {
    return 'Adequate'
  } else {
    return 'In Stock'
  }
}

// Display text only; getStockStatus() keeps returning the English key the classes rely on
const getStockStatusLabel = () => {
  const keys = { 'Low Stock': 'lowStock', 'Adequate': 'adequate', 'In Stock': 'inStock', 'Unknown': 'unknown' }
  return t(`status.${keys[getStockStatus()] || 'unknown'}`)
}

const getStockStatusClass = () => {
  const status = getStockStatus()
  if (status === 'Low Stock') return 'danger'
  if (status === 'Adequate') return 'warning'
  return 'success'
}

const getStockIconClass = () => {
  const status = getStockStatus()
  if (status === 'Low Stock') return 'danger-icon'
  if (status === 'Adequate') return 'warning-icon'
  return 'success-icon'
}

const getSummaryCardClass = () => {
  const status = getStockStatus()
  if (status === 'Low Stock') return 'danger-card'
  if (status === 'Adequate') return 'warning-card'
  return 'success-card'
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

.item-header {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  padding-bottom: var(--space-5);
  border-bottom: var(--border);
  margin-bottom: var(--space-6);
}

/* 64px tile is a fixed component size, not a spacing value */
.item-icon {
  width: 64px;
  height: 64px;
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.item-title-section {
  flex: 1;
  min-width: 0;
}

.item-name {
  margin: 0 0 var(--space-1) 0;
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-tight);
  letter-spacing: var(--letter-spacing-tight);
  color: var(--color-text);
  overflow-wrap: anywhere;
}

/* Monospace stack kept: tokens.css defines no mono family */
.item-sku {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  font-family: 'Monaco', 'Courier New', monospace;
}

/* Solid status fills replace the old gradients; the icon reflects stock status */
.item-icon.success-icon {
  background: var(--color-success-soft);
  color: var(--color-success-strong);
}

.item-icon.warning-icon {
  background: var(--color-warning-soft);
  color: var(--color-warning-strong);
}

.item-icon.danger-icon {
  background: var(--color-danger-soft);
  color: var(--color-danger-strong);
}

.stock-badge {
  display: inline-block;
  padding: 2px var(--space-2); /* 2px vertical per the badge spec */
  border-radius: var(--radius-sm);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  line-height: var(--line-height-base);
  white-space: nowrap;
  flex-shrink: 0;
}

.stock-badge::first-letter {
  text-transform: uppercase;
}

.stock-badge.success {
  background: var(--color-success-soft);
  color: var(--color-success-strong);
}

.stock-badge.warning {
  background: var(--color-warning-soft);
  color: var(--color-warning-strong);
}

.stock-badge.danger {
  background: var(--color-danger-soft);
  color: var(--color-danger-strong);
}

.stock-summary {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-4);
  margin-bottom: var(--space-6);
}

.summary-card {
  padding: var(--space-5);
  background: var(--color-surface);
  border: var(--border);
  border-radius: var(--radius-lg);
  min-width: 0;
}

.summary-label {
  margin-bottom: var(--space-1);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-secondary);
}

.summary-value {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-tight);
  color: var(--color-text);
  font-variant-numeric: tabular-nums;
}

/* Stock level percentage IS the status, so it carries the status color */
.summary-card.success-card .summary-value {
  color: var(--color-success-strong);
}

.summary-card.warning-card .summary-value {
  color: var(--color-warning-strong);
}

.summary-card.danger-card .summary-value {
  color: var(--color-danger-strong);
}

.summary-subtitle {
  margin-top: var(--space-1);
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--space-5) var(--space-6);
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  min-width: 0;
}

.info-label {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-secondary);
}

.info-value {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--color-text);
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}

.info-value.total-value {
  font-size: var(--font-size-md);
  font-weight: var(--font-weight-semibold);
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

  .item-header {
    flex-wrap: wrap;
    gap: var(--space-3);
  }

  .item-icon {
    width: 48px;
    height: 48px;
  }

  .item-icon svg {
    width: 32px;
    height: 32px;
  }

  .stock-summary {
    grid-template-columns: 1fr;
    gap: var(--space-3);
    margin-bottom: var(--space-5);
  }

  .summary-card {
    padding: var(--space-4);
  }

  .info-grid {
    grid-template-columns: 1fr;
    gap: var(--space-4);
  }
}
</style>
