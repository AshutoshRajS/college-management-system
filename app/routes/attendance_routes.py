
from flask import Blueprint, request

from app.exceptions import ValidationError
from app.services.attendance_service import AttendanceService
from app.utils.responses import success_response


attendance_bp = Blueprint("attendance", __name__)


def serialize_attendance(record):
    """Convert attendance record fields into JSON-friendly values."""

    if record is None:
        return None

    data = dict(record)

    attendance_date = data.get("attendance_date")

    if attendance_date is not None and hasattr(attendance_date, "isoformat"):
        data["attendance_date"] = attendance_date.isoformat()

    return data


@attendance_bp.route("/attendance", methods=["GET"])
def list_attendance():
    """List attendance records with optional filters."""

    records = AttendanceService.list_attendance(
        enrollment_id=request.args.get("enrollment_id"),
        student_id=request.args.get("student_id"),
        course_id=request.args.get("course_id"),
        semester_id=request.args.get("semester_id"),
        attendance_date=request.args.get("attendance_date"),
        start_date=request.args.get("start_date"),
        end_date=request.args.get("end_date"),
        status=request.args.get("status"),
    )

    return success_response(
        data=[serialize_attendance(record) for record in records],
        message="Attendance records retrieved successfully",
    )


@attendance_bp.route("/attendance", methods=["POST"])
def create_attendance():
    """Mark attendance for an enrollment."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValidationError("Request body must be a valid JSON object")

    required_fields = ["enrollment_id", "attendance_date", "status"]

    missing_fields = [
        field for field in required_fields if field not in data
    ]

    if missing_fields:
        raise ValidationError(
            f"Missing required fields: {', '.join(missing_fields)}"
        )

    attendance = AttendanceService.create_attendance(
        enrollment_id=data["enrollment_id"],
        attendance_date=data["attendance_date"],
        status=data["status"],
    )

    return success_response(
        data=serialize_attendance(attendance),
        message="Attendance marked successfully",
        status_code=201,
    )


@attendance_bp.route("/attendance/summary", methods=["GET"])
def attendance_summary():
    """Get attendance counts grouped by status."""

    summary = AttendanceService.count_by_status(
        enrollment_id=request.args.get("enrollment_id"),
        start_date=request.args.get("start_date"),
        end_date=request.args.get("end_date"),
    )

    return success_response(
        data=summary,
        message="Attendance summary retrieved successfully",
    )


@attendance_bp.route("/attendance/<int:attendance_id>", methods=["GET"])
def get_attendance(attendance_id):
    """Retrieve one attendance record."""

    attendance = AttendanceService.get_attendance(attendance_id)

    return success_response(
        data=serialize_attendance(attendance),
        message="Attendance record retrieved successfully",
    )


@attendance_bp.route("/attendance/<int:attendance_id>", methods=["PUT"])
def update_attendance(attendance_id):
    """Update an attendance record."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValidationError("Request body must be a valid JSON object")

    required_fields = ["enrollment_id", "attendance_date", "status"]

    missing_fields = [
        field for field in required_fields if field not in data
    ]

    if missing_fields:
        raise ValidationError(
            f"Missing required fields: {', '.join(missing_fields)}"
        )

    attendance = AttendanceService.update_attendance(
        attendance_id=attendance_id,
        enrollment_id=data["enrollment_id"],
        attendance_date=data["attendance_date"],
        status=data["status"],
    )

    return success_response(
        data=serialize_attendance(attendance),
        message="Attendance record updated successfully",
    )


@attendance_bp.route(
    "/attendance/<int:attendance_id>", methods=["DELETE"]
)
def delete_attendance(attendance_id):
    """Delete an attendance record."""

    AttendanceService.delete_attendance(attendance_id)

    return success_response(
        message="Attendance record deleted successfully",
    )
