# src/app.py
import os
from flask import Flask, jsonify, request
from werkzeug.exceptions import NotFound, BadRequest
from .db import set_engine, get_session, remove_session, create_tables, health_check
from .models import ToDo


def create_app(database_url: str | None = None) -> Flask:
    app = Flask(__name__)

    # Configure database
    db_url = database_url or os.getenv("DATABASE_URL", "sqlite:////data/todo.db")
    set_engine(db_url)
    create_tables()

    # Clean up sessions
    @app.teardown_appcontext
    def cleanup(exception=None):
        remove_session()

    # Health endpoints
    @app.get("/healthz")
    def healthz():
        return jsonify({"status": "ok"})

    @app.get("/readyz")
    def readyz():
        ok, msg = health_check()
        status = 200 if ok else 503
        return jsonify({"db": ok, "detail": msg}), status

    # Root endpoint
    @app.get("/")
    def root():
        return jsonify({"service": "flask-todo", "version": "1.0.0"})

    # CRUD for todos
    @app.get("/todos")
    def list_todos():
        s = get_session()
        items = s.query(ToDo).order_by(ToDo.id.asc()).all()
        return jsonify([i.to_dict() for i in items])

    @app.post("/todos")
    def create_todo():
        s = get_session()
        data = request.get_json(silent=True) or {}
        title = data.get("title")
        if not title or not isinstance(title, str):
            raise BadRequest("'title' (string) is required")
        completed = bool(data.get("completed", False))
        todo = ToDo(title=title.strip(), completed=completed)
        s.add(todo)
        s.commit()
        s.refresh(todo)
        return jsonify(todo.to_dict()), 201

    @app.get("/todos/<int:todo_id>")
    def get_todo(todo_id: int):
        s = get_session()
        todo = s.get(ToDo, todo_id)
        if not todo:
            raise NotFound("todo not found")
        return jsonify(todo.to_dict())

    @app.put("/todos/<int:todo_id>")
    def update_todo(todo_id: int):
        s = get_session()
        todo = s.get(ToDo, todo_id)
        if not todo:
            raise NotFound("todo not found")
        data = request.get_json(silent=True) or {}
        if "title" in data:
            if not isinstance(data["title"], str) or not data["title"].strip():
                raise BadRequest("'title' must be a non-empty string")
            todo.title = data["title"].strip()
        if "completed" in data:
            todo.completed = bool(data["completed"])
        s.add(todo)
        s.commit()
        s.refresh(todo)
        return jsonify(todo.to_dict())

    @app.delete("/todos/<int:todo_id>")
    def delete_todo(todo_id: int):
        s = get_session()
        todo = s.get(ToDo, todo_id)
        if not todo:
            raise NotFound("todo not found")
        s.delete(todo)
        s.commit()
        return ("", 204)

    # Error handlers
    @app.errorhandler(BadRequest)
    def handle_400(e):
        return jsonify({"error": str(e)}), 400

    @app.errorhandler(NotFound)
    def handle_404(e):
        return jsonify({"error": str(e)}), 404

    @app.errorhandler(Exception)
    def handle_500(e):
        return jsonify({"error": "internal server error"}), 500

    return app
