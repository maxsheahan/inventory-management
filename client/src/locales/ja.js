export default {
  // Navigation
  nav: {
    today: '今日',
    todayOpen: '未対応 {count}件',
    overview: '概要',
    inventory: '在庫',
    orders: '注文',
    finance: '財務',
    demandForecast: '需要予測',
    restocking: '補充発注',
    companyName: '触媒コンポーネンツ',
    subtitle: '在庫管理システム',
    // Sidebar chrome added by the UI redesign (presentation only)
    groups: {
      overview: '概要',
      operations: 'オペレーション',
      finance: '財務'
    },
    openMenu: 'ナビゲーションを開く',
    closeMenu: 'ナビゲーションを閉じる',
    collapse: 'サイドバーを折りたたむ',
    expand: 'サイドバーを展開する',
    mainNav: 'メインナビゲーション'
  },

  // 「現場に聞く」アシスタントパネル
  copilot: {
    trigger: '現場に聞く',
    title: '現場に聞く',
    close: 'アシスタントを閉じる',
    intro: '在庫、注文、バックログ、支出について自然な言葉で質問できます。回答はこのアプリの最新データに基づきます。',
    suggestionsLabel: '質問の例',
    suggestions: {
      belowReorder: '発注点を下回っている品目はどれですか？',
      backorders: '他の倉庫で対応できる入荷待ちの注文はどれですか？',
      q3Spend: '第3四半期の調達支出はいくらでしたか？',
      restockDraft: '需要が増加している品目について、10,000ドル以内で補充発注の下書きを作成してください'
    },
    you: 'あなた',
    assistant: 'アシスタント',
    thinking: '在庫と注文を確認しています...',
    lookedAt: '参照したデータ：{sources}',
    tools: {
      search_inventory: '在庫',
      search_orders: '注文',
      get_backlog: 'バックログ',
      get_demand_forecasts: '需要予測',
      get_spending_overview: '支出',
      find_transfer_options: '他倉庫の在庫',
      recommend_restock: '補充計画',
      propose_restock_order: '補充発注の下書き'
    },
    inputLabel: '質問',
    placeholder: '現場について質問してください...',
    inputHint: 'Enterで送信、Shift+Enterで改行',
    send: '送信',
    charCount: '{count} / {max}',
    retry: '再試行',
    errorNetwork: 'サーバーに接続できません。バックエンドが起動しているか確認してください。',
    errorGeneric: '質問への回答中にエラーが発生しました。',
    order: {
      badge: '作成前に確認してください',
      note: 'この注文はアシスタントが下書きしたものです。「注文を作成」をクリックするまで発注されません。',
      sku: 'SKU',
      item: '品目',
      qty: '数量',
      lineTotal: '小計',
      total: '合計',
      reason: '理由',
      create: '注文を作成',
      creating: '作成中...',
      created: '注文 {number} を作成しました',
      viewOrders: '注文一覧で見る',
      error: '注文を作成できませんでした。'
    }
  },

  // Dashboard
  dashboard: {
    title: '概要',
    kpi: {
      title: '主要業績評価指標',
      inventoryTurnover: '在庫回転率',
      ordersFulfilled: '注文履行数',
      orderFillRate: '注文充足率',
      revenue: '収益（注文）',
      revenueYTD: '収益（注文）年初来',
      revenueMTD: '収益（注文）月初来',
      avgProcessingTime: '平均処理時間（日）',
      goal: '目標'
    },
    summary: {
      title: '概要'
    },
    orderHealth: {
      title: '注文状況',
      totalOrders: '総注文数',
      revenue: '収益',
      avgOrderValue: '平均注文額',
      onTimeRate: '定時配達率',
      avgFulfillmentDays: '平均履行日数',
      total: '合計'
    },
    ordersByMonth: {
      title: '月別注文数'
    },
    inventoryValue: {
      title: 'カテゴリ別在庫価値'
    },
    inventoryShortages: {
      title: '在庫不足',
      noShortages: '在庫不足なし - すべての注文を履行できます！',
      noData: '選択したフィルターのデータがありません',
      orderId: '注文ID',
      sku: 'SKU',
      itemName: '品目名',
      quantityNeeded: '必要数量',
      quantityAvailable: '在庫数量',
      shortage: '不足',
      daysDelayed: '遅延日数',
      priority: '優先度',
      unitsShort: '単位不足',
      days: '日'
    },
    topProducts: {
      title: '収益別トップ製品',
      sku: 'SKU',
      product: '製品',
      category: 'カテゴリ',
      warehouse: '倉庫',
      stockStatus: '在庫状況',
      revenue: '収益',
      unitsOrdered: '注文数量',
      firstOrder: '初回注文',
      inStock: '在庫あり',
      lowStock: '在庫僅少'
    }
  },

  // Inventory
  inventory: {
    title: '在庫',
    description: 'すべての在庫品目の追跡と管理',
    stockLevels: '在庫レベル',
    skus: 'SKU',
    searchPlaceholder: '品目名で検索...',
    clearSearch: '検索をクリア',
    totalItems: '総品目数',
    totalValue: '総価値',
    lowStockItems: '在庫僅少品目',
    warehouses: '倉庫',
    table: {
      sku: 'SKU',
      itemName: '品目名',
      name: '名前',
      category: 'カテゴリ',
      warehouse: '倉庫',
      quantity: '数量',
      quantityOnHand: '手持在庫数',
      reorderPoint: '再注文点',
      unitCost: '単価',
      unitPrice: '単価',
      totalValue: '総価値',
      location: '場所',
      status: 'ステータス'
    }
  },

  // Orders
  orders: {
    title: '注文',
    description: '顧客注文の表示と管理',
    allOrders: 'すべての注文',
    totalOrders: '総注文数',
    totalRevenue: '総収益',
    avgOrderValue: '平均注文額',
    onTimeDelivery: '定時配達',
    itemsCount: '{count}件',
    quantity: '数量',
    submittedOrders: {
      title: '発注済みの補充注文',
      empty: '送信済みの補充発注はまだありません。',
      loadError: '発注済みの補充注文を読み込めませんでした。',
      leadTime: '{count}日',
      table: {
        orderNumber: '注文番号',
        submittedDate: '発注日',
        items: '品目',
        total: '合計',
        leadTime: 'リードタイム',
        expectedDelivery: '納品予定日',
        status: 'ステータス'
      },
      status: {
        submitted: '発注済み'
      }
    },
    table: {
      orderNumber: '注文番号',
      orderId: '注文ID',
      orderDate: '注文日',
      date: '日付',
      customer: '顧客',
      category: 'カテゴリ',
      warehouse: '倉庫',
      items: '品目',
      value: '価格',
      totalValue: '合計金額',
      status: 'ステータス',
      expectedDelivery: '予定配達日',
      actualDelivery: '実際の配達日'
    }
  },

  // Finance/Spending
  finance: {
    title: '財務ダッシュボード',
    description: '収益、コスト、財務パフォーマンスの追跡',
    totalRevenue: '総収益',
    totalCosts: '総コスト',
    netProfit: '純利益',
    avgOrderValue: '平均注文額',
    fromOrders: '{count}件の注文から',
    costBreakdown: '調達 + 運営 + 人件費 + 間接費',
    margin: 'マージン',
    perOrderRevenue: '注文あたりの収益',
    revenueVsCosts: {
      title: '月別収益対コスト',
      revenue: '収益',
      costs: '総コスト'
    },
    monthlyCostFlow: {
      title: '月別コストフロー',
      procurement: '調達',
      operational: '運営',
      labor: '人件費',
      overhead: '間接費'
    },
    categorySpending: {
      title: 'カテゴリ別支出',
      ofTotal: '全体の'
    },
    transactions: {
      title: '最近の取引',
      id: 'ID',
      description: '説明',
      vendor: 'ベンダー',
      date: '日付',
      amount: '金額'
    }
  },

  // Demand Forecast
  demand: {
    title: '需要予測',
    description: '需要動向の分析と将来のニーズの予測',
    increasingDemand: '需要増加',
    stableDemand: '需要安定',
    decreasingDemand: '需要減少',
    itemsCount: '{count}件',
    more: 'さらに...',
    demandForecasts: '需要予測',
    table: {
      sku: 'SKU',
      itemName: '品目名',
      currentDemand: '現在の需要',
      forecastedDemand: '予測需要',
      change: '変化',
      trend: 'トレンド',
      period: '期間'
    }
  },

  // Filters
  filters: {
    reset: 'すべてのフィルターをリセット',
    toggle: 'フィルター',
    timePeriod: '期間',
    location: '場所',
    category: 'カテゴリ',
    orderStatus: '注文ステータス',
    all: 'すべて',
    allMonths: 'すべての月'
  },

  // Statuses
  status: {
    delivered: '配達済み',
    shipped: '出荷済み',
    processing: '処理中',
    backordered: 'バックオーダー',
    inStock: '在庫あり',
    lowStock: '在庫僅少',
    adequate: '適量'
  },

  // 補充発注
  restocking: {
    title: '補充発注',
    description: '予算を選ぶと発注すべき品目が表示されます。内容を確認して発注してください。',
    filtersNote: 'このページにはグローバルフィルターは適用されません。',
    budget: '予算',
    budgetHint: 'スライダーを動かして予算を調整します。',
    totalCost: '合計コスト',
    remainingBudget: '残りの予算',
    itemCount: '発注品目数',
    longestLeadTime: '最長リードタイム',
    days: '{count}日',
    recommendedItems: '推奨品目',
    loadError: '推奨内容の読み込みに失敗しました: {message}',
    empty: 'この予算では推奨品目を発注できません。予算を増やしてください。',
    placeOrder: '発注する',
    placingOrder: '発注中...',
    orderSuccess: '注文 {orderNumber} を送信しました。リードタイム: {leadTime}日',
    viewOrder: '注文ページで確認',
    table: {
      sku: 'SKU',
      item: '品目',
      trend: 'トレンド',
      quantity: '数量',
      unitCost: '単価',
      lineTotal: '小計',
      leadTime: 'リードタイム（日）'
    }
  },

  // Trends
  trends: {
    increasing: '増加',
    stable: '安定',
    decreasing: '減少'
  },

  // Priority
  priority: {
    high: '高',
    medium: '中',
    low: '低'
  },

  // Categories
  categories: {
    circuitBoards: '回路基板',
    sensors: 'センサー',
    actuators: 'アクチュエータ',
    controllers: 'コントローラー',
    powerSupplies: '電源'
  },

  // Spending Categories
  spendingCategories: {
    rawMaterials: '原材料',
    components: '部品',
    equipment: '設備',
    consumables: '消耗品'
  },

  // Warehouses
  warehouses: {
    sanFrancisco: 'サンフランシスコ',
    london: 'ロンドン',
    tokyo: '東京'
  },

  // Months
  months: {
    jan: '1月',
    feb: '2月',
    mar: '3月',
    apr: '4月',
    may: '5月',
    jun: '6月',
    jul: '7月',
    aug: '8月',
    sep: '9月',
    oct: '10月',
    nov: '11月',
    dec: '12月',
    january: '1月',
    february: '2月',
    march: '3月',
    april: '4月',
    june: '6月',
    july: '7月',
    august: '8月',
    september: '9月',
    october: '10月',
    november: '11月',
    december: '12月'
  },

  // Profile Menu
  profile: {
    profileDetails: 'プロフィール詳細',
    myTasks: 'マイタスク',
    logout: 'ログアウト'
  },

  // Profile Details Modal
  profileDetails: {
    title: 'プロフィール詳細',
    email: 'メールアドレス',
    department: '部署',
    location: '勤務地',
    phone: '電話番号',
    joinDate: '入社日',
    employeeId: '社員ID',
    close: '閉じる'
  },

  // Tasks Modal
  tasks: {
    title: 'マイタスク',
    taskTitle: 'タスク名',
    taskTitlePlaceholder: 'タスク名を入力...',
    priority: '優先度',
    dueDate: '期限',
    addTask: 'タスクを追加',
    noTasks: 'タスクがありません。上記からタスクを追加してください！'
  },

  // 今日: 優先順位付きのアクション一覧
  today: {
    title: '今日',
    asOf: 'データ基準日: {date}',
    summaryOne: '判断事項 1件',
    summaryMany: '判断事項 {count}件',
    summaryNone: '未対応の判断事項はありません',
    summaryUrgent: 'うち緊急 {count}件',
    listSeparator: '、',
    lineItem: '{sku} {quantity}個',
    severity: {
      high: '緊急',
      medium: '重要',
      low: '余裕があれば'
    },
    kind: {
      transfer_backorder: '入荷待ちの倉庫間移動',
      overdue_backorders: '納期超過の入荷待ち',
      low_stock: '在庫不足',
      restock_rising: '需要増加'
    },
    valueLabel: {
      transfer_backorder: '注文額',
      overdue_backorders: '保留中',
      low_stock: '補充額',
      restock_rising: '発注額'
    },
    transferBackorder: {
      title: '{order}を{source}から出荷',
      why: '{customer}は{warehouse}で{items}を待っています。{source}から融通できます(注文額 {value})',
      question: '{order}を満たすため、{items}を{source}から{warehouse}へ移動する計画を立ててください'
    },
    overdueBackorders: {
      title: '入荷待ちの注文 {count}件が納期を過ぎています',
      titleOne: '入荷待ちの注文 1件が納期を過ぎています',
      why: '{value}が保留中。最も古いのは{order}({customer})、{days}日遅延'
    },
    lowStock: {
      title: '{warehouse}の{sku}を補充',
      why: '在庫 {onHand}、発注点 {reorder}({shortfall}不足)',
      transferFrom: '{source}から補えます',
      question: '{sku}を発注点まで戻すため、{shortfall}個を{source}から{warehouse}へ移動する計画を立ててください'
    },
    restockRising: {
      title: '需要が伸びている {count}品目を補充',
      titleOne: '需要が伸びている 1品目を補充',
      why: '{value}で来月の予測増加分をまかなえます',
      line: '{quantity} x {unitCost}',
      reviewNote: '作成前にご確認ください: {value}の補充発注が確定します。'
    },
    actions: {
      planTransfer: '移動を計画',
      createOrder: '発注を作成',
      creating: '作成中...',
      viewOrders: '注文を見る',
      viewInventory: '在庫を見る',
      done: '完了',
      restore: '元に戻す'
    },
    orderCreated: '発注 {number} を作成しました',
    orderError: '発注を作成できませんでした。',
    showDone: '完了済み {count}件を表示',
    hideDone: '完了済みを隠す',
    doneHeading: '完了済み',
    loadingLabel: '今日の判断事項を読み込み中',
    error: '今日の判断事項を読み込めませんでした。',
    retry: '再試行',
    emptyTitle: '問題なし',
    emptyBody: '今日判断が必要な項目はありません。',
    allDoneTitle: 'すべて完了しました',
    allDoneBody: '今日のリストの判断事項はすべて対応済みです。'
  },

  // Language
  language: {
    english: 'English',
    japanese: '日本語',
    selectLanguage: '言語を選択'
  },

  // Common
  common: {
    loading: '読み込み中...',
    error: 'エラー',
    noData: 'データがありません',
    viewDetails: '詳細を見る',
    close: '閉じる',
    save: '保存',
    cancel: 'キャンセル',
    search: '検索',
    filter: 'フィルター',
    export: 'エクスポート',
    items: '件'
  },

  // Product Names
  productNames: {
    'Single Layer PCB Assembly': '単層PCB組立',
    'Dual Layer PCB Assembly': '二層PCB組立',
    'Multi Layer PCB Assembly': '多層PCB組立',
    'Temperature Sensor Module': '温度センサーモジュール',
    'Humidity Sensor Module': '湿度センサーモジュール',
    'Pressure Sensor Module': '圧力センサーモジュール',
    'Proximity Sensor': '近接センサー',
    'Ultrasonic Distance Sensor': '超音波距離センサー',
    'Micro Servo Motor': 'マイクロサーボモータ',
    'Standard Servo Motor': '標準サーボモータ',
    'Stepper Motor NEMA 17': 'ステッピングモータNEMA 17',
    '8-bit Microcontroller': '8ビットマイコン',
    '32-bit ARM Microcontroller': '32ビットARMマイコン',
    'Digital Signal Processor': 'デジタル信号処理装置',
    '3-Axis Accelerometer': '3軸加速度センサー',
    'Gyroscope Module': 'ジャイロスコープモジュール',
    'Light Dependent Resistor': '光依存抵抗器',
    'Coil Spring Heavy Duty': 'コイルばね(重量用)',
    'Compression Spring': '圧縮ばね',
    'PWM Motor Controller': 'PWMモータコントローラ',
    'H-Bridge Motor Driver': 'Hブリッジモータドライバ',
    'Stepper Motor NEMA 23': 'ステッピングモータNEMA 23',
    'Drive Pulley': 'ドライブプーリー',
    'LED Driver IC': 'LEDドライバIC',
    '5V 10A Switching Power Supply': '5V 10Aスイッチング電源',
    '12V 5A Power Supply Module': '12V 5A電源モジュール',
    '24V 3A Industrial Power Supply': '24V 3A産業用電源',
    'Dual Output ±15V Power Supply': 'デュアル出力±15V電源',
    '48V DC Power Supply Unit': '48V DC電源ユニット',
    'USB-C PD 100W Power Supply': 'USB-C PD 100W電源',
    'Battery Backup Power Supply': 'バッテリバックアップ電源',
    'Adjustable Bench Power Supply': '可変ベンチ電源'
  },

  // Customer Names
  customerNames: {
    'MegaCorp Industries': 'メガコープ工業',
    'Elite Systems Corp': 'エリートシステムズ',
    'Horizon Technologies': 'ホライズン技術',
    'FastAssembly Ltd': 'ファストアセンブリー',
    'TechSolutions Group': 'テックソリューションズグループ',
    'Apex Engineering': 'アペックスエンジニアリング',
    'Superior Manufacturing': 'スーペリアマニュファクチャリング',
    'Cascade Manufacturing': 'カスケードマニュファクチャリング',
    'Acme Manufacturing Corp': 'アクメ製造',
    'TechBuild Industries': 'テックビルド工業',
    'Advanced Components Inc': 'アドバンストコンポーネンツ',
    'Premier Industries': 'プレミア工業',
    'Stellar Components Ltd': 'ステラコンポーネンツ',
    'Dynamic Systems Ltd': 'ダイナミックシステムズ'
  }
}
