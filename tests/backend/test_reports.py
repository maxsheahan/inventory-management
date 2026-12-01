"""
Tests for reports API endpoints (quarterly, monthly trends).

The reports are aggregates of orders, so each filtered report is checked against
/api/orders with the same filter: counts, revenue and delivered totals must match.
"""
import pytest

FILTER_CASES = [
    {},
    {"warehouse": "Tokyo"},
    {"category": "Sensors"},
    {"status": "Delivered"},
    {"month": "2025-03"},
    {"month": "Q2-2025"},
    {"warehouse": "London", "category": "Actuators", "month": "Q4-2025"},
]


def _query(filters):
    return "&".join(f"{key}={value}" for key, value in filters.items())


def _orders(client, filters):
    response = client.get(f"/api/orders?{_query(filters)}")
    assert response.status_code == 200
    return response.json()


class TestQuarterlyReports:
    """Test suite for /api/reports/quarterly."""

    def test_get_quarterly_reports(self, client):
        """Test the unfiltered quarterly report structure."""
        response = client.get("/api/reports/quarterly")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert [row["quarter"] for row in data] == ["Q1-2025", "Q2-2025", "Q3-2025", "Q4-2025"]
        for row in data:
            for field in ["quarter", "total_orders", "total_revenue", "delivered_orders",
                          "avg_order_value", "fulfillment_rate"]:
                assert field in row

    @pytest.mark.parametrize("filters", FILTER_CASES)
    def test_quarterly_matches_filtered_orders(self, client, filters):
        """Test that quarterly totals equal the orders returned by the same filter."""
        orders = _orders(client, filters)
        rows = client.get(f"/api/reports/quarterly?{_query(filters)}").json()

        assert sum(row["total_orders"] for row in rows) == len(orders)
        assert sum(row["delivered_orders"] for row in rows) == \
            len([o for o in orders if o["status"] == "Delivered"])
        assert sum(row["total_revenue"] for row in rows) == \
            pytest.approx(sum(o["total_value"] for o in orders), abs=0.05)

    def test_quarterly_derived_values(self, client):
        """Test average order value and fulfillment rate are computed from the row."""
        for row in client.get("/api/reports/quarterly").json():
            assert row["avg_order_value"] == pytest.approx(row["total_revenue"] / row["total_orders"], abs=0.01)
            assert row["fulfillment_rate"] == pytest.approx(
                row["delivered_orders"] / row["total_orders"] * 100, abs=0.05)
            assert 0 <= row["fulfillment_rate"] <= 100

    def test_quarterly_quarter_filter_returns_one_quarter(self, client):
        """Test that a quarter filter narrows the report to that quarter."""
        rows = client.get("/api/reports/quarterly?month=Q3-2025").json()
        assert [row["quarter"] for row in rows] == ["Q3-2025"]

    def test_quarterly_no_match_returns_empty(self, client):
        """Test that a filter matching no orders returns an empty list."""
        response = client.get("/api/reports/quarterly?warehouse=Nowhere")
        assert response.status_code == 200
        assert response.json() == []


class TestMonthlyTrends:
    """Test suite for /api/reports/monthly-trends."""

    def test_get_monthly_trends(self, client):
        """Test the unfiltered monthly trend structure and order."""
        response = client.get("/api/reports/monthly-trends")
        assert response.status_code == 200

        data = response.json()
        assert len(data) == 12
        months = [row["month"] for row in data]
        assert months == sorted(months)
        for row in data:
            for field in ["month", "order_count", "revenue", "delivered_count"]:
                assert field in row

    @pytest.mark.parametrize("filters", FILTER_CASES)
    def test_monthly_matches_filtered_orders(self, client, filters):
        """Test that monthly totals equal the orders returned by the same filter."""
        orders = _orders(client, filters)
        rows = client.get(f"/api/reports/monthly-trends?{_query(filters)}").json()

        assert sum(row["order_count"] for row in rows) == len(orders)
        assert sum(row["delivered_count"] for row in rows) == \
            len([o for o in orders if o["status"] == "Delivered"])
        assert sum(row["revenue"] for row in rows) == \
            pytest.approx(sum(o["total_value"] for o in orders), abs=0.05)

    def test_monthly_quarter_filter_returns_three_months(self, client):
        """Test that a quarter filter returns only that quarter's months."""
        rows = client.get("/api/reports/monthly-trends?month=Q1-2025").json()
        assert [row["month"] for row in rows] == ["2025-01", "2025-02", "2025-03"]

    def test_monthly_no_match_returns_empty(self, client):
        """Test that a filter matching no orders returns an empty list."""
        response = client.get("/api/reports/monthly-trends?category=Nothing")
        assert response.status_code == 200
        assert response.json() == []
