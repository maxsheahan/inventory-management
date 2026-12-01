<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isOpen && product" class="modal-overlay" @click="close">
        <div
          ref="dialogEl"
          class="modal-container"
          role="dialog"
          aria-modal="true"
          aria-labelledby="product-modal-title"
          @click.stop
        >
          <div class="modal-header">
            <h3 id="product-modal-title" class="modal-title">{{ t('modals.product.title') }}</h3>
            <button class="close-button" :aria-label="t('common.close')" @click="close">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                <path d="M15 5L5 15M5 5L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>

          <div class="modal-body">
            <div class="product-header">
              <div class="product-icon">
                <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
                  <rect x="8" y="12" width="32" height="28" rx="2" stroke="currentColor" stroke-width="2.5"/>
                  <path d="M16 8V16M32 8V16M8 20H40" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
                </svg>
              </div>
              <div class="product-title-section">
                <h4 class="product-name">{{ product.name }}</h4>
                <div class="product-sku">{{ t('modals.sku', { sku: product.sku }) }}</div>
              </div>
              <span class="stock-badge" :class="getStockBadgeClass(product.stockLevel)">
                {{ stockLevelLabel(product.stockLevel) }}
              </span>
            </div>

            <div class="info-grid">
              <div class="info-item">
                <div class="info-label">{{ t('modals.product.category') }}</div>
                <div class="info-value">{{ product.category }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.product.warehouse') }}</div>
                <div class="info-value">{{ product.warehouse }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.product.unitsOrdered') }}</div>
                <div class="info-value">{{ product.unitsOrdered }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.product.totalRevenue') }}</div>
                <div class="info-value">{{ currencySymbol }}{{ product.revenue.toLocaleString() }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.product.currentStock') }}</div>
                <div class="info-value">{{ t('modals.units', { count: product.quantityOnHand }) }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.product.reorderPoint') }}</div>
                <div class="info-value">{{ t('modals.units', { count: product.reorderPoint }) }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.product.firstOrderDate') }}</div>
                <div class="info-value">{{ formatDate(product.firstOrderDate) }}</div>
              </div>

              <div class="info-item">
                <div class="info-label">{{ t('modals.product.stockStatus') }}</div>
                <div class="info-value">
                  <span :class="['badge', getStockBadgeClass(product.stockLevel)]">
                    {{ stockLevelLabel(product.stockLevel) }}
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

const { t, currentCurrency } = useI18n()

const currencySymbol = computed(() => {
  return currentCurrency.value === 'JPY' ? '¥' : '$'
})

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  product: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['close'])

const close = () => {
  emit('close')
}

// Focus trap, Escape to close, focus restored to the opener
const dialogEl = ref(null)
useDialog({
  isOpen: computed(() => props.isOpen && !!props.product),
  panel: dialogEl,
  onClose: close
})

const formatDate = (dateString) => {
  if (!dateString) return t('reports.notAvailable')
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

// Display text only; classes keep keying off the English stockLevel value
const stockLevelLabel = (stockLevel) => {
  const keys = { 'In Stock': 'inStock', 'Low Stock': 'lowStock', 'Out of Stock': 'outOfStock' }
  return keys[stockLevel] ? t(`status.${keys[stockLevel]}`) : (stockLevel === 'Unknown' ? t('status.unknown') : stockLevel)
}

const getStockBadgeClass = (stockLevel) => {
  if (stockLevel === 'In Stock') return 'success'
  if (stockLevel === 'Low Stock') return 'warning'
  if (stockLevel === 'Out of Stock') return 'danger'
  return 'info'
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

.product-header {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  padding-bottom: var(--space-5);
  border-bottom: var(--border);
  margin-bottom: var(--space-6);
}

/* 64px tile is a fixed component size, not a spacing value */
.product-icon {
  width: 64px;
  height: 64px;
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.product-title-section {
  flex: 1;
  min-width: 0;
}

.product-name {
  margin: 0 0 var(--space-1) 0;
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-tight);
  letter-spacing: var(--letter-spacing-tight);
  color: var(--color-text);
  overflow-wrap: anywhere;
}

/* Monospace stack kept: tokens.css defines no mono family */
.product-sku {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  font-family: 'Monaco', 'Courier New', monospace;
}

/* Solid soft fill replaces the old blue gradient */
.product-icon {
  background: var(--color-accent-soft);
  color: var(--color-accent-text);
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

.stock-badge.info {
  background: var(--color-info-soft);
  color: var(--color-info-strong);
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

  .product-header {
    flex-wrap: wrap;
    gap: var(--space-3);
  }

  .product-icon {
    width: 48px;
    height: 48px;
  }

  .product-icon svg {
    width: 32px;
    height: 32px;
  }

  .info-grid {
    grid-template-columns: 1fr;
    gap: var(--space-4);
  }
}
</style>
