from datetime import date

from flask import Blueprint, jsonify, session

from database import get_db_connection

summary_bp = Blueprint("summary", __name__)


def is_task_overdue(status, due_date, today=None):
    if today is None:
        today = date.today().isoformat()
    return status == "Pendiente" and bool(due_date) and due_date < today


@summary_bp.route("/api/tasks/summary", methods=["GET"])
def get_tasks_summary():
    if "user_id" not in session:
        return jsonify({"error": "No autorizado"}), 401

    conn = get_db_connection()
    try:
        rows = conn.execute(
            "SELECT status, due_date FROM tasks WHERE user_id = ?",
            (session["user_id"],),
        ).fetchall()
    finally:
        conn.close()

    today = date.today().isoformat()
    total = len(rows)
    pending = sum(1 for row in rows if row["status"] == "Pendiente")
    completed = sum(1 for row in rows if row["status"] == "Completada")
    overdue = sum(
        1 for row in rows if is_task_overdue(row["status"], row["due_date"], today)
    )
    progress_percent = 0 if total == 0 else round(completed * 100 / total)

    return jsonify(
        {
            "total": total,
            "pending": pending,
            "completed": completed,
            "overdue": overdue,
            "progress_percent": progress_percent,
        }
    ), 200
