from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db_connection

profile_bp = Blueprint("profile", __name__)


def _extract_str(data, key):
    value = data.get(key)
    return value if isinstance(value, str) else ""


@profile_bp.route("/api/profile", methods=["GET"])
def get_profile():
    if "user_id" not in session:
        return jsonify({"error": "No autorizado"}), 401

    conn = get_db_connection()
    try:
        user = conn.execute(
            "SELECT username FROM users WHERE id = ?",
            (session["user_id"],),
        ).fetchone()
    finally:
        conn.close()

    if user is None:
        return jsonify({"error": "No autorizado"}), 401

    return jsonify({"username": user["username"]}), 200


@profile_bp.route("/api/profile/password", methods=["PUT"])
def update_password():
    if "user_id" not in session:
        return jsonify({"error": "No autorizado"}), 401

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}

    current_password = _extract_str(data, "current_password")
    new_password = _extract_str(data, "new_password")
    confirm_password = _extract_str(data, "confirm_password")

    if not current_password or not new_password or not confirm_password:
        return jsonify({"error": "Debes completar todos los campos."}), 400

    conn = get_db_connection()
    try:
        user = conn.execute(
            "SELECT password_hash FROM users WHERE id = ?",
            (session["user_id"],),
        ).fetchone()

        if user is None:
            return jsonify({"error": "No autorizado"}), 401

        if not check_password_hash(user["password_hash"], current_password):
            return jsonify({"error": "La contraseña actual es incorrecta."}), 400

        if len(new_password) < 4 or len(new_password) > 100:
            return (
                jsonify(
                    {
                        "error": "La nueva contraseña debe tener entre 4 y 100 caracteres."
                    }
                ),
                400,
            )

        if new_password != confirm_password:
            return jsonify({"error": "Las contraseñas nuevas no coinciden."}), 400

        if new_password == current_password:
            return (
                jsonify(
                    {"error": "La nueva contraseña debe ser diferente a la actual."}
                ),
                400,
            )

        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (generate_password_hash(new_password), session["user_id"]),
        )
        conn.commit()
    finally:
        conn.close()

    return jsonify({"message": "Contraseña actualizada correctamente."}), 200
