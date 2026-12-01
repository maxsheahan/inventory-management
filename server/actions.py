"""Today's action queue: a ranked list of decisions, computed by fixed rules.

No model call: every rule can be written down in advance, so this is plain
code. It returns structured facts, not sentences, so the client can word
each item in the user's language. Each item says why it is on the list.
"""

from collections import defaultdict
from datetime import date
from typing import List, Optional

from fastapi import APIRouter
from pydantic import BaseModel

from mock_data import demand_forecasts, inventory_items, orders

router = APIRouter()

SEVERITY_RANK = {"high": 0, "medium": 1, "low": 2}
# Below this share of its reorder point, a low-stock item is urgent.
URGENT_STOCK_RATIO = 0.5


class ActionItem(BaseModel):
    id: str
    kind: str
    severity: str
    # Ranking weight within a severity: dollars at stake where known.
    value: float
    data: dict


class ActionQueue(BaseModel):
    as_of: str
    items: List[ActionItem]


def _as_of() -> str:
    """The data is a fixed 2025 snapshot, so 'today' is its newest order date."""
    return max(o["order_date"] for o in orders)[:10]


def _spare_by_sku() -> dict:
    """Units each warehouse can give up per SKU while staying at its reorder point."""
    spare = defaultdict(dict)
    for item in inventory_items:
        spare[item["sku"]][item["warehouse"]] = max(0, item["quantity_on_hand"] - item["reorder_point"])
    return spare


def _take(spare: dict, sku: str, quantity: int, exclude: str) -> Optional[str]:
    """Reserve `quantity` of `sku` from the warehouse with the most spare, never `exclude`."""
    options = [(units, wh) for wh, units in spare.get(sku, {}).items() if wh != exclude and units >= quantity]
    if not options:
        return None
    _, warehouse = max(options)
    spare[sku][warehouse] -= quantity
    return warehouse


def transfer_backorders(spare: dict) -> List[dict]:
    """Backordered orders another warehouse can fill completely.

    Oldest orders claim spare stock first, and a claim is subtracted before
    the next order is checked, so two items never promise the same units.
    A partly coverable order is skipped and its tentative claims released.
    """
    items = []
    backordered = sorted((o for o in orders if o["status"] == "Backordered"), key=lambda o: o["order_date"])
    for order in backordered:
        claims = []
        for line in order["items"]:
            source = _take(spare, line["sku"], line["quantity"], exclude=order["warehouse"])
            if source is None:
                break
            claims.append({"sku": line["sku"], "quantity": line["quantity"], "from_warehouse": source})
        if len(claims) != len(order["items"]):
            for claim in claims:
                spare[claim["sku"]][claim["from_warehouse"]] += claim["quantity"]
            continue
        items.append({
            "id": f"transfer_backorder:{order['order_number']}",
            "kind": "transfer_backorder",
            "severity": "high",
            "value": order["total_value"],
            "data": {
                "order_number": order["order_number"],
                "customer": order["customer"],
                "warehouse": order["warehouse"],
                "total_value": order["total_value"],
                "lines": claims,
            },
        })
    return items


def low_stock(spare: dict) -> List[dict]:
    items = []
    for item in inventory_items:
        on_hand, reorder = item["quantity_on_hand"], item["reorder_point"]
        if on_hand > reorder:
            continue
        shortfall = reorder - on_hand
        source = _take(spare, item["sku"], shortfall, exclude=item["warehouse"]) if shortfall else None
        items.append({
            "id": f"low_stock:{item['sku']}:{item['warehouse']}",
            "kind": "low_stock",
            "severity": "high" if on_hand < reorder * URGENT_STOCK_RATIO else "medium",
            "value": round(shortfall * item["unit_cost"], 2),
            "data": {
                "sku": item["sku"],
                "name": item["name"],
                "warehouse": item["warehouse"],
                "quantity_on_hand": on_hand,
                "reorder_point": reorder,
                "shortfall": shortfall,
                "transfer_from": source,
            },
        })
    return items


def overdue_backorders(as_of: str) -> List[dict]:
    late = [o for o in orders if o["status"] == "Backordered" and o["expected_delivery"][:10] < as_of]
    if not late:
        return []
    oldest = min(late, key=lambda o: o["expected_delivery"])
    days = (date.fromisoformat(as_of) - date.fromisoformat(oldest["expected_delivery"][:10])).days
    total = round(sum(o["total_value"] for o in late), 2)
    return [{
        "id": "overdue_backorders",
        "kind": "overdue_backorders",
        "severity": "medium",
        "value": total,
        "data": {
            "count": len(late),
            "total_value": total,
            "oldest_order_number": oldest["order_number"],
            "oldest_customer": oldest["customer"],
            "oldest_days_overdue": days,
        },
    }]


def restock_rising(already_ordered: set) -> List[dict]:
    """One grouped item: rising-demand SKUs not yet on a submitted restock order."""
    # Imported here: main.py imports this module, so a top-level import would be circular.
    from main import _restock_line

    lines = [
        _restock_line(f, f["forecasted_demand"] - f["current_demand"])
        for f in sorted(demand_forecasts, key=lambda f: f["item_sku"])
        if f["trend"] == "increasing"
        and f["forecasted_demand"] > f["current_demand"]
        and f["item_sku"] not in already_ordered
    ]
    if not lines:
        return []
    total = round(sum(line["line_total"] for line in lines), 2)
    return [{
        "id": "restock_rising:" + ",".join(line["sku"] for line in lines),
        "kind": "restock_rising",
        "severity": "medium",
        "value": total,
        "data": {"items": lines, "total_cost": total},
    }]


def build_queue() -> dict:
    from main import restock_orders

    as_of = _as_of()
    spare = _spare_by_sku()
    already_ordered = {line["sku"] for order in restock_orders for line in order["items"]}

    # Backorders claim spare stock before low-stock items do: a customer is waiting.
    items = transfer_backorders(spare) + low_stock(spare) + overdue_backorders(as_of) + restock_rising(already_ordered)
    items.sort(key=lambda i: (SEVERITY_RANK[i["severity"]], -i["value"], i["id"]))
    return {"as_of": as_of, "items": items}


@router.get("/api/actions", response_model=ActionQueue)
def get_actions():
    """Today's ranked decisions, highest severity and value first."""
    return build_queue()
