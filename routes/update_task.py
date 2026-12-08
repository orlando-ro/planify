from flask import Blueprint, jsonify, request, session

from database import get_db_connection
from routes.summary import is_task_overdue

update_task_bp = Blueprint("update_task", __name__)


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


@update_task_bp.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    if "user_id" not in session:
        return jsonify({"error": "No autorizado"}), 401

    conn = get_db_connection()
    try:
        task = conn.execute(
            "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, session["user_id"]),
        ).fetchone()

        if not task:
            return jsonify({"error": "Tarea no encontrada."}), 404

        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}

        title = data.get("title", task["title"]).strip()
        description = data.get("description", task["description"] or "").strip()
        priority = data.get("priority", task["priority"])
        due_date = data.get("due_date", task["due_date"] or "").strip()
        status = data.get("status", task["status"])

        if "category_id" in data:
            category_id, valid_category_id = _parse_category_id(data.get("category_id"))
            if not valid_category_id:
                return jsonify({"error": "Categoría no válida."}), 400
        else:
            category_id = task["category_id"]

        if not title:
            return jsonify({"error": "El título es obligatorio."}), 400

        if len(title) > 100:
            return jsonify({"error": "El título no puede superar los 100 caracteres."}), 400

        if len(description) > 500:
            return jsonify({"error": "La descripción no puede superar los 500 caracteres."}), 400

        if priority not in ("Alta", "Media", "Baja"):
            return jsonify({"error": "Prioridad no válida."}), 400

        if status not in ("Pendiente", "Completada"):
            return jsonify({"error": "Estado no válido."}), 400

        if category_id is not None:
            category = conn.execute(
                "SELECT id FROM categories WHERE id = ? AND user_id = ?",
                (category_id, session["user_id"]),
            ).fetchone()
            if category is None:
                return jsonify({"error": "Categoría no válida."}), 400

        conn.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, priority = ?, due_date = ?, status = ?, category_id = ?
            WHERE id = ? AND user_id = ?
            """,
            (
                title,
                description,
                priority,
                due_date,
                status,
                category_id,
                task_id,
                session["user_id"],
            ),
        )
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

    task_data = dict(row)
    task_data["is_overdue"] = is_task_overdue(task_data["status"], task_data["due_date"])
    return jsonify(task_data), 200
