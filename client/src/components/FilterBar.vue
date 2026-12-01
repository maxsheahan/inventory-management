<template>
  <div class="filters-bar">
    <div class="filters-container">
      <!-- Phones only: disclosure button with the number of active filters -->
      <button
        type="button"
        class="filters-toggle"
        aria-controls="filters-grid"
        :aria-expanded="filtersOpen ? 'true' : 'false'"
        @click="filtersOpen = !filtersOpen"
      >
        <svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true">
          <path d="M3.5 5.5h13M6 10h8M8.5 14.5h3" />
        </svg>
        <span>{{ t('filters.toggle') }}</span>
        <span v-if="activeFilterCount > 0" class="filters-count">{{ activeFilterCount }}</span>
      </button>

      <div id="filters-grid" class="filters-grid" :class="{ 'is-open': filtersOpen }">
        <div class="filter-group">
          <label for="filter-timePeriod">{{ t('filters.timePeriod') }}</label>
          <select id="filter-timePeriod" v-model="selectedPeriod" class="filter-select">
            <option value="all">{{ t('filters.allMonths') }}</option>
            <option value="2025-01">{{ t('months.january') }}</option>
            <option value="2025-02">{{ t('months.february') }}</option>
            <option value="2025-03">{{ t('months.march') }}</option>
            <option value="2025-04">{{ t('months.april') }}</option>
            <option value="2025-05">{{ t('months.may') }}</option>
            <option value="2025-06">{{ t('months.june') }}</option>
            <option value="2025-07">{{ t('months.july') }}</option>
            <option value="2025-08">{{ t('months.august') }}</option>
            <option value="2025-09">{{ t('months.september') }}</option>
            <option value="2025-10">{{ t('months.october') }}</option>
            <option value="2025-11">{{ t('months.november') }}</option>
            <option value="2025-12">{{ t('months.december') }}</option>
          </select>
        </div>

        <div class="filter-group">
          <label for="filter-location">{{ t('filters.location') }}</label>
          <select id="filter-location" v-model="selectedLocation" class="filter-select">
            <option value="all">{{ t('filters.all') }}</option>
            <option value="San Francisco">{{ t('warehouses.sanFrancisco') }}</option>
            <option value="London">{{ t('warehouses.london') }}</option>
            <option value="Tokyo">{{ t('warehouses.tokyo') }}</option>
          </select>
        </div>

        <div class="filter-group">
          <label for="filter-category">{{ t('filters.category') }}</label>
          <select id="filter-category" v-model="selectedCategory" class="filter-select">
            <option value="all">{{ t('filters.all') }}</option>
            <option value="circuit boards">{{ t('categories.circuitBoards') }}</option>
            <option value="sensors">{{ t('categories.sensors') }}</option>
            <option value="actuators">{{ t('categories.actuators') }}</option>
            <option value="controllers">{{ t('categories.controllers') }}</option>
            <option value="power supplies">{{ t('categories.powerSupplies') }}</option>
          </select>
        </div>

        <div class="filter-group">
          <label for="filter-orderStatus">{{ t('filters.orderStatus') }}</label>
          <select id="filter-orderStatus" v-model="selectedStatus" class="filter-select">
            <option value="all">{{ t('filters.all') }}</option>
            <option value="delivered">{{ t('status.delivered') }}</option>
            <option value="shipped">{{ t('status.shipped') }}</option>
            <option value="processing">{{ t('status.processing') }}</option>
            <option value="backordered">{{ t('status.backordered') }}</option>
          </select>
        </div>
      </div>

      <button
        type="button"
        class="reset-filters-btn"
        @click="resetFilters"
        :disabled="!hasActiveFilters"
        :title="t('filters.reset')"
        :aria-label="t('filters.reset')"
      >
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
          <path fill-rule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z" clip-rule="evenodd" />
        </svg>
      </button>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'

