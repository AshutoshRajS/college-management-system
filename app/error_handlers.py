from flask import current_app
from werkzeug.exceptions import HTTPException

from app.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError,
    DatabaseError,
)

from app.utils.responses import error_response


def register_error_handlers(app):
    """Register centralized application error handlers."""

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):

        return error_response(
            message=str(error),
            status_code=400,
            error_code="VALIDATION_ERROR"
        )

    @app.errorhandler(NotFoundError)
    def handle_not_found_error(error):

        return error_response(
            message=str(error),
            status_code=404,
            error_code="NOT_FOUND"
        )

    @app.errorhandler(ConflictError)
    def handle_conflict_error(error):

        current_app.logger.warning(
            "Database constraint violation"
        )

        return error_response(
            message="The operation conflicts with existing data",
            status_code=409,
            error_code="CONFLICT"
        )

    @app.errorhandler(DatabaseError)
    def handle_database_error(error):

        current_app.logger.exception(
            "Database operation failed"
        )

        return error_response(
            message="A database operation failed",
            status_code=500,
            error_code="DATABASE_ERROR"
        )

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):

        response, status_code = error_response(
            message=error.description,
            status_code=error.code,
            error_code=error.name.upper().replace(" ", "_")
        )

        original_response = error.get_response()

        for header, value in original_response.headers:
            if header.lower() not in (
                "content-type",
                "content-length"
            ):
                response.headers.add(header, value)

        return response, status_code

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