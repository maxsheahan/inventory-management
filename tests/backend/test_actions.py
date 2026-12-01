"""
Tests for the /api/actions queue.

Each rule is checked against the raw data it reads, so a change in the data
or the rule that breaks an item's claim fails here.
"""
import pytest

import actions
import main
from mock_data import demand_forecasts, inventory_items, orders


@pytest.fixture(autouse=True)
def no_restock_orders(monkeypatch):
    """Start every test with no submitted restock orders; other tests post some."""
    monkeypatch.setattr(main, "restock_orders", [])


def _queue(client):
    response = client.get("/api/actions")
    assert response.status_code == 200
    return response.json()


def _of_kind(queue, kind):
    return [i for i in queue["items"] if i["kind"] == kind]


class TestActionQueue:
    """Shape and ranking of the queue."""

    def test_shape(self, client):
        queue = _queue(client)
        assert queue["as_of"] == max(o["order_date"] for o in orders)[:10]
        assert queue["items"]
        for item in queue["items"]:
            assert set(item) == {"id", "kind", "severity", "value", "data"}
            assert item["severity"] in actions.SEVERITY_RANK

    def test_ids_are_unique(self, client):
        ids = [i["id"] for i in _queue(client)["items"]]
        assert len(ids) == len(set(ids))

    def test_ranked_by_severity_then_value(self, client):
        items = _queue(client)["items"]
        keys = [(actions.SEVERITY_RANK[i["severity"]], -i["value"]) for i in items]
        assert keys == sorted(keys)

    def test_same_result_twice(self, client):
        assert _queue(client) == _queue(client)


class TestTransferBackorders:
    """Backordered orders another warehouse can fill."""

    def test_each_item_is_a_backordered_order(self, client):
        by_number = {o["order_number"]: o for o in orders}
        for item in _of_kind(_queue(client), "transfer_backorder"):
            order = by_number[item["data"]["order_number"]]
            assert order["status"] == "Backordered"
            assert {line["sku"] for line in order["items"]} == {line["sku"] for line in item["data"]["lines"]}

    def test_never_promises_more_than_spare(self, client):
        spare = actions._spare_by_sku()
        claimed = {}
        for item in _of_kind(_queue(client), "transfer_backorder"):
            for line in item["data"]["lines"]:
                assert line["from_warehouse"] != item["data"]["warehouse"]
                key = (line["sku"], line["from_warehouse"])
                claimed[key] = claimed.get(key, 0) + line["quantity"]
        for (sku, warehouse), quantity in claimed.items():
            assert quantity <= spare[sku][warehouse]

    def test_known_case(self, client):
        # San Francisco can spare 170 PCB-002; London's ORD-2025-0099 needs 166.
        numbers = [i["data"]["order_number"] for i in _of_kind(_queue(client), "transfer_backorder")]
        assert "ORD-2025-0099" in numbers

    def test_partial_claims_are_released(self):
        spare = {"A": {"X": 10}, "B": {"X": 0}}
        order = {"order_number": "T-1", "customer": "c", "warehouse": "Y", "status": "Backordered",
                 "order_date": "2025-01-01", "total_value": 1.0,
                 "items": [{"sku": "A", "quantity": 5}, {"sku": "B", "quantity": 5}]}
        original = actions.orders
        try:
            actions.orders = [order]
            assert actions.transfer_backorders(spare) == []
        finally:
            actions.orders = original
        assert spare["A"]["X"] == 10


class TestLowStock:
    """Items at or below their reorder point."""

    def test_matches_inventory(self, client):
        expected = {(i["sku"], i["warehouse"]) for i in inventory_items if i["quantity_on_hand"] <= i["reorder_point"]}
        got = {(i["data"]["sku"], i["data"]["warehouse"]) for i in _of_kind(_queue(client), "low_stock")}
        assert got == expected

    def test_shortfall_and_severity(self, client):
        for item in _of_kind(_queue(client), "low_stock"):
            d = item["data"]
            assert d["shortfall"] == d["reorder_point"] - d["quantity_on_hand"]
            urgent = d["quantity_on_hand"] < d["reorder_point"] * actions.URGENT_STOCK_RATIO
            assert item["severity"] == ("high" if urgent else "medium")


class TestOverdueBackorders:

    def test_counts_backorders_past_promise(self, client):
        as_of = actions._as_of()
        late = [o for o in orders if o["status"] == "Backordered" and o["expected_delivery"][:10] < as_of]
        items = _of_kind(_queue(client), "overdue_backorders")
        assert len(items) == (1 if late else 0)
        if late:
            assert items[0]["data"]["count"] == len(late)


class TestRestockRising:

    def test_lists_rising_skus(self, client):
        rising = {f["item_sku"] for f in demand_forecasts
                  if f["trend"] == "increasing" and f["forecasted_demand"] > f["current_demand"]}
        items = _of_kind(_queue(client), "restock_rising")
        assert {line["sku"] for line in items[0]["data"]["items"]} == rising

    def test_drops_skus_already_ordered(self, client):
        item = _of_kind(_queue(client), "restock_rising")[0]
        first = item["data"]["items"][0]
        body = {"budget": first["line_total"], "items": [{"sku": first["sku"], "quantity": first["quantity"]}]}
        assert client.post("/api/restock-orders", json=body).status_code == 201

        after = _of_kind(_queue(client), "restock_rising")
        remaining = {line["sku"] for i in after for line in i["data"]["items"]}
        assert first["sku"] not in remaining

    def test_item_is_placeable_as_is(self, client):
        """The queue's one-click restock must pass the order endpoint's own checks."""
        data = _of_kind(_queue(client), "restock_rising")[0]["data"]
        body = {"budget": data["total_cost"], "items": [{"sku": l["sku"], "quantity": l["quantity"]} for l in data["items"]]}
        response = client.post("/api/restock-orders", json=body)
        assert response.status_code == 201
        assert response.json()["total_cost"] == data["total_cost"]


def test_script_entry_serves_the_importable_module(monkeypatch):
    """`python main.py` must serve the "main" module that actions.py imports.

    Passing the app object would serve the __main__ copy, whose restock_orders
    list is separate, so the queue would never see a placed order.
    """
    import runpy
    import uvicorn
    from pathlib import Path

    calls = []
    monkeypatch.setattr(uvicorn, "run", lambda target, **kw: calls.append(target))
    runpy.run_path(str(Path(main.__file__)), run_name="__main__")
    assert calls == ["main:app"]
