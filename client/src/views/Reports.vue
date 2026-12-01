<template>
  <div class="reports">
    <div class="page-header">
      <h2>{{ t('reports.title') }}</h2>
      <p>{{ t('reports.subtitle') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('reports.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else-if="isEmpty" class="loading">{{ t('reports.empty') }}</div>
    <div v-else>
      <!-- Quarterly Performance -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.quarterly.title') }}</h3>
        </div>
        <div class="table-container">
          <table class="reports-table">
            <thead>
              <tr>
                <th>{{ t('reports.quarterly.quarter') }}</th>
                <th class="num">{{ t('reports.quarterly.totalOrders') }}</th>
                <th class="num">{{ t('reports.quarterly.totalRevenue') }}</th>
                <th class="num">{{ t('reports.quarterly.avgOrderValue') }}</th>
                <th class="num">{{ t('reports.quarterly.fulfillmentRate') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="q in quarterlyData" :key="q.quarter">
                <td><strong>{{ formatQuarter(q.quarter) }}</strong></td>
                <td class="num">{{ q.total_orders }}</td>
                <td class="num">{{ money(q.total_revenue) }}</td>
                <td class="num">{{ money(q.avg_order_value) }}</td>
                <td class="num">
                  <span :class="getFulfillmentClass(q.fulfillment_rate)">
                    {{ q.fulfillment_rate }}%
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Monthly Trends Chart -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.trend.title') }}</h3>
        </div>
        <div class="chart-container">
          <div class="bar-chart">
            <div v-for="month in monthlyData" :key="month.month" class="bar-wrapper">
              <div class="bar-container">
                <div
                  class="bar"
                  role="img"
                  :aria-label="t('reports.trend.barLabel', { month: formatMonth(month.month), revenue: money(month.revenue) })"
                  :style="{ height: getBarHeight(month.revenue) + 'px' }"
                  :title="money(month.revenue)"
                ></div>
              </div>
              <div class="bar-label">{{ formatMonth(month.month) }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Month-over-Month Comparison -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('reports.mom.title') }}</h3>
        </div>
        <div class="table-container">
          <table class="reports-table">
            <thead>
              <tr>
                <th>{{ t('reports.mom.month') }}</th>
                <th class="num">{{ t('reports.mom.orders') }}</th>
                <th class="num">{{ t('reports.mom.revenue') }}</th>
                <th class="num">{{ t('reports.mom.change') }}</th>
                <th class="num">{{ t('reports.mom.growthRate') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in monthRows" :key="row.month">
                <td><strong>{{ formatMonth(row.month) }}</strong></td>
                <td class="num">{{ row.order_count }}</td>
                <td class="num">{{ money(row.revenue) }}</td>
                <td class="num">
                  <span v-if="row.hasPrevious" :class="row.changeClass">{{ row.changeText }}</span>
                  <span v-else>-</span>
                </td>
                <td class="num">
                  <span v-if="row.hasPrevious" :class="row.changeClass">{{ row.growthText }}</span>
                  <span v-else>-</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Summary Stats -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.totalRevenue') }}</div>
          <div class="stat-value">{{ money(totalRevenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.avgMonthlyRevenue') }}</div>
          <div class="stat-value">{{ money(avgMonthlyRevenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.totalOrders') }}</div>
          <div class="stat-value">{{ totalOrders }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('reports.stats.bestQuarter') }}</div>
          <div class="stat-value">{{ bestQuarter }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

// Bar track height in px; matches .bar-container in the scoped styles.
const BAR_MAX_HEIGHT = 200

// Keys of the shared months.* locale entries, indexed by month number - 1.
const MONTH_KEYS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']

export default {
  name: 'Reports',
  setup() {
    const { t, currentCurrency } = useI18n()
    const {
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      getCurrentFilters
    } = useFilters()

    const loading = ref(true)
    const error = ref(null)
    const quarterlyData = ref([])
    const monthlyData = ref([])

    // Currency follows the language switch (USD in en, JPY in ja).
    const money = (amount) => formatCurrencyWithDecimals(amount, currentCurrency.value, 2)

    // Counter so a slow older response cannot overwrite a newer one.
    let requestId = 0

    const loadData = async () => {
      const id = ++requestId
      loading.value = true
      error.value = null
      try {
        const filters = getCurrentFilters()
        const [quarterly, monthly] = await Promise.all([
          api.getQuarterlyReports(filters),
          api.getMonthlyTrends(filters)
        ])
        if (id !== requestId) return
        quarterlyData.value = quarterly
        monthlyData.value = monthly
      } catch (err) {
        if (id !== requestId) return
        error.value = t('reports.loadError', { message: err.message })
        console.error('Failed to load reports:', err)
      } finally {
        // Only the latest request controls the spinner.
        if (id === requestId) loading.value = false
      }
    }

    // Reload when any global filter changes
    watch([selectedPeriod, selectedLocation, selectedCategory, selectedStatus], () => {
      loadData()
    })

    onMounted(() => {
      loadData()
    })

    const isEmpty = computed(() => quarterlyData.value.length === 0 && monthlyData.value.length === 0)

    const totalRevenue = computed(() => monthlyData.value.reduce((sum, m) => sum + m.revenue, 0))
    const totalOrders = computed(() => monthlyData.value.reduce((sum, m) => sum + m.order_count, 0))
    const avgMonthlyRevenue = computed(() =>
      monthlyData.value.length > 0 ? totalRevenue.value / monthlyData.value.length : 0
    )
    const maxRevenue = computed(() => Math.max(0, ...monthlyData.value.map(m => m.revenue)))

    const formatQuarter = (quarterStr) => {
      // API sends 'Q1-2025'; fall back to the raw string if the shape ever differs.
      const match = /^Q(\d)-(\d{4})$/.exec(quarterStr)
      if (!match) return quarterStr
      return t('reports.quarterLabel', { n: match[1], year: match[2] })
    }

    const bestQuarter = computed(() => {
      let best = null
      for (const q of quarterlyData.value) {
        if (best === null || q.total_revenue > best.total_revenue) best = q
      }
      return best && best.total_revenue > 0 ? formatQuarter(best.quarter) : t('reports.notAvailable')
    })

    const formatMonth = (monthStr) => {
      // API sends 'YYYY-MM'
      const [year, month] = monthStr.split('-')
      const key = MONTH_KEYS[parseInt(month, 10) - 1]
      if (!key) return monthStr
      return t('reports.monthLabel', { month: t('months.' + key), year })
    }

    const getBarHeight = (revenue) => {
      if (maxRevenue.value === 0) return 0
      return (revenue / maxRevenue.value) * BAR_MAX_HEIGHT
    }

    const getFulfillmentClass = (rate) => {
      if (rate >= 90) return 'badge success'
      if (rate >= 75) return 'badge warning'
      return 'badge danger'
    }

    // Month-over-month rows carry their previous month's revenue so the
    // template never indexes into the array.
    const monthRows = computed(() => monthlyData.value.map((month, index) => {
      const hasPrevious = index > 0
      const previous = hasPrevious ? monthlyData.value[index - 1].revenue : 0
      const change = month.revenue - previous
      const sign = change > 0 ? '+' : change < 0 ? '-' : ''
      let growthText = t('reports.notAvailable')
      if (previous !== 0) {
        const rate = (change / previous) * 100
        growthText = (rate > 0 ? '+' : '') + rate.toFixed(1) + '%'
      }
      return {
        ...month,
        hasPrevious,
        changeText: sign + money(Math.abs(change)),
        changeClass: change > 0 ? 'positive-change' : change < 0 ? 'negative-change' : '',
        growthText
      }
    }))

    return {
      t,
      loading,
      error,
      isEmpty,
      quarterlyData,
      monthlyData,
      monthRows,
      totalRevenue,
      avgMonthlyRevenue,
      totalOrders,
      bestQuarter,
      money,
      formatQuarter,
      formatMonth,
      getBarHeight,
      getFulfillmentClass
    }
  }
}
</script>

<style scoped>
/* All values come from styles/tokens.css. The old scoped copies of .card,
   .card-title, .stat-card, .stat-label, .stat-value, .badge, .loading and
   .error were removed: the global App.vue versions now style them. */

/* Numeric table columns: right-aligned with fixed-width digits. */
.reports-table th.num,
.reports-table td.num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.reports-table td {
  white-space: nowrap;
}

/* The bar chart scrolls inside its card on narrow screens, never the page. */
.chart-container {
  padding: var(--space-6) var(--space-4) var(--space-2);
  min-height: 300px;
  overflow-x: auto;
}

/* Chart geometry is unchanged: 250px row, 200px bar track (matches the
   200px max that getBarHeight returns), bars up to 80px wide. */
.bar-chart {
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  height: 250px;
  gap: var(--space-2);
  min-width: 36rem; /* keeps 12 bars and rotated labels readable; scrolls below this */
}

.bar-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  max-width: 80px;
}

.bar-container {
  height: 200px;
  display: flex;
  align-items: flex-end;
  width: 100%;
}

.bar {
  width: 100%;
  background: var(--color-accent);
  border-radius: var(--radius-sm) var(--radius-sm) 0 0;
  transition: background-color var(--duration-fast) var(--ease-standard);
  cursor: pointer;
}

.bar:hover {
  background: var(--color-accent-hover);
}

.bar-label {
  margin-top: var(--space-6);
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  text-align: center;
  transform: rotate(-45deg);
  white-space: nowrap;
}

.positive-change {
  color: var(--color-success-strong);
  font-weight: var(--font-weight-semibold);
}

.negative-change {
  color: var(--color-danger-strong);
  font-weight: var(--font-weight-semibold);
}

.stats-grid > .stat-card {
  min-width: 0;
}

.stat-value {
  font-variant-numeric: tabular-nums;
}

@media (max-width: 767px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }

  .chart-container {
    padding-left: 0;
    padding-right: 0;
  }
}
</style>
