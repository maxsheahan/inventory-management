export default {
  // Navigation
  nav: {
    today: 'Today',
    todayOpen: '{count} open',
    overview: 'Overview',
    inventory: 'Inventory',
    orders: 'Orders',
    finance: 'Finance',
    demandForecast: 'Demand Forecast',
    restocking: 'Restocking',
    companyName: 'Catalyst Components',
    subtitle: 'Inventory Management System',
    // Sidebar chrome added by the UI redesign (presentation only)
    groups: {
      overview: 'Overview',
      operations: 'Operations',
      finance: 'Finance'
    },
    openMenu: 'Open navigation',
    closeMenu: 'Close navigation',
    collapse: 'Collapse sidebar',
    expand: 'Expand sidebar',
    mainNav: 'Main navigation'
  },

  // "Ask the floor" copilot panel
  copilot: {
    trigger: 'Ask the floor',
    title: 'Ask the floor',
    close: 'Close assistant',
    intro: 'Ask about stock, orders, backlog, and spending in plain language. Answers come from the live data in this app.',
    suggestionsLabel: 'Try asking',
    suggestions: {
      belowReorder: 'Which items are below their reorder point?',
      backorders: 'Which backordered orders could another warehouse cover?',
      q3Spend: 'What did we spend on procurement in Q3?',
      restockDraft: 'Draft a restock order for items with rising demand under $10,000'
    },
    you: 'You',
    assistant: 'Assistant',
    thinking: 'Checking inventory and orders...',
    lookedAt: 'Looked at: {sources}',
    tools: {
      search_inventory: 'inventory',
      search_orders: 'orders',
      get_backlog: 'backlog',
      get_demand_forecasts: 'demand forecasts',
      get_spending_overview: 'spending',
      find_transfer_options: 'stock at other warehouses',
      recommend_restock: 'restock plan',
      propose_restock_order: 'restock draft'
    },
    inputLabel: 'Your question',
    placeholder: 'Ask a question about the floor...',
    inputHint: 'Enter to send, Shift+Enter for a new line',
    send: 'Send',
    charCount: '{count} / {max}',
    retry: 'Try again',
    errorNetwork: 'Could not reach the server. Check that the backend is running.',
    errorGeneric: 'Something went wrong answering that question.',
    order: {
      badge: 'Review before creating',
      note: 'The assistant drafted this order. Nothing is placed until you click Create order.',
      sku: 'SKU',
      item: 'Item',
      qty: 'Qty',
      lineTotal: 'Line total',
      total: 'Total',
      reason: 'Why',
      create: 'Create order',
      creating: 'Creating...',
      created: 'Order {number} created',
      viewOrders: 'View in Orders',
      error: 'Could not create the order.'
    }
  },

  // Dashboard
  dashboard: {
    title: 'Overview',
    kpi: {
      title: 'Key Performance Indicators',
      inventoryTurnover: 'Inventory Turnover Rate',
      ordersFulfilled: 'Orders Fulfilled',
      orderFillRate: 'Order Fill Rate',
      revenue: 'Revenue (Orders)',
      revenueYTD: 'Revenue (Orders) YTD',
      revenueMTD: 'Revenue (Orders) MTD',
      avgProcessingTime: 'Avg Processing Time (Days)',
      goal: 'Goal'
    },
    summary: {
      title: 'Summary'
    },
    orderHealth: {
      title: 'Order Health',
      totalOrders: 'Total Orders',
      revenue: 'Revenue',
      avgOrderValue: 'Avg Order Value',
      onTimeRate: 'On-Time Rate',
      avgFulfillmentDays: 'Avg Fulfillment (Days)',
      total: 'Total'
    },
    ordersByMonth: {
      title: 'Orders by Month'
    },
    inventoryValue: {
      title: 'Inventory Value by Category'
    },
    inventoryShortages: {
      title: 'Inventory Shortages',
      noShortages: 'No inventory shortages - all orders can be fulfilled!',
      noData: 'No inventory data for selected filters',
      orderId: 'Order ID',
      sku: 'SKU',
      itemName: 'Item Name',
      quantityNeeded: 'Quantity Needed',
      quantityAvailable: 'Quantity Available',
      shortage: 'Shortage',
      daysDelayed: 'Days Delayed',
      priority: 'Priority',
      unitsShort: 'units short',
      days: 'days'
    },
    topProducts: {
      title: 'Top Products by Revenue',
      sku: 'SKU',
      product: 'Product',
      category: 'Category',
      warehouse: 'Warehouse',
      stockStatus: 'Stock Status',
      revenue: 'Revenue',
      unitsOrdered: 'Units Ordered',
      firstOrder: 'First Order',
      inStock: 'In Stock',
      lowStock: 'Low Stock'
    }
  },

  // Inventory
  inventory: {
    title: 'Inventory',
    description: 'Track and manage all inventory items',
    stockLevels: 'Stock Levels',
    skus: 'SKUs',
    searchPlaceholder: 'Search by item name...',
    clearSearch: 'Clear search',
    totalItems: 'Total Items',
    totalValue: 'Total Value',
    lowStockItems: 'Low Stock Items',
    warehouses: 'Warehouses',
    table: {
      sku: 'SKU',
      itemName: 'Item Name',
      name: 'Name',
      category: 'Category',
      warehouse: 'Warehouse',
      quantity: 'Quantity',
      quantityOnHand: 'Quantity on Hand',
      reorderPoint: 'Reorder Point',
      unitCost: 'Unit Cost',
      unitPrice: 'Unit Price',
      totalValue: 'Total Value',
      location: 'Location',
      status: 'Status'
    }
  },

  // Orders
  orders: {
    title: 'Orders',
    description: 'View and manage customer orders',
    allOrders: 'All Orders',
    totalOrders: 'Total Orders',
    totalRevenue: 'Total Revenue',
    avgOrderValue: 'Avg Order Value',
    onTimeDelivery: 'On-Time Delivery',
    itemsCount: '{count} items',
    quantity: 'Qty',
    submittedOrders: {
      title: 'Submitted Orders',
      empty: 'No restock orders have been submitted yet.',
      loadError: 'Could not load submitted orders.',
      leadTime: '{count} days',
      table: {
        orderNumber: 'Order Number',
        submittedDate: 'Submitted',
        items: 'Items',
        total: 'Total',
        leadTime: 'Lead Time',
        expectedDelivery: 'Expected Delivery',
        status: 'Status'
      },
      status: {
        submitted: 'Submitted'
      }
    },
    table: {
      orderNumber: 'Order Number',
      orderId: 'Order ID',
      orderDate: 'Order Date',
      date: 'Date',
      customer: 'Customer',
      category: 'Category',
      warehouse: 'Warehouse',
      items: 'Items',
      value: 'Value',
      totalValue: 'Total Value',
      status: 'Status',
      expectedDelivery: 'Expected Delivery',
      actualDelivery: 'Actual Delivery'
    }
  },

  // Finance/Spending
  finance: {
    title: 'Finance Dashboard',
    description: 'Track revenue, costs, and financial performance',
    totalRevenue: 'Total Revenue',
    totalCosts: 'Total Costs',
    netProfit: 'Net Profit',
    avgOrderValue: 'Avg Order Value',
    fromOrders: 'From {count} orders',
    costBreakdown: 'Procurement + Operational + Labor + Overhead',
    margin: 'margin',
    perOrderRevenue: 'Per order revenue',
    revenueVsCosts: {
      title: 'Monthly Revenue vs Costs',
      revenue: 'Revenue',
      costs: 'Total Costs'
    },
    monthlyCostFlow: {
      title: 'Monthly Cost Flow',
      procurement: 'Procurement',
      operational: 'Operational',
      labor: 'Labor',
      overhead: 'Overhead'
    },
    categorySpending: {
      title: 'Spending by Category',
      ofTotal: 'of total'
    },
    transactions: {
      title: 'Recent Transactions',
      id: 'ID',
      description: 'Description',
      vendor: 'Vendor',
      date: 'Date',
      amount: 'Amount'
    }
  },

  // Demand Forecast
  demand: {
    title: 'Demand Forecast',
    description: 'Analyze demand trends and forecasts',
    increasingDemand: 'Increasing Demand',
    stableDemand: 'Stable Demand',
    decreasingDemand: 'Decreasing Demand',
    itemsCount: '{count} items',
    more: 'more...',
    demandForecasts: 'Demand Forecasts',
    table: {
      sku: 'SKU',
      itemName: 'Item Name',
      currentDemand: 'Current Demand',
      forecastedDemand: 'Forecasted Demand',
      change: 'Change',
      trend: 'Trend',
      period: 'Period'
    }
  },

  // Filters
  filters: {
    reset: 'Reset all filters',
    toggle: 'Filters',
    timePeriod: 'Time Period',
    location: 'Location',
    category: 'Category',
    orderStatus: 'Order Status',
    all: 'All',
    allMonths: 'All Months'
  },

  // Statuses
  status: {
    delivered: 'Delivered',
    shipped: 'Shipped',
    processing: 'Processing',
    backordered: 'Backordered',
    inStock: 'In Stock',
    lowStock: 'Low Stock',
    adequate: 'Adequate'
  },

  // Restocking
  restocking: {
    title: 'Restocking',
    description: 'Choose a budget to see what to reorder, then place the order.',
    filtersNote: 'The global filters do not apply to this page.',
    budget: 'Budget',
    budgetHint: 'Drag to change how much you want to spend.',
    totalCost: 'Total Cost',
    remainingBudget: 'Remaining Budget',
    itemCount: 'Items to Order',
    longestLeadTime: 'Longest Lead Time',
    days: '{count} days',
    recommendedItems: 'Recommended Items',
    loadError: 'Failed to load recommendations: {message}',
    empty: 'This budget is too low for any recommended item. Increase the budget to see recommendations.',
    placeOrder: 'Place Order',
    placingOrder: 'Placing order...',
    orderSuccess: 'Order {orderNumber} submitted. Lead time: {leadTime} days.',
    viewOrder: 'View in Orders',
    table: {
      sku: 'SKU',
      item: 'Item',
      trend: 'Trend',
      quantity: 'Quantity',
      unitCost: 'Unit Cost',
      lineTotal: 'Line Total',
      leadTime: 'Lead Time (days)'
    }
  },

  // Trends
  trends: {
    increasing: 'increasing',
    stable: 'stable',
    decreasing: 'decreasing'
  },

  // Priority
  priority: {
    high: 'High',
    medium: 'Medium',
    low: 'Low'
  },

  // Categories
  categories: {
    circuitBoards: 'Circuit Boards',
    sensors: 'Sensors',
    actuators: 'Actuators',
    controllers: 'Controllers',
    powerSupplies: 'Power Supplies'
  },

  // Spending Categories
  spendingCategories: {
    rawMaterials: 'Raw Materials',
    components: 'Components',
    equipment: 'Equipment',
    consumables: 'Consumables'
  },

  // Warehouses
  warehouses: {
    sanFrancisco: 'San Francisco',
    london: 'London',
    tokyo: 'Tokyo'
  },

  // Months
  months: {
    jan: 'Jan',
    feb: 'Feb',
    mar: 'Mar',
    apr: 'Apr',
    may: 'May',
    jun: 'Jun',
    jul: 'Jul',
    aug: 'Aug',
    sep: 'Sep',
    oct: 'Oct',
    nov: 'Nov',
    dec: 'Dec',
    january: 'January',
    february: 'February',
    march: 'March',
    april: 'April',
    june: 'June',
    july: 'July',
    august: 'August',
    september: 'September',
    october: 'October',
    november: 'November',
    december: 'December'
  },

  // Profile Menu
  profile: {
    profileDetails: 'Profile Details',
    myTasks: 'My Tasks',
    logout: 'Logout'
  },

  // Profile Details Modal
  profileDetails: {
    title: 'Profile Details',
    email: 'Email',
    department: 'Department',
    location: 'Location',
    phone: 'Phone',
    joinDate: 'Join Date',
    employeeId: 'Employee ID',
    close: 'Close'
  },

  // Tasks Modal
  tasks: {
    title: 'My Tasks',
    taskTitle: 'Task Title',
    taskTitlePlaceholder: 'Enter task title...',
    priority: 'Priority',
    dueDate: 'Due Date',
    addTask: 'Add Task',
    noTasks: 'No tasks yet. Add your first task above!'
  },

  // Today: the ranked action queue
  today: {
    title: 'Today',
    asOf: 'Data as of {date}',
    summaryOne: '1 decision',
    summaryMany: '{count} decisions',
    summaryNone: 'No open decisions',
    summaryUrgent: '{count} urgent',
    listSeparator: ', ',
    lineItem: '{quantity} {sku}',
    severity: {
      high: 'Urgent',
      medium: 'Important',
      low: 'When you can'
    },
    kind: {
      transfer_backorder: 'Backorder transfer',
      overdue_backorders: 'Overdue backorders',
      low_stock: 'Low stock',
      restock_rising: 'Rising demand'
    },
    valueLabel: {
      transfer_backorder: 'order value',
      overdue_backorders: 'waiting',
      low_stock: 'to restore',
      restock_rising: 'to order'
    },
    transferBackorder: {
      title: 'Fill {order} from {source}',
      why: '{customer} has waited on {items} in {warehouse}; {source} can spare it ({value} order)',
      question: 'Plan a transfer of {items} from {source} to {warehouse} to fill {order}'
    },
    overdueBackorders: {
      title: '{count} backordered orders are past their promised date',
      titleOne: '1 backordered order is past its promised date',
      why: '{value} waiting; oldest {order} ({customer}), {days} days late'
    },
    lowStock: {
      title: 'Restore {sku} in {warehouse}',
      why: '{onHand} on hand, reorder point {reorder} ({shortfall} short)',
      transferFrom: '{source} can cover it',
      question: 'Plan a transfer of {shortfall} {sku} from {source} to {warehouse} to bring it back to its reorder point'
    },
    restockRising: {
      title: 'Restock {count} rising-demand items',
      titleOne: 'Restock 1 rising-demand item',
      why: "{value} covers next month's forecast increase",
      line: '{quantity} x {unitCost}',
      reviewNote: 'Review before creating: this places a {value} restock order.'
    },
    actions: {
      planTransfer: 'Plan transfer',
      createOrder: 'Create order',
      creating: 'Creating...',
      viewOrders: 'View orders',
      viewInventory: 'View inventory',
      done: 'Done',
      restore: 'Restore'
    },
    orderCreated: 'Order {number} created',
    orderError: 'Could not create the order.',
    showDone: 'Show {count} done',
    hideDone: 'Hide done',
    doneHeading: 'Done',
    loadingLabel: "Loading today's decisions",
    error: "Could not load today's decisions.",
    retry: 'Try again',
    emptyTitle: 'All clear',
    emptyBody: 'Nothing needs a decision today.',
    allDoneTitle: 'Everything is done',
    allDoneBody: 'You have handled every decision on today\'s list.'
  },

  // Language
  language: {
    english: 'English',
    japanese: 'Japanese',
    selectLanguage: 'Select Language'
  },

  // Common
  common: {
    loading: 'Loading...',
    error: 'Error',
    noData: 'No data available',
    viewDetails: 'View Details',
    close: 'Close',
    save: 'Save',
    cancel: 'Cancel',
    search: 'Search',
    filter: 'Filter',
    export: 'Export',
    items: 'items'
  }
}
