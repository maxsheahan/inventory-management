"""
Tests for restocking endpoints (recommendations and submitted restock orders).
"""
import itertools
from datetime import date, timedelta

import pytest

import main


@pytest.fixture(autouse=True)
def clear_restock_orders():
    """Submitted restock orders are module-level state; isolate each test."""
    main.restock_orders.clear()
    main._restock_counter = itertools.count(1)
    yield
    main.restock_orders.clear()


class TestRestockRecommendationErrors:
    """Unhappy paths for GET /api/restock/recommendations."""

    def test_missing_budget_returns_422(self, client):
        response = client.get("/api/restock/recommendations")
        assert response.status_code == 422

    def test_negative_budget_returns_422(self, client):
        response = client.get("/api/restock/recommendations?budget=-1")
        assert response.status_code == 422

    @pytest.mark.parametrize("budget", ["inf", "nan"])
    def test_non_finite_budget_returns_422(self, client, budget):
        response = client.get(f"/api/restock/recommendations?budget={budget}")
        assert response.status_code == 422

    def test_huge_budget_returns_422_not_500(self, client):
        # 1e307 * 100 overflows to inf inside the cents conversion.
        response = client.get("/api/restock/recommendations?budget=1e307")
        assert response.status_code == 422

    def test_non_numeric_budget_returns_422(self, client):
        response = client.get("/api/restock/recommendations?budget=abc")
        assert response.status_code == 422


class TestRestockRecommendations:
    """Test suite for GET /api/restock/recommendations."""

    def test_zero_budget_recommends_nothing(self, client):
        data = client.get("/api/restock/recommendations?budget=0").json()
        assert data["items"] == []
        assert data["total_cost"] == 0
        assert data["remaining_budget"] == 0

    def test_max_useful_budget_is_cost_of_all_candidates(self, client):
        expected = round(sum(
            (f["forecasted_demand"] - f["current_demand"]) * f["unit_cost"]
            for f in main.demand_forecasts
            if f["forecasted_demand"] > f["current_demand"]
        ), 2)
        data = client.get("/api/restock/recommendations?budget=0").json()
        assert data["max_useful_budget"] == expected

    def test_full_budget_recommends_every_candidate(self, client):
        max_budget = client.get("/api/restock/recommendations?budget=0").json()["max_useful_budget"]
        data = client.get(f"/api/restock/recommendations?budget={max_budget}").json()
        candidate_skus = {
            f["item_sku"] for f in main.demand_forecasts
            if f["forecasted_demand"] > f["current_demand"]
        }
        assert {item["sku"] for item in data["items"]} == candidate_skus
        assert data["remaining_budget"] == pytest.approx(0, abs=0.01)

    def test_decreasing_demand_never_recommended(self, client):
        data = client.get("/api/restock/recommendations?budget=1000000").json()
        assert all(item["trend"] != "decreasing" for item in data["items"])

    def test_increasing_items_ranked_before_stable(self, client):
        data = client.get("/api/restock/recommendations?budget=1000000").json()
        trends = [item["trend"] for item in data["items"]]
        assert trends == sorted(trends, key=lambda t: 0 if t == "increasing" else 1)

    def test_quantity_is_full_demand_gap(self, client):
        forecasts = {f["item_sku"]: f for f in main.demand_forecasts}
        data = client.get("/api/restock/recommendations?budget=1000000").json()
        for item in data["items"]:
            f = forecasts[item["sku"]]
            assert item["quantity"] == f["forecasted_demand"] - f["current_demand"]
            assert item["line_total"] == pytest.approx(item["quantity"] * f["unit_cost"])

    def test_item_that_does_not_fit_is_skipped_not_cut(self, client):
        # With $2,500: FLT-405 ($1,230) fits, WDG-001 ($1,875) no longer fits
        # and is skipped, and cheaper items still fill the remainder.
        data = client.get("/api/restock/recommendations?budget=2500").json()
        skus = [item["sku"] for item in data["items"]]
        assert "FLT-405" in skus
        assert "WDG-001" not in skus
        assert "GSK-203" in skus
        assert data["total_cost"] <= 2500

    def test_exact_budget_fits_item(self, client):
        # GSK-203 gap 100 x $3.75 = $375.00 exactly; FLT-405 and WDG-001 cost more.
        data = client.get("/api/restock/recommendations?budget=375").json()
        assert "GSK-203" in [item["sku"] for item in data["items"]]

    def test_total_never_exceeds_budget(self, client):
        for budget in [50, 400, 1300, 2000, 3000, 3855]:
            data = client.get(f"/api/restock/recommendations?budget={budget}").json()
            assert data["total_cost"] <= budget
            assert data["remaining_budget"] == pytest.approx(budget - data["total_cost"])


