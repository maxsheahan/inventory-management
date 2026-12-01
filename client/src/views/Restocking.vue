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
        orderError.value = err.response?.data?.detail || err.message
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
.filters-note {
  margin-top: 0.25rem;
  font-size: 0.813rem;
  color: #64748b;
}

.budget-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 0.75rem;
}

.budget-label {
  font-size: 0.875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: #64748b;
}

.budget-value {
  font-size: 1.75rem;
  font-weight: 700;
  color: #0f172a;
  letter-spacing: -0.025em;
}

.budget-slider {
  width: 100%;
  accent-color: #2563eb;
}

.budget-scale {
  display: flex;
  justify-content: space-between;
  font-size: 0.75rem;
  color: #64748b;
}

.budget-hint {
  margin-top: 0.5rem;
  font-size: 0.813rem;
  color: #64748b;
}

.stats-grid {
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
}

.stat-value {
  font-size: 1.75rem;
}

.place-order-btn {
  padding: 0.5rem 1.25rem;
  background: #2563eb;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.15s ease;
}

.place-order-btn:hover:not(:disabled) {
  background: #1d4ed8;
}

.place-order-btn:disabled {
  background: #cbd5e1;
  color: #64748b;
  cursor: not-allowed;
}

.success-message {
  background: #ecfdf5;
  border: 1px solid #a7f3d0;
  color: #065f46;
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1rem;
  font-size: 0.938rem;
}

.success-message a {
  color: #047857;
  font-weight: 600;
  margin-left: 0.5rem;
}

.empty-state {
  text-align: center;
  padding: 2rem 1rem;
  color: #64748b;
  font-size: 0.938rem;
}

.restock-table {
  min-width: 640px;
}

.restock-table .num {
  text-align: right;
  white-space: nowrap;
}

@media (max-width: 480px) {
  .card-header {
    flex-wrap: wrap;
    gap: 0.75rem;
  }

  .place-order-btn {
    width: 100%;
  }

  .budget-value {
    font-size: 1.5rem;
  }
}
</style>
