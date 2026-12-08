from flask import Blueprint, request, url_for

from app.services.student_service import StudentService
from app.exceptions import ValidationError
from app.utils.responses import success_response

student_bp = Blueprint("students", __name__)

def get_student_payload():
    """Extract student fields from the JSON request."""

    data = request.get_json()

    if not isinstance(data, dict):
        raise ValidationError(
            "Request body must be a JSON object."
        )

    return {
        "name": data.get("name"),
        "city": data.get("city"),
        "email": data.get("email"),
        "age": data.get("age"),
        "department_id": data.get("department_id")
    }

@student_bp.route("/students", methods=["GET"])
def get_students():
    """Retrieve all students."""

    students = StudentService.get_all_students()

    return success_response(
        data=students,
        message="Students retrieved successfully"
    )

@student_bp.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    """Retrieve a student by ID."""

    student = StudentService.get_student(student_id)

    return success_response(
        data=student,
        message="Student retrieved successfully"
    )

@student_bp.route("/students", methods=["POST"])
def create_student():
    """Create a new student."""

    payload = get_student_payload()

    student_id = StudentService.add_student(**payload)

    student = StudentService.get_student(student_id)

    response, status_code = success_response(
        data=student,
        message="Student created successfully",
        status_code=201
    )

    response.headers["Location"] = url_for(
        "students.get_student",
        student_id=student_id
    )

    return response, status_code

@student_bp.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    """Update an existing student."""

    payload = get_student_payload()

    student = StudentService.update_student(
        student_id,
        **payload
    )

    return success_response(
        data=student,
        message="Student updated successfully"
    )

@student_bp.route(
    "/students/<int:student_id>/verify",
    methods=["PATCH"]
)
def verify_student(student_id):
    """Mark a student as verified."""

    student = StudentService.verify_student(student_id)

    return success_response(
        data=student,
        message="Student verified successfully"
    )

@student_bp.route(
    "/students/<int:student_id>",
    methods=["DELETE"]
)
def delete_student(student_id):
    """Delete an existing student."""

    StudentService.delete_student(student_id)

    return success_response(
        message="Student deleted successfully"
    )

@student_bp.route("/students/search", methods=["GET"])
def search_students():
    """Search students by name, city or email."""

    keyword = request.args.get("q", "").strip()

    if not keyword:
        raise ValidationError(
            "Search keyword is required."
        )

    students = StudentService.search_students(keyword)

    return success_response(
        data=students,
        message="Search completed successfully"
    )