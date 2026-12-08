
from flask import Blueprint, request, url_for

from app.services.semester_service import SemesterService
from app.exceptions import ValidationError
from app.utils.responses import success_response


semester_bp = Blueprint("semesters", __name__)


def get_semester_payload():
    """Extract semester information from a JSON request."""

    data = request.get_json()

    if not isinstance(data, dict):
        raise ValidationError(
            "Request body must be a JSON object."
        )

    return {
        "name": data.get("name"),
        "start_date": data.get("start_date"),
        "end_date": data.get("end_date")
    }


def serialize_semester(semester):
    """Convert database dates into ISO-formatted strings."""

    return {
        **semester,
        "start_date": semester["start_date"].isoformat(),
        "end_date": semester["end_date"].isoformat()
    }


@semester_bp.route("/semesters", methods=["GET"])
def get_semesters():
    semesters = SemesterService.get_all_semesters()

    return success_response(
        data=[
            serialize_semester(semester)
            for semester in semesters
        ],
        message="Semesters retrieved successfully"
    )


@semester_bp.route(
    "/semesters/<int:semester_id>",
    methods=["GET"]
)
def get_semester(semester_id):
    semester = SemesterService.get_semester(
        semester_id
    )

    return success_response(
        data=serialize_semester(semester),
        message="Semester retrieved successfully"
    )


@semester_bp.route("/semesters", methods=["POST"])
def create_semester():
    payload = get_semester_payload()

    semester_id = SemesterService.add_semester(
        **payload
    )

    semester = SemesterService.get_semester(
        semester_id
    )

    response, status_code = success_response(
        data=serialize_semester(semester),
        message="Semester created successfully",
        status_code=201
    )

    response.headers["Location"] = url_for(
        "semesters.get_semester",
        semester_id=semester_id
    )

    return response, status_code


@semester_bp.route(
    "/semesters/<int:semester_id>",
    methods=["PUT"]
)
def update_semester(semester_id):
    payload = get_semester_payload()

    semester = SemesterService.update_semester(
        semester_id,
        **payload
    )

    return success_response(
        data=serialize_semester(semester),
        message="Semester updated successfully"
    )


@semester_bp.route(
    "/semesters/<int:semester_id>",
    methods=["DELETE"]
)
def delete_semester(semester_id):
    SemesterService.delete_semester(semester_id)

    return success_response(
        message="Semester deleted successfully"
    )
