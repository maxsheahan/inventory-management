<template>
  <div class="orders">
    <div class="page-header">
      <h2>{{ t('orders.title') }}</h2>
      <p>{{ t('orders.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="stats-grid">
        <div class="stat-card success">
          <div class="stat-label">{{ t('status.delivered') }}</div>
          <div class="stat-value">{{ orderCountsByStatus.Delivered }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t('status.shipped') }}</div>
          <div class="stat-value">{{ orderCountsByStatus.Shipped }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('status.processing') }}</div>
          <div class="stat-value">{{ orderCountsByStatus.Processing }}</div>
        </div>
        <div class="stat-card danger">
          <div class="stat-label">{{ t('status.backordered') }}</div>
          <div class="stat-value">{{ orderCountsByStatus.Backordered }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('orders.submittedOrders.title') }} ({{ restockOrders.length }})</h3>
        </div>
        <div v-if="restockLoading" class="loading">{{ t('common.loading') }}</div>
        <div v-else-if="restockError" class="error">{{ restockError }}</div>
        <div v-else-if="restockOrders.length === 0" class="empty-state">
          {{ t('orders.submittedOrders.empty') }}
        </div>
        <div v-else class="table-container">
          <table class="restock-orders-table">
            <thead>
              <tr>
                <th>{{ t('orders.submittedOrders.table.orderNumber') }}</th>
                <th>{{ t('orders.submittedOrders.table.submittedDate') }}</th>
                <th>{{ t('orders.submittedOrders.table.items') }}</th>
                <th class="num">{{ t('orders.submittedOrders.table.total') }}</th>
                <th>{{ t('orders.submittedOrders.table.leadTime') }}</th>
                <th>{{ t('orders.submittedOrders.table.expectedDelivery') }}</th>
                <th>{{ t('orders.submittedOrders.table.status') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in restockOrders" :key="order.id">
                <td><strong>{{ order.order_number }}</strong></td>
                <td>{{ formatDate(order.submitted_date) }}</td>
                <td>
                  <details class="items-details">
                    <summary class="items-summary">
                      {{ t('orders.itemsCount', { count: order.items.length }) }}
                    </summary>
                    <div class="items-dropdown">
                      <div v-for="item in order.items" :key="item.sku" class="item-entry">
                        <span class="item-name">{{ translateProductName(item.name) }}</span>
                        <span class="item-meta">{{ t('orders.quantity') }}: {{ item.quantity }} @ {{ formatCurrencyWithDecimals(item.unit_cost, currentCurrency, 2) }}</span>
                      </div>
                    </div>
                  </details>
                </td>
                <td class="num"><strong>{{ formatCurrency(order.total_cost, currentCurrency) }}</strong></td>
                <td>{{ t('orders.submittedOrders.leadTime', { count: order.lead_time_days }) }}</td>
                <td>{{ formatDate(order.expected_delivery) }}</td>
                <td>
                  <span class="badge info">{{ t('orders.submittedOrders.status.submitted') }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('orders.allOrders') }} ({{ orders.length }})</h3>
        </div>
        <div class="table-container">
          <table class="orders-table">
            <thead>
              <tr>
                <th class="col-order-number">{{ t('orders.table.orderNumber') }}</th>
                <th class="col-customer">{{ t('orders.table.customer') }}</th>
                <th class="col-items">{{ t('orders.table.items') }}</th>
                <th class="col-status">{{ t('orders.table.status') }}</th>
                <th class="col-date">{{ t('orders.table.orderDate') }}</th>
                <th class="col-date">{{ t('orders.table.expectedDelivery') }}</th>
                <th class="col-value">{{ t('orders.table.totalValue') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in orders" :key="order.id">
                <td class="col-order-number"><strong>{{ order.order_number }}</strong></td>
                <td class="col-customer">{{ translateCustomerName(order.customer) }}</td>
                <td class="col-items">
                  <details class="items-details">
                    <summary class="items-summary">
                      {{ t('orders.itemsCount', { count: order.items.length }) }}
                    </summary>
                    <div class="items-dropdown">
                      <div v-for="(item, idx) in order.items" :key="idx" class="item-entry">
                        <span class="item-name">{{ translateProductName(item.name) }}</span>
                        <span class="item-meta">{{ t('orders.quantity') }}: {{ item.quantity }} @ {{ currencySymbol }}{{ item.unit_price }}</span>
                      </div>
                    </div>
                  </details>
                </td>
                <td class="col-status">
                  <span :class="['badge', getOrderStatusClass(order.status)]">
                    {{ t(`status.${order.status.toLowerCase()}`) }}
                  </span>
                </td>
                <td class="col-date">{{ formatDate(order.order_date) }}</td>
                <td class="col-date">{{ formatDate(order.expected_delivery) }}</td>
                <td class="col-value"><strong>{{ currencySymbol }}{{ order.total_value.toLocaleString() }}</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, watch, computed } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals } from '../utils/currency'

export default {
  name: 'Orders',
  setup() {
    const { t, currentCurrency, translateProductName, translateCustomerName } = useI18n()

    const currencySymbol = computed(() => {
      return currentCurrency.value === 'JPY' ? '¥' : '$'
    })
    const loading = ref(true)
    const error = ref(null)
    const orders = ref([])
    const restockOrders = ref([])
    const restockError = ref(null)
    const restockLoading = ref(true)

    // Use shared filters
    const {
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      getCurrentFilters
    } = useFilters()

    // Rapid filter changes can resolve out of order; only the latest request
    // may write state or clear the loading flag.
    let latestOrdersRequestId = 0

    const loadOrders = async () => {
      const requestId = ++latestOrdersRequestId
      try {
        loading.value = true
        error.value = null
        const filters = getCurrentFilters()
        const fetchedOrders = await api.getOrders(filters)
        if (requestId !== latestOrdersRequestId) return

        // Sort orders by order_date (earliest first)
        orders.value = fetchedOrders.sort((a, b) => {
          const dateA = new Date(a.order_date)
          const dateB = new Date(b.order_date)
          return dateA - dateB
        })
      } catch (err) {
        if (requestId !== latestOrdersRequestId) return
        error.value = 'Failed to load orders: ' + err.message
      } finally {
        if (requestId === latestOrdersRequestId) loading.value = false
      }
    }

    // Watch for filter changes and reload data
    watch([selectedPeriod, selectedLocation, selectedCategory, selectedStatus], () => {
      loadOrders()
    })

    // Count once per data change instead of re-filtering on every render.
    const orderCountsByStatus = computed(() => {
      const counts = { Delivered: 0, Shipped: 0, Processing: 0, Backordered: 0 }
      for (const order of orders.value) {
        if (order.status in counts) counts[order.status]++
      }
      return counts
    })

    const getOrderStatusClass = (status) => {
      const statusMap = {
        'Delivered': 'success',
        'Shipped': 'info',
        'Processing': 'warning',
        'Backordered': 'danger'
      }
      return statusMap[status] || 'info'
    }

    const formatDate = (dateString) => {
      const { currentLocale } = useI18n()
      const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
      // A date-only string ("2026-12-01") is parsed as UTC midnight, which shows
      // as the previous day west of UTC. Read it as local midnight instead.
      const isDateOnly = /^\d{4}-\d{2}-\d{2}$/.test(dateString)
      return new Date(isDateOnly ? `${dateString}T00:00:00` : dateString).toLocaleDateString(locale, {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    // Submitted restock orders are independent of filters and of the main orders
    // load, so a failure here only affects its own card.
    const loadRestockOrders = async () => {
      try {
        restockError.value = null
        restockOrders.value = await api.getRestockOrders()
      } catch (err) {
        restockError.value = t('orders.submittedOrders.loadError')
        console.error('Failed to load restock orders:', err)
      } finally {
        restockLoading.value = false
      }
    }

    onMounted(() => {
      loadOrders()
      loadRestockOrders()
    })

    return {
      t,
      loading,
      error,
      orders,
      orderCountsByStatus,
      getOrderStatusClass,
      formatDate,
      currencySymbol,
      currentCurrency,
      restockOrders,
      restockError,
      restockLoading,
      formatCurrency,
      formatCurrencyWithDecimals,
      translateProductName,
      translateCustomerName
    }
  }
}
</script>

<style scoped>
/*
 * Presentation only. Values come from src/styles/tokens.css. Stat cards,
 * cards, tables, badges, loading and error styles are global (App.vue).
 */

/* Fixed table layout to prevent column shifting. The column widths below
   are layout widths (they sum to the table's minimum width), not spacing,
   so they stay as px. The table scrolls inside .table-container when the
   card is narrower than that sum. */
.orders-table {
  table-layout: fixed;
  width: 100%;
}

.col-order-number { width: 130px; }
.col-customer { width: 180px; }
.col-items { width: 200px; }
.col-status { width: 130px; }
.col-date { width: 140px; }
.col-value { width: 120px; }

.col-customer {
  overflow-wrap: anywhere;
}

.col-date {
  font-variant-numeric: tabular-nums;
}

.col-value,
.num {
  text-align: right;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

/* Minimum width before the submitted-orders table scrolls in its card. */
.restock-orders-table {
  min-width: 760px;
}

.empty-state {
  text-align: center;
  padding: var(--space-8) var(--space-4);
  color: var(--color-text-secondary);
  font-size: var(--font-size-base);
}

/* Item expanders */
.items-details {
  position: relative;
}

.items-summary {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  cursor: pointer;
  color: var(--color-accent-text);
  font-weight: var(--font-weight-medium);
  list-style: none;
  user-select: none;
  border-radius: var(--radius-sm);
}

.items-summary::-webkit-details-marker {
  display: none;
}

/* CSS chevron instead of the old U+25B6 glyph, which iOS renders as a
   color emoji. Rotates 90 degrees when open, as before. */
.items-summary::before {
  content: '';
  flex-shrink: 0;
  width: 0;
  height: 0;
  border-top: var(--space-1) solid transparent;
  border-bottom: var(--space-1) solid transparent;
  border-left: calc(var(--space-1) * 1.5) solid currentColor;
  transition: transform var(--duration-base) var(--ease-standard);
}

.items-details[open] .items-summary::before {
  transform: rotate(90deg);
}

.items-summary:hover {
  color: var(--color-accent-hover);
  text-decoration: underline;
}

.items-summary:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

/* Dropdown panel: an overlay, so it is the one place a shadow is allowed. */
.items-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  /* Only needs to sit above the following table rows. */
  z-index: 1;
  margin-top: var(--space-2);
  background: var(--color-surface);
  border: var(--border);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-overlay);
  padding: var(--space-2);
  /* Capped by the viewport so the panel never forces a 320 px page wider. */
  min-width: min(300px, 80vw);
  max-width: min(400px, 90vw);
}

.item-entry {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: var(--space-2);
  border-bottom: var(--border);
  white-space: normal;
}

.item-entry:last-child {
  border-bottom: none;
}

.item-name {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text);
  overflow-wrap: anywhere;
}

.item-meta {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  font-variant-numeric: tabular-nums;
}

@media (max-width: 767px) {
  /* One status per row at phone width. */
  .stats-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  /* Tap target for the expander toggle. */
  .items-summary {
    min-height: var(--tap-target);
  }
}
</style>
