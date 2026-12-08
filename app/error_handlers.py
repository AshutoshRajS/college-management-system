from flask import current_app
from werkzeug.exceptions import HTTPException

from app.utils.responses import error_response


def register_error_handlers(app):
    """Register centralized application error handlers."""

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):

        return error_response(
            message=error.description,
            status_code=error.code,
            error_code=error.name.upper().replace(" ", "_")
        )

    @app.errorhandler(Exception)
    def handle_unexpected_exception(error):

        current_app.logger.exception(
            "Unexpected application error"
        )

        return error_response(
            message="An unexpected server error occurred",
            status_code=500,
            error_code="INTERNAL_SERVER_ERROR"
        )