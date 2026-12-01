<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
      <p class="filters-note">{{ t('restocking.filtersNote') }}</p>
    </div>

    <div v-if="initialLoading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="initError" class="error">{{ initError }}</div>
    <div v-else>
      <div class="card budget-card">
        <div class="budget-header">
          <label class="budget-label" for="budget-slider">{{ t('restocking.budget') }}</label>
          <span class="budget-value">{{ money(budget) }}</span>
        </div>
        <input
          id="budget-slider"
          class="budget-slider"
          type="range"
          min="0"
          :max="sliderMax"
          step="50"
          :value="budget"
          @input="onSliderInput"
        />
        <div class="budget-scale">
          <span>{{ money(0) }}</span>
          <span>{{ money(sliderMax) }}</span>
        </div>
        <p class="budget-hint">{{ t('restocking.budgetHint') }}</p>
      </div>

      <div v-if="error" class="error">{{ error }}</div>

      <div class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.totalCost') }}</div>
          <div class="stat-value">{{ money(recommendation.total_cost) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.remainingBudget') }}</div>
          <div class="stat-value">{{ money(recommendation.remaining_budget) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.itemCount') }}</div>
          <div class="stat-value">{{ recommendation.items.length }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.longestLeadTime') }}</div>
          <div class="stat-value">{{ t('restocking.days', { count: longestLeadTime }) }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.recommendedItems') }}</h3>
          <button
            class="place-order-btn"
            type="button"
            :disabled="recommendation.items.length === 0 || submitting || fetching || isStale || !!orderSuccess"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placingOrder') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="orderSuccess" class="success-message">
          {{ t('restocking.orderSuccess', { orderNumber: orderSuccess.order_number, leadTime: orderSuccess.lead_time_days }) }}
          <router-link to="/orders">{{ t('restocking.viewOrder') }}</router-link>
        </div>
        <div v-if="orderError" class="error">{{ orderError }}</div>

        <div v-if="recommendation.items.length === 0" class="empty-state">
          {{ t('restocking.empty') }}
        </div>
        <div v-else class="table-container">
          <table class="restock-table">
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.item') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th class="num">{{ t('restocking.table.quantity') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.lineTotal') }}</th>
                <th class="num">{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in recommendation.items" :key="item.sku">
                <td><strong>{{ item.sku }}</strong></td>
                <td>{{ translateProductName(item.name) }}</td>
                <td>
                  <span :class="['badge', item.trend]">{{ t(`trends.${item.trend}`) }}</span>
                </td>
                <td class="num">{{ item.quantity }}</td>
                <td class="num">{{ moneyExact(item.unit_cost) }}</td>
                <td class="num"><strong>{{ moneyExact(item.line_total) }}</strong></td>
                <td class="num">{{ item.lead_time_days }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals } from '../utils/currency'

const SLIDER_ROUNDING = 500
const DEBOUNCE_MS = 250

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, translateProductName } = useI18n()

    const initialLoading = ref(true)
    const initError = ref(null)
    const error = ref(null)
    const fetching = ref(false)
    const submitting = ref(false)
    const orderSuccess = ref(null)
    const orderError = ref(null)

    const sliderMax = ref(SLIDER_ROUNDING)
    const budget = ref(0)
    const recommendation = ref({ items: [], total_cost: 0, remaining_budget: 0 })

    let debounceTimer = null
    // Budget of the most recent request; responses for any other budget are stale.
    let latestRequestedBudget = null

    const longestLeadTime = computed(() => {
      return recommendation.value.items.reduce((max, item) => Math.max(max, item.lead_time_days), 0)
    })

    // True while the slider has moved but the matching recommendation has not arrived yet.
    const isStale = computed(() => recommendation.value.budget !== budget.value)

    const money = (amount) => formatCurrency(amount, currentCurrency.value)
    const moneyExact = (amount) => formatCurrencyWithDecimals(amount, currentCurrency.value, 2)

    // Dragging the slider fires many input events, so requests are debounced.
    // Responses can still arrive out of order, so each response is applied only
    // if it belongs to the latest requested budget.
    const fetchRecommendation = async (requestedBudget) => {
      latestRequestedBudget = requestedBudget
      fetching.value = true
      try {
        const data = await api.getRestockRecommendations(requestedBudget)
        if (requestedBudget !== latestRequestedBudget) return
        recommendation.value = data
        error.value = null
        orderSuccess.value = null
        orderError.value = null
      } catch (err) {
        if (requestedBudget !== latestRequestedBudget) return
        error.value = t('restocking.loadError', {
          message: err.response?.data?.detail || err.message
        })
        console.error('Restock recommendation error:', err)
      } finally {
        if (requestedBudget === latestRequestedBudget) fetching.value = false
      }
    }

    const onSliderInput = (event) => {
      budget.value = Number(event.target.value)
      scheduleFetch()
    }

    const scheduleFetch = () => {
      clearTimeout(debounceTimer)
      debounceTimer = setTimeout(() => fetchRecommendation(budget.value), DEBOUNCE_MS)
    }

    const loadInitial = async () => {
      try {
        // Budget 0 is a cheap way to learn max_useful_budget, which sizes the slider.
        const probe = await api.getRestockRecommendations(0)
        sliderMax.value = Math.max(
          SLIDER_ROUNDING,
          Math.ceil(probe.max_useful_budget / SLIDER_ROUNDING) * SLIDER_ROUNDING
        )
        budget.value = sliderMax.value
        await fetchRecommendation(budget.value)
      } catch (err) {
        initError.value = t('restocking.loadError', {
          message: err.response?.data?.detail || err.message
        })
        console.error('Restocking init error:', err)
      } finally {
        initialLoading.value = false
      }
    }

    const placeOrder = async () => {
      if (submitting.value || recommendation.value.items.length === 0) return
      submitting.value = true
      orderError.value = null
      orderSuccess.value = null
      try {
        orderSuccess.value = await api.createRestockOrder({
          budget: recommendation.value.budget,
          items: recommendation.value.items.map(i => ({ sku: i.sku, quantity: i.quantity }))
        })
      } catch (err) {
        // A 422 validation error carries `detail` as an array of objects that can
        // echo the submitted input; show a fixed readable message instead.
        const detail = err.response?.data?.detail
        if (typeof detail === 'string' && detail) {
          orderError.value = detail
        } else if (Array.isArray(detail) || err.response?.status === 422) {
          orderError.value = t('restocking.orderInvalid')
        } else {
          orderError.value = err.message
        }
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadInitial)
    onBeforeUnmount(() => clearTimeout(debounceTimer))

    return {
      t,
      initialLoading,
      initError,
      error,
      fetching,
      submitting,
      orderSuccess,
      orderError,
      sliderMax,
      budget,
      recommendation,
      longestLeadTime,
      isStale,
      money,
      moneyExact,
      onSliderInput,
      placeOrder,
      translateProductName
    }
  }
}
</script>

<style scoped>
/*
 * Presentation only. Values come from src/styles/tokens.css. Page header,
 * stat cards, cards, tables, badges, loading and error styles are global
 * (App.vue).
 */

.filters-note {
  margin-top: var(--space-1);
  font-size: var(--font-size-sm);
  color: var(--color-text-muted);
}

/* Budget card */
.budget-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: baseline;
  gap: var(--space-1) var(--space-4);
  margin-bottom: var(--space-3);
}

.budget-label {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-secondary);
}

