# tests/test_api.py
import os
import json
from src.app import create_app


def make_client():
    """Create a Flask test client with in-memory SQLite DB."""
    os.environ["DATABASE_URL"] = "sqlite:///:memory:"
    app = create_app()
    app.testing = True
    return app.test_client()


def test_crud_flow():
    c = make_client()

    # Initially empty
    r = c.get("/todos")
    assert r.status_code == 200
    assert r.get_json() == []

    # Create
    r = c.post(
        "/todos",
        data=json.dumps({"title": "Write tests"}),
        content_type="application/json",
    )
    assert r.status_code == 201
    todo = r.get_json()
    assert todo["title"] == "Write tests"
    tid = todo["id"]

    # Read
    r = c.get(f"/todos/{tid}")
    assert r.status_code == 200
    assert r.get_json()["id"] == tid

    # Update
    r = c.put(
        f"/todos/{tid}",
        data=json.dumps({"completed": True, "title": "Write better tests"}),
        content_type="application/json",
    )
    assert r.status_code == 200
    updated = r.get_json()
    assert updated["completed"] is True
    assert updated["title"] == "Write better tests"

    # Delete
    r = c.delete(f"/todos/{tid}")
    assert r.status_code == 204

    # Should 404 after delete
    r = c.get(f"/todos/{tid}")
    assert r.status_code == 404
