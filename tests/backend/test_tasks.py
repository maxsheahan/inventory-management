"""
Tests for the tasks endpoints (/api/tasks), backing the Tasks panel.
"""
import itertools

import pytest

import main

VALID_TASK = {"title": "Check Q4 stock", "priority": "high", "dueDate": "2026-12-05"}


@pytest.fixture(autouse=True)
def clear_tasks():
    """Tasks are module-level state; isolate each test."""
    main.tasks.clear()
    main._task_counter = itertools.count(main.TASK_ID_START)
    yield
    main.tasks.clear()


class TestTaskErrors:
    """Unhappy paths."""

    @pytest.mark.parametrize("field", ["title", "dueDate"])
    def test_missing_required_field_returns_422(self, client, field):
        body = {k: v for k, v in VALID_TASK.items() if k != field}
        assert client.post("/api/tasks", json=body).status_code == 422

    def test_empty_title_returns_422(self, client):
        assert client.post("/api/tasks", json={**VALID_TASK, "title": ""}).status_code == 422

    def test_unknown_priority_returns_422(self, client):
        assert client.post("/api/tasks", json={**VALID_TASK, "priority": "urgent"}).status_code == 422

    def test_bad_date_returns_422(self, client):
        assert client.post("/api/tasks", json={**VALID_TASK, "dueDate": "next week"}).status_code == 422

    def test_delete_unknown_task_returns_404(self, client):
        assert client.delete("/api/tasks/9999").status_code == 404

    def test_toggle_unknown_task_returns_404(self, client):
        assert client.patch("/api/tasks/9999").status_code == 404

    def test_non_integer_id_returns_422(self, client):
        assert client.delete("/api/tasks/abc").status_code == 422


class TestTaskEndpoints:
    """Happy paths."""

    def test_empty_list(self, client):
        response = client.get("/api/tasks")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_returns_task_with_server_fields(self, client):
        response = client.post("/api/tasks", json=VALID_TASK)
        assert response.status_code == 201
        assert response.json() == {**VALID_TASK, "id": main.TASK_ID_START, "status": "pending"}

    def test_ids_never_collide_with_client_sample_tasks(self, client):
        ids = [client.post("/api/tasks", json=VALID_TASK).json()["id"] for _ in range(3)]
        assert len(set(ids)) == 3
        assert min(ids) > 5

    def test_list_is_newest_first(self, client):
        first = client.post("/api/tasks", json=VALID_TASK).json()
        second = client.post("/api/tasks", json={**VALID_TASK, "title": "Second"}).json()
        assert [t["id"] for t in client.get("/api/tasks").json()] == [second["id"], first["id"]]

    def test_toggle_flips_status_both_ways(self, client):
        task_id = client.post("/api/tasks", json=VALID_TASK).json()["id"]
        assert client.patch(f"/api/tasks/{task_id}").json()["status"] == "completed"
        assert client.patch(f"/api/tasks/{task_id}").json()["status"] == "pending"

    def test_delete_removes_task(self, client):
        task_id = client.post("/api/tasks", json=VALID_TASK).json()["id"]
        response = client.delete(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["id"] == task_id
        assert client.get("/api/tasks").json() == []