class TestRestockOrderErrors:
    """Unhappy paths for POST /api/restock-orders."""

    def test_empty_items_returns_400(self, client):
        response = client.post("/api/restock-orders", json={"budget": 1000, "items": []})
        assert response.status_code == 400

    def test_unknown_sku_returns_400(self, client):
        response = client.post("/api/restock-orders", json={
            "budget": 1000, "items": [{"sku": "NOPE-999", "quantity": 1}]})
        assert response.status_code == 400

    @pytest.mark.parametrize("quantity", [0, -5])
    def test_non_positive_quantity_returns_400(self, client, quantity):
        response = client.post("/api/restock-orders", json={
            "budget": 1000, "items": [{"sku": "GSK-203", "quantity": quantity}]})
        assert response.status_code == 400

    def test_over_budget_returns_400(self, client):
        # 100 x $3.75 = $375 against a $100 budget
        response = client.post("/api/restock-orders", json={
            "budget": 100, "items": [{"sku": "GSK-203", "quantity": 100}]})
        assert response.status_code == 400

    def test_duplicate_sku_returns_400(self, client):
        response = client.post("/api/restock-orders", json={
            "budget": 1000, "items": [{"sku": "GSK-203", "quantity": 1},
                                      {"sku": "GSK-203", "quantity": 1}]})
        assert response.status_code == 400

    @pytest.mark.parametrize("budget", [-1, "Infinity", "NaN"])
    def test_invalid_order_budget_returns_422(self, client, budget):
        response = client.post(
            "/api/restock-orders",
            content='{"budget": %s, "items": [{"sku": "GSK-203", "quantity": 1}]}' % budget,
            headers={"Content-Type": "application/json"})
        assert response.status_code == 422

    def test_missing_body_fields_returns_422(self, client):
        response = client.post("/api/restock-orders", json={"items": []})
        assert response.status_code == 422

    def test_rejected_orders_are_not_stored(self, client):
        client.post("/api/restock-orders", json={
            "budget": 100, "items": [{"sku": "GSK-203", "quantity": 100}]})
        assert client.get("/api/restock-orders").json() == []

    def test_huge_order_budget_returns_422(self, client):
        response = client.post("/api/restock-orders", json={
            "budget": 1e307, "items": [{"sku": "GSK-203", "quantity": 1}]})
        assert response.status_code == 422

    def test_huge_quantity_returns_422(self, client):
        response = client.post("/api/restock-orders", json={
            "budget": 1000, "items": [{"sku": "GSK-203", "quantity": 10**12}]})
        assert response.status_code == 422

    def test_too_many_lines_returns_422(self, client):
        items = [{"sku": f"SKU-{i}", "quantity": 1} for i in range(main.MAX_ORDER_LINES + 1)]
        response = client.post("/api/restock-orders", json={"budget": 1000, "items": items})
        assert response.status_code == 422


class TestRestockOrders:
    """Test suite for submitting and listing restock orders."""

    def test_create_order_returns_201_with_server_prices(self, client):
        response = client.post("/api/restock-orders", json={
            "budget": 1000, "items": [{"sku": "GSK-203", "quantity": 100}]})
        assert response.status_code == 201
        order = response.json()
        assert order["order_number"] == "RST-0001"
        assert order["status"] == "Submitted"
        assert order["items"][0]["unit_cost"] == 3.75
        assert order["total_cost"] == 375.0

    def test_lead_time_is_slowest_item(self, client):
        order = client.post("/api/restock-orders", json={
            "budget": 5000, "items": [
                {"sku": "GSK-203", "quantity": 10},   # 7 days
                {"sku": "CTL-330", "quantity": 1},    # 25 days
            ]}).json()
        assert order["lead_time_days"] == 25
        expected = (date.today() + timedelta(days=25)).isoformat()
        assert order["expected_delivery"] == expected
        assert order["submitted_date"] == date.today().isoformat()

    def test_list_returns_newest_first(self, client):
        for _ in range(2):
            client.post("/api/restock-orders", json={
                "budget": 1000, "items": [{"sku": "GSK-203", "quantity": 1}]})
        numbers = [o["order_number"] for o in client.get("/api/restock-orders").json()]
        assert numbers == ["RST-0002", "RST-0001"]

    def test_recommendation_can_be_submitted_as_is(self, client):
        rec = client.get("/api/restock/recommendations?budget=2500").json()
        response = client.post("/api/restock-orders", json={
            "budget": rec["budget"],
            "items": [{"sku": i["sku"], "quantity": i["quantity"]} for i in rec["items"]]})
        assert response.status_code == 201
        assert response.json()["total_cost"] == rec["total_cost"]


class TestDemandForecastFields:
    """The demand endpoint now carries pricing and lead time."""

    def test_demand_includes_unit_cost_and_lead_time(self, client):
        for forecast in client.get("/api/demand").json():
            assert forecast["unit_cost"] > 0
            assert forecast["lead_time_days"] > 0


class TestRestockOrderStoreCap:
    """The in-memory order store keeps only the newest orders."""

    def test_store_never_exceeds_cap(self, client, monkeypatch):
        monkeypatch.setattr(main, "MAX_STORED_RESTOCK_ORDERS", 3)
        for _ in range(5):
            client.post("/api/restock-orders", json={
                "budget": 1000, "items": [{"sku": "GSK-203", "quantity": 1}]})
        orders = client.get("/api/restock-orders").json()
        assert len(orders) == 3
        assert orders[0]["order_number"] == "RST-0005"
