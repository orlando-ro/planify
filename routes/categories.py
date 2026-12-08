import sqlite3

from flask import Blueprint, jsonify, request, session

from database import get_db_connection

categories_bp = Blueprint("categories", __name__)


@categories_bp.route("/api/categories", methods=["GET"])
def list_categories():
    if "user_id" not in session:
        return jsonify({"error": "No autorizado"}), 401

    conn = get_db_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, name
            FROM categories
            WHERE user_id = ?
            ORDER BY name COLLATE NOCASE ASC, id ASC
            """,
            (session["user_id"],),
        ).fetchall()
    finally:
        conn.close()

    return jsonify([dict(row) for row in rows]), 200


@categories_bp.route("/api/categories", methods=["POST"])
def create_category():
    if "user_id" not in session:
        return jsonify({"error": "No autorizado"}), 401

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}

    raw_name = data.get("name")
    name = raw_name.strip() if isinstance(raw_name, str) else ""

    if not name:
        return jsonify({"error": "El nombre de la categoría es obligatorio."}), 400

    if len(name) < 2 or len(name) > 30:
        return jsonify({"error": "La categoría debe tener entre 2 y 30 caracteres."}), 400

    conn = get_db_connection()
    try:
        existing = conn.execute(
            """
            SELECT id
            FROM categories
            WHERE user_id = ? AND name = ? COLLATE NOCASE
            """,
            (session["user_id"], name),
        ).fetchone()
        if existing is not None:
            return jsonify({"error": "Ya existe una categoría con ese nombre."}), 409

        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO categories (user_id, name) VALUES (?, ?)",
                (session["user_id"], name),
            )
            category_id = cursor.lastrowid
            conn.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "Ya existe una categoría con ese nombre."}), 409
    finally:
        conn.close()

    return jsonify({"id": category_id, "name": name}), 201


@categories_bp.route("/api/categories/<int:category_id>", methods=["DELETE"])
def delete_category(category_id):
    if "user_id" not in session:
        return jsonify({"error": "No autorizado"}), 401

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM categories WHERE id = ? AND user_id = ?",
            (category_id, session["user_id"]),
        )
        if cursor.rowcount == 0:
            return jsonify({"error": "Categoría no encontrada."}), 404
        conn.commit()
    finally:
        conn.close()

    return jsonify({"message": "Categoría eliminada correctamente.", "id": category_id}), 200
