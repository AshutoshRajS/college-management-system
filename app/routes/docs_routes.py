from pathlib import Path

from flask import Blueprint, render_template, send_file


docs_bp = Blueprint("docs", __name__)


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@docs_bp.route("/docs", methods=["GET"])
def swagger_ui():
    """Display interactive API documentation."""

    return render_template("swagger.html")


@docs_bp.route("/openapi.yaml", methods=["GET"])
def openapi_spec():
    """Serve the OpenAPI specification."""

    return send_file(
        PROJECT_ROOT / "docs" / "openapi.yaml",
        mimetype="application/yaml"
    )