export default {
  name: 'FilterBar',
  setup() {
    const {
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      hasActiveFilters,
      resetFilters
    } = useFilters()

    const { t } = useI18n()

    // Phone-only disclosure state; desktop always shows the selects
    const filtersOpen = ref(false)

    // Display only: how many of the four filters differ from 'all'
    const activeFilterCount = computed(() => {
      return [selectedPeriod, selectedLocation, selectedCategory, selectedStatus]
        .filter(filter => filter.value !== 'all').length
    })

    return {
      t,
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      hasActiveFilters,
      resetFilters,
      filtersOpen,
      activeFilterCount
    }
  }
}
</script>

<style scoped>
/* Sticky toolbar at the top of the content column */
.filters-bar {
  position: sticky;
  top: 0;
  /* Just under the sidebar so its footer dropdowns always paint above the toolbar */
  z-index: calc(var(--z-sidebar) - 1);
  background: var(--color-surface);
  border-bottom: var(--border);
}

.filters-container {
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: var(--space-3) var(--page-padding-x);
  display: flex;
  align-items: center;
  gap: var(--space-4);
}

.filters-grid {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-2) var(--space-5);
  flex: 1;
  min-width: 0;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.filter-group label {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-secondary);
  white-space: nowrap;
}

.filter-select {
  height: var(--control-height-sm);
  min-width: 140px;
  padding: 0 var(--space-2);
  border: var(--border-width) solid var(--color-border-control);
  border-radius: var(--radius-md);
  background: var(--color-surface);
  color: var(--color-text);
  font-family: inherit;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  cursor: pointer;
  transition: border-color var(--duration-fast) var(--ease-standard);
}

.filter-select:hover {
  border-color: var(--color-text-muted);
}

.reset-filters-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: var(--control-height-sm);
  height: var(--control-height-sm);
  flex-shrink: 0;
  background: var(--color-surface);
  border: var(--border-width) solid var(--color-border-control);
  border-radius: var(--radius-md);
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: background-color var(--duration-fast) var(--ease-standard),
    color var(--duration-fast) var(--ease-standard);
}

.reset-filters-btn:hover:not(:disabled) {
  background: var(--color-surface-hover);
  color: var(--color-text);
}

.reset-filters-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.reset-filters-btn svg {
  width: 18px;
  height: 18px;
}

.filters-toggle {
  display: none;
}

/* Phones: filters collapse behind a disclosure button; selects stack full width */
@media (max-width: 767px) {
  .filters-bar {
    top: var(--topbar-height);
  }

  .filters-container {
    flex-wrap: wrap;
    gap: var(--space-2);
    padding: var(--space-2) var(--page-padding-x);
  }

  .filters-toggle {
    display: inline-flex;
    align-items: center;
    gap: var(--space-2);
    flex: 1;
    min-width: 0;
    min-height: var(--tap-target);
    padding: 0 var(--space-3);
    background: var(--color-surface);
    border: var(--border-width) solid var(--color-border-control);
    border-radius: var(--radius-md);
    color: var(--color-text);
    font-family: inherit;
    font-size: var(--font-size-base);
    font-weight: var(--font-weight-medium);
    cursor: pointer;
  }

  .filters-count {
    min-width: var(--space-5);
    padding: 0 var(--space-2);
    border-radius: var(--radius-full);
    background: var(--color-accent);
    color: var(--color-text-inverse);
    font-size: var(--font-size-xs);
    font-weight: var(--font-weight-semibold);
    font-variant-numeric: tabular-nums;
    text-align: center;
  }

  .reset-filters-btn {
    width: var(--tap-target);
    height: var(--tap-target);
    order: 2;
  }

  .filters-grid {
    display: none;
    order: 3;
    flex-basis: 100%;
    flex-direction: column;
    align-items: stretch;
    gap: var(--space-3);
    padding-bottom: var(--space-2);
  }

  .filters-grid.is-open {
    display: flex;
  }

  .filter-group {
    flex-direction: column;
    align-items: stretch;
    gap: var(--space-1);
  }

  .filter-select {
    width: 100%;
    min-width: 0;
    height: var(--tap-target);
    font-size: var(--font-size-md);
  }
}
</style>
