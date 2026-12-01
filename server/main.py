import itertools
import math
import os
import threading
from datetime import date, timedelta

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Literal, Optional
from pydantic import BaseModel, Field
from mock_data import inventory_items, orders, demand_forecasts, backlog_items, spending_summary, monthly_spending, category_spending, recent_transactions, purchase_orders

app = FastAPI(title="Factory Inventory Management System")

def _json_safe(value):
    """Replace NaN and infinity, which JSON cannot encode, with their string form."""
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, dict):
        return {k: _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """FastAPI's default 422 body minus the "input" field. The default echoes
    the caller's bad input back (a reflection sink), and a rejected NaN or
    infinity in it would crash JSON encoding and surface as a 500."""
    errors = [{k: v for k, v in err.items() if k != "input"} for err in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": _json_safe(jsonable_encoder(errors))})

# Quarter mapping for date filtering
QUARTER_MAP = {
    'Q1-2025': ['2025-01', '2025-02', '2025-03'],
    'Q2-2025': ['2025-04', '2025-05', '2025-06'],
    'Q3-2025': ['2025-07', '2025-08', '2025-09'],
    'Q4-2025': ['2025-10', '2025-11', '2025-12']
}

def filter_by_month(items: list, month: Optional[str]) -> list:
    """Filter items by month/quarter based on order_date field"""
    if not month or month == 'all':
        return items

    if month.startswith('Q'):
        # Handle quarters
        if month in QUARTER_MAP:
            months = QUARTER_MAP[month]
            return [item for item in items if any(m in item.get('order_date', '') for m in months)]
    else:
        # Direct month match
        return [item for item in items if month in item.get('order_date', '')]

    return items

def apply_filters(items: list, warehouse: Optional[str] = None, category: Optional[str] = None,
                 status: Optional[str] = None) -> list:
    """Apply common filters to a list of items"""
    filtered = items

    if warehouse and warehouse != 'all':
        filtered = [item for item in filtered if item.get('warehouse') == warehouse]

    if category and category != 'all':
        filtered = [item for item in filtered if item.get('category', '').lower() == category.lower()]

    if status and status != 'all':
        filtered = [item for item in filtered if item.get('status', '').lower() == status.lower()]

    return filtered

# CORS middleware
# Only the app's own front end may read responses cross-origin. The API has no
# auth, so "*" let any website a user visited read the data and submit orders.
# Override with a comma-separated CORS_ORIGINS (e.g. for a QA port).
DEFAULT_CORS_ORIGINS = "http://localhost:3000,http://127.0.0.1:3000"
CORS_ORIGINS = [o.strip() for o in os.environ.get("CORS_ORIGINS", DEFAULT_CORS_ORIGINS).split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,  # no cookies or sessions exist, so none are needed
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)

# Data models
class InventoryItem(BaseModel):
    id: str
    sku: str
    name: str
    category: str
    warehouse: str
    quantity_on_hand: int
    reorder_point: int
    unit_cost: float
    location: str
    last_updated: str

class Order(BaseModel):
    id: str
    order_number: str
    customer: str
    items: List[dict]
    status: str
    order_date: str
    expected_delivery: str
    total_value: float
    actual_delivery: Optional[str] = None
    warehouse: Optional[str] = None
    category: Optional[str] = None

class DemandForecast(BaseModel):
    id: str
    item_sku: str
    item_name: str
    current_demand: int
    forecasted_demand: int
    trend: str
    period: str
    unit_cost: float
    lead_time_days: int

class BacklogItem(BaseModel):
    id: str
    order_id: str
    item_sku: str
    item_name: str
    quantity_needed: int
    quantity_available: int
    days_delayed: int
    priority: str
    has_purchase_order: Optional[bool] = False

class PurchaseOrder(BaseModel):
    id: str
    backlog_item_id: str
    supplier_name: str
    quantity: int
    unit_cost: float
    expected_delivery_date: str
    status: str
    created_date: str
    notes: Optional[str] = None

class CreatePurchaseOrderRequest(BaseModel):
    backlog_item_id: str
    supplier_name: str
    quantity: int
    unit_cost: float
    expected_delivery_date: str
    notes: Optional[str] = None

class RestockLine(BaseModel):
    sku: str
    name: str
    trend: str
    quantity: int
    unit_cost: float
    line_total: float
    lead_time_days: int

class RestockRecommendation(BaseModel):
    budget: float
    items: List[RestockLine]
    total_cost: float
    remaining_budget: float
    max_useful_budget: float

# Upper bounds on caller input. Without them a budget like 1e307 overflows the
# integer-cents conversion (HTTP 500), and the unauthenticated POST can grow the
# in-memory order store without limit.
MAX_BUDGET = 1_000_000_000
MAX_ORDER_QUANTITY = 1_000_000
MAX_ORDER_LINES = 100
MAX_STORED_RESTOCK_ORDERS = 500

class RestockOrderItemRequest(BaseModel):
    sku: str
    # Non-positive quantities stay a 400 from the handler, as before.
    quantity: int = Field(le=MAX_ORDER_QUANTITY)

class RestockOrderRequest(BaseModel):
    budget: float = Field(ge=0, le=MAX_BUDGET, allow_inf_nan=False)
    items: List[RestockOrderItemRequest] = Field(max_length=MAX_ORDER_LINES)

class RestockOrder(BaseModel):
    id: str
    order_number: str
    submitted_date: str
    status: str
    budget: float
    items: List[RestockLine]
    total_cost: float
    lead_time_days: int
    expected_delivery: str

# Submitted restock orders live only in memory, like the rest of the app's data:
# they are lost when the backend restarts.
restock_orders: List[dict] = []
# Handlers run in a threadpool; the lock keeps order numbers unique under
# concurrent POSTs.
_restock_lock = threading.Lock()
_restock_counter = itertools.count(1)

# Tasks added from the Tasks panel. The client also shows built-in sample tasks
# with ids 1-5 (client/src/composables/useAuth.js) and matches ids against those
# first, so server ids start above that range. In memory only, like
# restock_orders: lost when the backend restarts.
TASK_ID_START = 1000


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    priority: Literal["low", "medium", "high"] = "medium"
    dueDate: date


class Task(TaskCreate):
    id: int
    status: Literal["pending", "completed"] = "pending"


tasks: List[dict] = []
_tasks_lock = threading.Lock()
_task_counter = itertools.count(TASK_ID_START)

# Increasing demand is restocked before stable demand; anything else never
# produces a positive gap, so it is not ranked.
TREND_PRIORITY = {"increasing": 0, "stable": 1}

def _restock_line(forecast: dict, quantity: int) -> dict:
    """Build one priced restock line from a forecast record."""
    return {
        "sku": forecast["item_sku"],
        "name": forecast["item_name"],
        "trend": forecast["trend"],
        "quantity": quantity,
        "unit_cost": forecast["unit_cost"],
        "line_total": round(quantity * forecast["unit_cost"], 2),
        "lead_time_days": forecast["lead_time_days"],
    }

def recommend_restock(forecasts: list, budget: float) -> dict:
    """Pick forecast items to restock within a budget.

    Candidates are items whose forecasted demand exceeds current demand; the
    quantity is that full gap. Ranking: increasing trend first, then the
    larger gap, then SKU so the order is deterministic.

    Greedy fill: an item that does not fit the remaining budget is skipped,
    not cut down, and the walk continues so cheaper items can still use the
    leftover budget. This keeps every line at its full recommended quantity.
    """
    candidates = []
    for forecast in forecasts:
        gap = forecast["forecasted_demand"] - forecast["current_demand"]
        if gap > 0:
            candidates.append((forecast, gap))

    candidates.sort(key=lambda c: (TREND_PRIORITY.get(c[0]["trend"], 2), -c[1], c[0]["item_sku"]))

    # Work in integer cents: repeated float subtraction drifts and could skip
    # an item whose cost exactly matches the remaining budget.
    chosen = []
    remaining_cents = round(budget * 100)
    for forecast, gap in candidates:
        cost_cents = round(gap * forecast["unit_cost"] * 100)
        if cost_cents <= remaining_cents:
            chosen.append(_restock_line(forecast, gap))
            remaining_cents -= cost_cents

    total = round(sum(line["line_total"] for line in chosen), 2)
    max_useful = round(sum(gap * f["unit_cost"] for f, gap in candidates), 2)
    return {
        "budget": budget,
        "items": chosen,
        "total_cost": total,
        "remaining_budget": round(budget - total, 2),
        "max_useful_budget": max_useful,
    }

# API endpoints
@app.get("/")
def root():
    return {"message": "Factory Inventory Management System API", "version": "1.0.0"}

@app.get("/api/inventory", response_model=List[InventoryItem])
def get_inventory(
    warehouse: Optional[str] = None,
    category: Optional[str] = None
):
    """Get all inventory items with optional filtering"""
    return apply_filters(inventory_items, warehouse, category)

@app.get("/api/inventory/{item_id}", response_model=InventoryItem)
def get_inventory_item(item_id: str):
    """Get a specific inventory item"""
    item = next((item for item in inventory_items if item["id"] == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@app.get("/api/orders", response_model=List[Order])
def get_orders(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None
):
    """Get all orders with optional filtering"""
    filtered_orders = apply_filters(orders, warehouse, category, status)
    filtered_orders = filter_by_month(filtered_orders, month)
    return filtered_orders

@app.get("/api/orders/{order_id}", response_model=Order)
def get_order(order_id: str):
    """Get a specific order"""
    order = next((order for order in orders if order["id"] == order_id), None)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.get("/api/demand", response_model=List[DemandForecast])
def get_demand_forecasts():
    """Get demand forecasts"""
    return demand_forecasts

@app.get("/api/backlog", response_model=List[BacklogItem])
def get_backlog():
    """Get backlog items with purchase order status"""
    # Add has_purchase_order flag to each backlog item
    result = []
    for item in backlog_items:
        item_dict = dict(item)
        # Check if this backlog item has a purchase order
        has_po = any(po["backlog_item_id"] == item["id"] for po in purchase_orders)
        item_dict["has_purchase_order"] = has_po
        result.append(item_dict)
    return result

@app.get("/api/restock/recommendations", response_model=RestockRecommendation)
def get_restock_recommendations(budget: float = Query(..., ge=0, le=MAX_BUDGET, allow_inf_nan=False)):
    """Recommend forecast items to restock within the given budget"""
    return recommend_restock(demand_forecasts, budget)

@app.get("/api/restock-orders", response_model=List[RestockOrder])
def get_restock_orders():
    """Get submitted restock orders, newest first"""
    return list(reversed(restock_orders))

@app.post("/api/restock-orders", response_model=RestockOrder, status_code=201)
def create_restock_order(request: RestockOrderRequest):
    """Submit a restock order. Prices come from the server, never the client."""
    if not request.items:
        raise HTTPException(status_code=400, detail="Order has no items")

    forecasts_by_sku = {f["item_sku"]: f for f in demand_forecasts}
    lines = []
    seen = set()
    for item in request.items:
        forecast = forecasts_by_sku.get(item.sku)
        if forecast is None:
            raise HTTPException(status_code=400, detail="Order contains an unknown SKU")
        if item.sku in seen:
            raise HTTPException(status_code=400, detail="Order lists the same SKU more than once")
        seen.add(item.sku)
        if item.quantity <= 0:
            raise HTTPException(status_code=400, detail="Every quantity must be positive")
        lines.append(_restock_line(forecast, item.quantity))

    total = round(sum(line["line_total"] for line in lines), 2)
    if total > request.budget:
        raise HTTPException(status_code=400, detail="Order total exceeds budget")

    # An order arrives only when its slowest item arrives.
    lead_time = max(line["lead_time_days"] for line in lines)
    submitted = date.today()
    with _restock_lock:
        order_index = next(_restock_counter)
        order = {
            "id": f"rst-{order_index}",
            "order_number": f"RST-{order_index:04d}",
            "submitted_date": submitted.isoformat(),
            "status": "Submitted",
            "budget": request.budget,
            "items": lines,
            "total_cost": total,
            "lead_time_days": lead_time,
            "expected_delivery": (submitted + timedelta(days=lead_time)).isoformat(),
        }
        restock_orders.append(order)
        # Keep only the newest orders so repeated submissions cannot exhaust memory.
        overflow = len(restock_orders) - MAX_STORED_RESTOCK_ORDERS
        if overflow > 0:
            del restock_orders[:overflow]
    return order

@app.get("/api/dashboard/summary")
def get_dashboard_summary(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None
):
    """Get summary statistics for dashboard with optional filtering"""
    # Filter inventory
    filtered_inventory = apply_filters(inventory_items, warehouse, category)

    # Filter orders
    filtered_orders = apply_filters(orders, warehouse, category, status)
    filtered_orders = filter_by_month(filtered_orders, month)

    total_inventory_value = sum(item["quantity_on_hand"] * item["unit_cost"] for item in filtered_inventory)
    low_stock_items = len([item for item in filtered_inventory if item["quantity_on_hand"] <= item["reorder_point"]])
    pending_orders = len([order for order in filtered_orders if order["status"] in ["Processing", "Backordered"]])
    total_backlog_items = len(backlog_items)

    return {
        "total_inventory_value": round(total_inventory_value, 2),
        "low_stock_items": low_stock_items,
        "pending_orders": pending_orders,
        "total_backlog_items": total_backlog_items,
        "total_orders_value": sum(order["total_value"] for order in filtered_orders)
    }

@app.get("/api/spending/summary")
def get_spending_summary():
    """Get spending summary statistics"""
    return spending_summary

@app.get("/api/spending/monthly")
def get_monthly_spending():
    """Get monthly spending breakdown"""
    return monthly_spending

@app.get("/api/spending/categories")
def get_category_spending():
    """Get spending by category"""
    return category_spending

@app.get("/api/spending/transactions")
def get_recent_transactions():
    """Get recent transactions"""
    return recent_transactions

class QuarterlyReport(BaseModel):
    quarter: str
    total_orders: int
    total_revenue: float
    delivered_orders: int
    avg_order_value: float
    fulfillment_rate: float

class MonthlyTrend(BaseModel):
    month: str
    order_count: int
    revenue: float
    delivered_count: int

def _filtered_report_orders(warehouse, category, status, month) -> list:
    """Orders for the reports endpoints, narrowed by the same four global filters as /api/orders."""
    filtered = apply_filters(orders, warehouse, category, status)
    return filter_by_month(filtered, month)

def _quarter_for(order_date: str) -> Optional[str]:
    """Quarter id ('Q1-2025') for a YYYY-MM-DD date, from the shared QUARTER_MAP; None if unmapped."""
    month_prefix = order_date[:7]
    for quarter, months in QUARTER_MAP.items():
        if month_prefix in months:
            return quarter
    return None

@app.get("/api/reports/quarterly", response_model=List[QuarterlyReport])
def get_quarterly_reports(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None
):
    """Get quarterly performance reports with optional filtering"""
    quarters = {}

    for order in _filtered_report_orders(warehouse, category, status, month):
        quarter = _quarter_for(order.get('order_date', ''))
        if quarter is None:
            continue

        if quarter not in quarters:
            quarters[quarter] = {
                'quarter': quarter,
                'total_orders': 0,
                'total_revenue': 0,
                'delivered_orders': 0,
            }

        quarters[quarter]['total_orders'] += 1
        quarters[quarter]['total_revenue'] += order.get('total_value', 0)
        if order.get('status') == 'Delivered':
            quarters[quarter]['delivered_orders'] += 1

    # Every quarter present has at least one order, so the divisions are safe.
    result = []
    for data in quarters.values():
        data['total_revenue'] = round(data['total_revenue'], 2)
        data['avg_order_value'] = round(data['total_revenue'] / data['total_orders'], 2)
        data['fulfillment_rate'] = round((data['delivered_orders'] / data['total_orders']) * 100, 1)
        result.append(data)

    result.sort(key=lambda x: x['quarter'])
    return result

@app.get("/api/reports/monthly-trends", response_model=List[MonthlyTrend])
def get_monthly_trends(
    warehouse: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[str] = None
):
    """Get month-over-month trends with optional filtering"""
    months = {}

    for order in _filtered_report_orders(warehouse, category, status, month):
        order_date = order.get('order_date', '')
        if not order_date:
            continue

        month_key = order_date[:7]  # YYYY-MM

        if month_key not in months:
            months[month_key] = {
                'month': month_key,
                'order_count': 0,
                'revenue': 0,
                'delivered_count': 0
            }

        months[month_key]['order_count'] += 1
        months[month_key]['revenue'] += order.get('total_value', 0)
        if order.get('status') == 'Delivered':
            months[month_key]['delivered_count'] += 1

    result = list(months.values())
    for data in result:
        data['revenue'] = round(data['revenue'], 2)
    result.sort(key=lambda x: x['month'])
    return result

@app.get("/api/tasks", response_model=List[Task])
def get_tasks():
    """Tasks added through the API, newest first (the client prepends new ones)."""
    return list(reversed(tasks))


@app.post("/api/tasks", response_model=Task, status_code=201)
def create_task(body: TaskCreate):
    with _tasks_lock:
        task = {**body.model_dump(), "id": next(_task_counter), "status": "pending"}
        tasks.append(task)
    return task


@app.delete("/api/tasks/{task_id}", response_model=Task)
def delete_task(task_id: int):
    with _tasks_lock:
        for i, task in enumerate(tasks):
            if task["id"] == task_id:
                return tasks.pop(i)
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


@app.patch("/api/tasks/{task_id}", response_model=Task)
def toggle_task(task_id: int):
    """Flip a task between pending and completed."""
    with _tasks_lock:
        for task in tasks:
            if task["id"] == task_id:
                task["status"] = "completed" if task["status"] == "pending" else "pending"
                return task
    raise HTTPException(status_code=404, detail=f"Task {task_id} not found")


if __name__ == "__main__":
    import uvicorn
    # Loopback only: the API has no authentication, so binding every interface
    # would let anyone on the same network read data and submit orders.
    uvicorn.run(app, host="127.0.0.1", port=8001)
