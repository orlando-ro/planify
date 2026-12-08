from flask import Blueprint, jsonify, request, session

from database import get_db_connection
from routes.summary import is_task_overdue

create_task_bp = Blueprint("create_task", __name__)


def _parse_category_id(raw_value):
    if raw_value is None or raw_value == "":
        return None, True
    if isinstance(raw_value, bool):
        return None, False
    if isinstance(raw_value, int):
        return raw_value, True
    if isinstance(raw_value, str) and raw_value.strip().isdigit():
        return int(raw_value.strip()), True
    return None, False


@create_task_bp.route("/api/tasks", methods=["POST"])
def create_task():
    if "user_id" not in session:
        return jsonify({"error": "No autorizado"}), 401

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}

    title = data.get("title", "").strip() if isinstance(data.get("title"), str) else ""
    description = (
        data.get("description", "").strip()
        if isinstance(data.get("description"), str)
        else ""
    )
    priority = data.get("priority", "Media")
    due_date = (
        data.get("due_date", "").strip()
        if isinstance(data.get("due_date"), str)
        else ""
    )
    category_id, valid_category_id = _parse_category_id(data.get("category_id"))

    if not title:
        return jsonify({"error": "El título es obligatorio."}), 400

    if len(title) > 100:
        return jsonify({"error": "El título no puede superar los 100 caracteres."}), 400

    if len(description) > 500:
        return jsonify({"error": "La descripción no puede superar los 500 caracteres."}), 400

    if not valid_category_id:
        return jsonify({"error": "Categoría no válida."}), 400

    conn = get_db_connection()
    try:
        if category_id is not None:
            category = conn.execute(
                "SELECT id FROM categories WHERE id = ? AND user_id = ?",
                (category_id, session["user_id"]),
            ).fetchone()
            if category is None:
                return jsonify({"error": "Categoría no válida."}), 400

        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO tasks (user_id, category_id, title, description, priority, due_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (session["user_id"], category_id, title, description, priority, due_date),
        )
        task_id = cursor.lastrowid
        conn.commit()

        row = conn.execute(
            """
            SELECT
                t.id,
                t.title,
                t.description,
                t.priority,
                t.due_date,
                t.status,
                t.category_id,
                c.name AS category_name
            FROM tasks t
            LEFT JOIN categories c ON t.category_id = c.id AND c.user_id = t.user_id
            WHERE t.id = ? AND t.user_id = ?
            """,
            (task_id, session["user_id"]),
        ).fetchone()
    finally:
        conn.close()

    task = dict(row)
    task["is_overdue"] = is_task_overdue(task["status"], task["due_date"])
    return jsonify(task), 201
