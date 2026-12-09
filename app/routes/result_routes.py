
from flask import Blueprint, request, url_for

from app.services.result_service import ResultService
from app.exceptions import ValidationError
from app.utils.responses import success_response


result_bp = Blueprint("results", __name__)


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

def serialize_result(result):
    """Convert database values into JSON-friendly values."""

    if result is None:
        return None

    result = dict(result)

    if result.get("created_at") is not None:
        result["created_at"] = result["created_at"].isoformat()

    return result


def _parse_optional_int(value, field_name):
    """Convert an optional query parameter into an integer."""

    if value is None or value == "":
        return None

    try:
        return int(value)
    except (ValueError, TypeError):
        raise ValidationError(
            f"{field_name} must be a valid integer."
        )


def _get_json_payload(required_fields):
    """Validate and retrieve a JSON request body."""

    if not request.is_json:
        raise ValidationError(
            "Content-Type must be application/json."
        )

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    missing_fields = [
        field for field in required_fields
        if field not in payload
    ]

    if missing_fields:
        raise ValidationError(
            f"Missing required fields: {', '.join(missing_fields)}."
        )

    return payload


# ---------------------------------------------------------
# GET /api/v1/results
# ---------------------------------------------------------

@result_bp.route("/results", methods=["GET"])
def get_all_results():
    """Retrieve all results with optional filters."""

    results = ResultService.get_all_results(
        enrollment_id=_parse_optional_int(
            request.args.get("enrollment_id"),
            "enrollment_id",
        ),
        student_id=_parse_optional_int(
            request.args.get("student_id"),
            "student_id",
        ),
        course_id=_parse_optional_int(
            request.args.get("course_id"),
            "course_id",
        ),
        semester_id=_parse_optional_int(
            request.args.get("semester_id"),
            "semester_id",
        ),
        exam_type=request.args.get("exam_type"),
    )

    serialized_results = [
        serialize_result(result)
        for result in results
    ]

    return success_response(
        data=serialized_results,
        message="Results retrieved successfully.",
    )


# ---------------------------------------------------------
# POST /api/v1/results
# ---------------------------------------------------------

@result_bp.route("/results", methods=["POST"])
def create_result():
    """Create a new examination result."""

    payload = _get_json_payload([
        "enrollment_id",
        "exam_type",
        "marks",
        "max_marks",
    ])

    result = ResultService.create_result(
        enrollment_id=payload["enrollment_id"],
        exam_type=payload["exam_type"],
        marks=payload["marks"],
        max_marks=payload["max_marks"],
    )

    result = serialize_result(result)

    response, status_code = success_response(
        data=result,
        message="Result created successfully.",
        status_code=201,
    )

    response.headers["Location"] = url_for(
        "results.get_result",
        result_id=result["id"],
    )

    return response, status_code


# ---------------------------------------------------------
# GET /api/v1/results/enrollment/<enrollment_id>
# ---------------------------------------------------------

@result_bp.route(
    "/results/enrollment/<int:enrollment_id>",
    methods=["GET"],
)
def get_results_by_enrollment(enrollment_id):
    """Retrieve all results belonging to an enrollment."""

    results = ResultService.get_results_by_enrollment(
        enrollment_id
    )

    serialized_results = [
        serialize_result(result)
        for result in results
    ]

    return success_response(
        data=serialized_results,
        message="Enrollment results retrieved successfully.",
    )


# ---------------------------------------------------------
# GET /api/v1/results/<result_id>
# ---------------------------------------------------------

@result_bp.route("/results/<int:result_id>", methods=["GET"])
def get_result(result_id):
    """Retrieve a result by its ID."""

    result = ResultService.get_result_by_id(result_id)

    return success_response(
        data=serialize_result(result),
        message="Result retrieved successfully.",
    )


# ---------------------------------------------------------
# PUT /api/v1/results/<result_id>
# ---------------------------------------------------------

@result_bp.route("/results/<int:result_id>", methods=["PUT"])
def update_result(result_id):
    """Update an existing examination result."""

    payload = _get_json_payload([
        "enrollment_id",
        "exam_type",
        "marks",
        "max_marks",
    ])

    result = ResultService.update_result(
        result_id=result_id,
        enrollment_id=payload["enrollment_id"],
        exam_type=payload["exam_type"],
        marks=payload["marks"],
        max_marks=payload["max_marks"],
    )

    return success_response(
        data=serialize_result(result),
        message="Result updated successfully.",
    )


# ---------------------------------------------------------
# DELETE /api/v1/results/<result_id>
# ---------------------------------------------------------

@result_bp.route(
    "/results/<int:result_id>",
    methods=["DELETE"],
)
def delete_result(result_id):
    """Delete an examination result."""

    ResultService.delete_result(result_id)

    return success_response(
        data=None,
        message="Result deleted successfully.",
    )
