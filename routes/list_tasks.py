from datetime import date

from flask import Blueprint, jsonify, request, session

from database import get_db_connection
from routes.summary import is_task_overdue

list_tasks_bp = Blueprint("list_tasks", __name__)


SORT_CLAUSES = {
    "recent": "ORDER BY t.id DESC",
    "due_date_asc": (
        "ORDER BY CASE WHEN t.due_date = '' OR t.due_date IS NULL THEN 1 ELSE 0 END ASC, "
        "t.due_date ASC, t.id DESC"
    ),
    "priority_desc": (
        "ORDER BY CASE t.priority WHEN 'Alta' THEN 1 WHEN 'Media' THEN 2 ELSE 3 END ASC, "
        "t.id DESC"
    ),
}


@list_tasks_bp.route("/api/tasks", methods=["GET"])
def list_tasks():
    if "user_id" not in session:
        return jsonify({"error": "No autorizado"}), 401

    status_filter = request.args.get("status", "").strip()
    priority_filter = request.args.get("priority", "").strip()
    category_filter = request.args.get("category_id", "").strip()
    search_query = request.args.get("q", "").strip()
    sort_option = request.args.get("sort", "recent").strip()

    query = """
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
        WHERE t.user_id = ?
    """
    params = [session["user_id"]]

    if status_filter in ("Pendiente", "Completada"):
        query += " AND t.status = ?"
        params.append(status_filter)

    if priority_filter in ("Alta", "Media", "Baja"):
        query += " AND t.priority = ?"
        params.append(priority_filter)

    if category_filter:
        if category_filter.isdigit():
            query += " AND t.category_id = ?"
            params.append(int(category_filter))
        else:
            query += " AND 1 = 0"

    if search_query:
        pattern = f"%{search_query.lower()}%"
        query += " AND (LOWER(t.title) LIKE ? OR LOWER(t.description) LIKE ?)"
        params.extend([pattern, pattern])

    order_clause = SORT_CLAUSES.get(sort_option, SORT_CLAUSES["recent"])
    query += f" {order_clause}"

    conn = get_db_connection()
    try:
        rows = conn.execute(query, params).fetchall()
    finally:
        conn.close()

    today = date.today().isoformat()
    tasks = []
    for row in rows:
        task = dict(row)
        task["is_overdue"] = is_task_overdue(task["status"], task["due_date"], today)
        tasks.append(task)
    return jsonify(tasks), 200
