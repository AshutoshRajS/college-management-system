
from datetime import date, datetime

from flask import Blueprint, request, url_for

from app.services.enrollment_service import EnrollmentService
from app.exceptions import ValidationError
from app.utils.responses import success_response


enrollment_bp = Blueprint("enrollments", __name__)


def _serialize_enrollment(enrollment):
    if enrollment is None:
        return None

    data = dict(enrollment)
    enrolled_at = data.get("enrolled_at")

    if isinstance(enrolled_at, datetime):
        data["enrolled_at"] = enrolled_at.isoformat(sep=" ")
    elif isinstance(enrolled_at, date):
        data["enrolled_at"] = enrolled_at.isoformat()

    return data


def _parse_optional_id(value, field_name):
    if value is None:
        return None

    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise ValidationError(
            f"{field_name} must be a valid positive integer."
        )

    if parsed < 1:
        raise ValidationError(
            f"{field_name} must be a valid positive integer."
        )

    return parsed


def _get_json_payload():
    if not request.is_json:
        raise ValidationError("Request body must be JSON.")

    payload = request.get_json()

    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    return payload


@enrollment_bp.route("/enrollments", methods=["GET"])
def get_enrollments():
    student_id = _parse_optional_id(
        request.args.get("student_id"), "student_id"
    )
    course_id = _parse_optional_id(
        request.args.get("course_id"), "course_id"
    )
    semester_id = _parse_optional_id(
        request.args.get("semester_id"), "semester_id"
    )

    enrollments = EnrollmentService.get_all_enrollments(
        student_id=student_id,
        course_id=course_id,
        semester_id=semester_id,
    )

    return success_response(
        data=[_serialize_enrollment(item) for item in enrollments],
        message="Enrollments retrieved successfully.",
    )


@enrollment_bp.route("/enrollments/<int:enrollment_id>", methods=["GET"])
def get_enrollment(enrollment_id):
    enrollment = EnrollmentService.get_enrollment(enrollment_id)

    return success_response(
        data=_serialize_enrollment(enrollment),
        message="Enrollment retrieved successfully.",
    )


@enrollment_bp.route("/enrollments", methods=["POST"])
def create_enrollment():
    payload = _get_json_payload()

    enrollment_id = EnrollmentService.add_enrollment(
        student_id=payload.get("student_id"),
        course_id=payload.get("course_id"),
        semester_id=payload.get("semester_id"),
    )

    enrollment = EnrollmentService.get_enrollment(enrollment_id)

    response, status_code = success_response(
        data=_serialize_enrollment(enrollment),
        message="Enrollment created successfully.",
        status_code=201,
    )

    response.headers["Location"] = url_for(
        "enrollments.get_enrollment",
        enrollment_id=enrollment_id,
    )

    return response, status_code


@enrollment_bp.route(
    "/enrollments/<int:enrollment_id>", methods=["PUT"]
)
def update_enrollment(enrollment_id):
    payload = _get_json_payload()

    enrollment = EnrollmentService.update_enrollment(
        enrollment_id=enrollment_id,
        student_id=payload.get("student_id"),
        course_id=payload.get("course_id"),
        semester_id=payload.get("semester_id"),
    )

    return success_response(
        data=_serialize_enrollment(enrollment),
        message="Enrollment updated successfully.",
    )


@enrollment_bp.route(
    "/enrollments/<int:enrollment_id>", methods=["DELETE"]
)
def delete_enrollment(enrollment_id):
    EnrollmentService.delete_enrollment(enrollment_id)

    return success_response(
        message="Enrollment deleted successfully.",
    )
