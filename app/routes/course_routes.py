
from flask import Blueprint, request, url_for

from app.services.course_service import CourseService
from app.exceptions import ValidationError
from app.utils.responses import success_response


course_bp = Blueprint("courses", __name__)


def get_course_payload():
    """Extract course information from the request body."""

    data = request.get_json()

    if not isinstance(data, dict):
        raise ValidationError(
            "Request body must be a JSON object."
        )

    return {
        "code": data.get("code"),
        "name": data.get("name"),
        "credits": data.get("credits"),
        "department_id": data.get("department_id")
    }


@course_bp.route("/courses", methods=["GET"])
def get_courses():
    """Retrieve all courses or filter by department."""

    department_id = request.args.get("department_id")

    if department_id is not None:
        try:
            department_id = int(department_id)
        except ValueError:
            raise ValidationError("Invalid department ID.")

    courses = CourseService.get_all_courses(
        department_id=department_id
    )

    return success_response(
        data=courses,
        message="Courses retrieved successfully"
    )


@course_bp.route("/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    """Retrieve a specific course."""

    course = CourseService.get_course(course_id)

    return success_response(
        data=course,
        message="Course retrieved successfully"
    )


@course_bp.route("/courses", methods=["POST"])
def create_course():
    """Create a new course."""

    payload = get_course_payload()

    course_id = CourseService.add_course(**payload)

    course = CourseService.get_course(course_id)

    response, status_code = success_response(
        data=course,
        message="Course created successfully",
        status_code=201
    )

    response.headers["Location"] = url_for(
        "courses.get_course",
        course_id=course_id
    )

    return response, status_code


@course_bp.route("/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    """Update an existing course."""

    payload = get_course_payload()

    course = CourseService.update_course(
        course_id,
        **payload
    )

    return success_response(
        data=course,
        message="Course updated successfully"
    )


@course_bp.route("/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    """Delete an existing course."""

    CourseService.delete_course(course_id)

    return success_response(
        message="Course deleted successfully"
    )
