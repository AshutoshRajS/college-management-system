from flask import Blueprint, jsonify

from app.database import get_cursor


health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health_check():
    """Check whether the Flask application is running."""

    return jsonify({
        "status": "success",
        "message": "College Management API is running",
        "version": "1.0.0"
    }), 200


@health_bp.route("/health/database", methods=["GET"])
def database_health_check():
    """Check whether the database is accessible."""

    try:
        with get_cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()

        return jsonify({
            "status": "success",
            "message": "Database connection successful"
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Database connection failed"
        }), 503