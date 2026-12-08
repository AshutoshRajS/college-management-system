from flask import jsonify


def success_response(
    data=None,
    message="Operation successful",
    status_code=200
):
    """Generate a standardized successful API response."""

    response = {
        "status": "success",
        "message": message
    }

    if data is not None:
        response["data"] = data

    return jsonify(response), status_code


def error_response(
    message,
    status_code=400,
    error_code="BAD_REQUEST",
    details=None
):
    """Generate a standardized API error response."""

    response = {
        "status": "error",
        "message": message,
        "error": {
            "code": error_code
        }
    }

    if details is not None:
        response["error"]["details"] = details

    return jsonify(response), status_code