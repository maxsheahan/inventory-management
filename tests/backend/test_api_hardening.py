"""
Tests for API hardening: CORS origin allowlist and error bodies that do not
echo caller input back.
"""
import pytest


class TestCors:
    """Only the app's own front end may read API responses cross-origin."""

    def test_allowed_origin_gets_cors_header(self, client):
        response = client.get("/api/inventory", headers={"Origin": "http://localhost:3000"})
        assert response.headers.get("access-control-allow-origin") == "http://localhost:3000"

    def test_unknown_origin_gets_no_cors_header(self, client):
        response = client.get("/api/inventory", headers={"Origin": "https://evil.example"})
        assert "access-control-allow-origin" not in response.headers

    def test_preflight_from_unknown_origin_is_refused(self, client):
        response = client.options("/api/restock-orders", headers={
            "Origin": "https://evil.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type"})
        assert response.headers.get("access-control-allow-origin") is None

    def test_credentials_not_allowed(self, client):
        response = client.get("/api/inventory", headers={"Origin": "http://localhost:3000"})
        assert response.headers.get("access-control-allow-credentials") is None


class TestErrorBodiesDoNotEchoInput:
    """Error responses name the problem without reflecting what the caller sent."""

    MARKER = "<script>probe</script>"

    def test_unknown_sku_detail_omits_submitted_sku(self, client):
        response = client.post("/api/restock-orders", json={
            "budget": 1000, "items": [{"sku": self.MARKER, "quantity": 1}]})
        assert response.status_code == 400
        assert self.MARKER not in response.text

    def test_validation_error_omits_input(self, client):
        response = client.post("/api/restock-orders", json={
            "budget": self.MARKER, "items": []})
        assert response.status_code == 422
        assert self.MARKER not in response.text
        assert all("input" not in err for err in response.json()["detail"])