.budget-value {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-tight);
  letter-spacing: var(--letter-spacing-tight);
  color: var(--color-text);
  font-variant-numeric: tabular-nums;
}

.budget-slider {
  display: block;
  width: 100%;
  height: var(--control-height);
  margin: 0;
  accent-color: var(--color-accent);
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.budget-slider:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.budget-scale {
  display: flex;
  justify-content: space-between;
  gap: var(--space-4);
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
  font-variant-numeric: tabular-nums;
}

.budget-hint {
  margin-top: var(--space-2);
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}

/* Four cards fit one row on desktop; values here are short money strings. */
.stats-grid {
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
}

.stat-card {
  min-width: 0;
}

.stat-value {
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}

/* Header row: title and button wrap instead of overflowing. */
.card-header {
  flex-wrap: wrap;
  gap: var(--space-3);
}

.place-order-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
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

.place-order-btn:hover:not(:disabled) {
  background: var(--color-accent-hover);
}

.place-order-btn:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.place-order-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.success-message {
  background: var(--color-success-soft);
  border: var(--border-width) solid var(--color-success);
  color: var(--color-success-strong);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  margin-bottom: var(--space-4);
  font-size: var(--font-size-base);
  overflow-wrap: anywhere;
}

.success-message a {
  color: var(--color-success-strong);
  font-weight: var(--font-weight-semibold);
  margin-left: var(--space-2);
  border-radius: var(--radius-sm);
}

.success-message a:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.empty-state {
  text-align: center;
  padding: var(--space-8) var(--space-4);
  color: var(--color-text-secondary);
  font-size: var(--font-size-base);
}

/* Minimum width before the table scrolls inside its card. */
.restock-table {
  min-width: 640px;
}

.restock-table .num {
  text-align: right;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

@media (max-width: 767px) {
  .stats-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .budget-value {
    font-size: var(--font-size-xl);
  }

  /* Taller hit area for the slider thumb on touch screens. */
  .budget-slider {
    height: var(--tap-target);
  }

  .place-order-btn {
    width: 100%;
    height: var(--tap-target);
  }
}
</style>
