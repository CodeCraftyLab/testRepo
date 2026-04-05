import pytest
from fastapi.testclient import TestClient
import app.routes as routes_module
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_store() -> None:
    """Reset in-memory store before every test so tests don't bleed into each other."""
    routes_module._todos.clear()
    routes_module._next_id = 1


def data(r) -> object:
    """Unwrap the success envelope."""
    body = r.json()
    assert body["success"] is True
    return body["data"]


def error(r) -> str:
    """Unwrap the error envelope."""
    body = r.json()
    assert body["success"] is False
    return body["error"]


# ---------------------------------------------------------------------------
# GET /todos
# ---------------------------------------------------------------------------

def test_list_todos_empty() -> None:
    r = client.get("/todos")
    assert r.status_code == 200
    assert data(r) == []


def test_list_todos_returns_all() -> None:
    client.post("/todos", json={"title": "A"})
    client.post("/todos", json={"title": "B"})
    r = client.get("/todos")
    assert r.status_code == 200
    assert len(data(r)) == 2


# ---------------------------------------------------------------------------
# POST /todos
# ---------------------------------------------------------------------------

def test_create_todo_defaults() -> None:
    r = client.post("/todos", json={"title": "Buy milk"})
    assert r.status_code == 201
    body = data(r)
    assert body["id"] == 1
    assert body["title"] == "Buy milk"
    assert body["done"] is False
    assert body["priority"] == "medium"


def test_create_todo_custom_fields() -> None:
    r = client.post("/todos", json={"title": "Urgent", "done": True, "priority": "high"})
    assert r.status_code == 201
    body = data(r)
    assert body["done"] is True
    assert body["priority"] == "high"


def test_create_todo_invalid_priority() -> None:
    r = client.post("/todos", json={"title": "Bad", "priority": "critical"})
    assert r.status_code == 422


def test_create_todo_missing_title() -> None:
    r = client.post("/todos", json={"done": False})
    assert r.status_code == 422


def test_create_todo_empty_title() -> None:
    r = client.post("/todos", json={"title": ""})
    assert r.status_code == 422


def test_create_todo_ids_increment() -> None:
    r1 = client.post("/todos", json={"title": "First"})
    r2 = client.post("/todos", json={"title": "Second"})
    assert data(r1)["id"] == 1
    assert data(r2)["id"] == 2


# ---------------------------------------------------------------------------
# GET /todos/{id}
# ---------------------------------------------------------------------------

def test_get_todo() -> None:
    client.post("/todos", json={"title": "Find me"})
    r = client.get("/todos/1")
    assert r.status_code == 200
    assert data(r)["title"] == "Find me"


def test_get_todo_not_found() -> None:
    r = client.get("/todos/99")
    assert r.status_code == 404
    assert error(r) == "Todo not found"


# ---------------------------------------------------------------------------
# PUT /todos/{id}
# ---------------------------------------------------------------------------

def test_update_title() -> None:
    client.post("/todos", json={"title": "Old title"})
    r = client.put("/todos/1", json={"title": "New title"})
    assert r.status_code == 200
    assert data(r)["title"] == "New title"


def test_update_done() -> None:
    client.post("/todos", json={"title": "Task"})
    r = client.put("/todos/1", json={"done": True})
    assert r.status_code == 200
    assert data(r)["done"] is True


def test_update_priority() -> None:
    client.post("/todos", json={"title": "Task"})
    r = client.put("/todos/1", json={"priority": "low"})
    assert r.status_code == 200
    assert data(r)["priority"] == "low"


def test_update_partial_leaves_other_fields_unchanged() -> None:
    client.post("/todos", json={"title": "Task", "priority": "high"})
    r = client.put("/todos/1", json={"done": True})
    body = data(r)
    assert body["title"] == "Task"
    assert body["priority"] == "high"
    assert body["done"] is True


def test_update_empty_title_rejected() -> None:
    client.post("/todos", json={"title": "Task"})
    r = client.put("/todos/1", json={"title": ""})
    assert r.status_code == 422


def test_update_not_found() -> None:
    r = client.put("/todos/99", json={"title": "Ghost"})
    assert r.status_code == 404
    assert error(r) == "Todo not found"


# ---------------------------------------------------------------------------
# DELETE /todos/{id}
# ---------------------------------------------------------------------------

def test_delete_todo() -> None:
    client.post("/todos", json={"title": "Delete me"})
    r = client.delete("/todos/1")
    assert r.status_code == 200
    assert data(r) is None
    assert client.get("/todos/1").status_code == 404


def test_delete_removes_only_target() -> None:
    client.post("/todos", json={"title": "Keep"})
    client.post("/todos", json={"title": "Remove"})
    client.delete("/todos/2")
    todos = data(client.get("/todos"))
    assert len(todos) == 1
    assert todos[0]["title"] == "Keep"


def test_delete_not_found() -> None:
    r = client.delete("/todos/99")
    assert r.status_code == 404
    assert error(r) == "Todo not found"


# ---------------------------------------------------------------------------
# GET /todos/filter/by-priority
# ---------------------------------------------------------------------------

def test_filter_by_priority_returns_matching() -> None:
    client.post("/todos", json={"title": "High 1", "priority": "high"})
    client.post("/todos", json={"title": "Low 1", "priority": "low"})
    client.post("/todos", json={"title": "High 2", "priority": "high"})
    r = client.get("/todos/filter/by-priority?priority=high")
    assert r.status_code == 200
    results = data(r)
    assert len(results) == 2
    assert all(t["priority"] == "high" for t in results)


def test_filter_by_priority_empty_result() -> None:
    client.post("/todos", json={"title": "Low task", "priority": "low"})
    r = client.get("/todos/filter/by-priority?priority=high")
    assert r.status_code == 200
    assert data(r) == []


def test_filter_by_priority_invalid_value() -> None:
    r = client.get("/todos/filter/by-priority?priority=urgent")
    assert r.status_code == 422
