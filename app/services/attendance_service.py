
from datetime import date, datetime

from app.exceptions import (
    ConflictError,
    NotFoundError,
    ValidationError,
)
from app.repositories.attendance_repository import AttendanceRepository
from app.repositories.enrollment_repository import EnrollmentRepository


class AttendanceService:
    """Business logic and validation for attendance management."""

    VALID_STATUSES = {"present", "absent", "late", "excused"}

    @staticmethod
    def _validate_positive_id(value, field_name):
        """Validate that an ID is a positive integer."""
        if isinstance(value, bool):
            raise ValidationError(f"{field_name} must be a positive integer")

        try:
            parsed = int(value)
        except (TypeError, ValueError):
            raise ValidationError(
                f"{field_name} must be a positive integer"
            )

        if parsed <= 0 or str(parsed) != str(value).strip():
            raise ValidationError(
                f"{field_name} must be a positive integer"
            )

        return parsed

    @staticmethod
    def _validate_date(value, field_name="attendance_date"):
        """Accept a date object or a YYYY-MM-DD string."""
        if isinstance(value, datetime):
            raise ValidationError(
                f"{field_name} must be a date, not a datetime"
            )

        if isinstance(value, date):
            return value

        if not isinstance(value, str):
            raise ValidationError(
                f"{field_name} must be in YYYY-MM-DD format"
            )

        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            raise ValidationError(
                f"{field_name} must be a valid date in YYYY-MM-DD format"
            )

        if parsed.isoformat() != value:
            raise ValidationError(
                f"{field_name} must be in YYYY-MM-DD format"
            )

        return parsed

    @classmethod
    def _validate_status(cls, status):
        """Validate attendance status."""
        if not isinstance(status, str):
            raise ValidationError("status must be a string")

        status = status.strip().lower()

        if status not in cls.VALID_STATUSES:
            allowed = ", ".join(sorted(cls.VALID_STATUSES))
            raise ValidationError(
                f"status must be one of: {allowed}"
            )

        return status

    @staticmethod
    def _get_enrollment(enrollment_id):
        """Ensure the referenced enrollment exists."""
        enrollment = EnrollmentRepository.find_by_id(enrollment_id)

        if enrollment is None:
            raise NotFoundError(
                f"Enrollment with ID {enrollment_id} was not found"
            )

        return enrollment

    @classmethod
    def list_attendance(
        cls,
        enrollment_id=None,
        student_id=None,
        course_id=None,
        semester_id=None,
        attendance_date=None,
        start_date=None,
        end_date=None,
        status=None,
    ):
        """List attendance records with optional filters."""

        id_filters = {
            "enrollment_id": enrollment_id,
            "student_id": student_id,
            "course_id": course_id,
            "semester_id": semester_id,
        }

        validated_filters = {}

        for field, value in id_filters.items():
            if value is not None:
                validated_filters[field] = cls._validate_positive_id(
                    value, field
                )
            else:
                validated_filters[field] = None

        if attendance_date is not None:
            attendance_date = cls._validate_date(attendance_date)

        if start_date is not None:
            start_date = cls._validate_date(start_date, "start_date")

        if end_date is not None:
            end_date = cls._validate_date(end_date, "end_date")

        if start_date and end_date and start_date > end_date:
            raise ValidationError(
                "start_date cannot be later than end_date"
            )

        if status is not None:
            status = cls._validate_status(status)

        return AttendanceRepository.find_all(
            **validated_filters,
            attendance_date=attendance_date,
            start_date=start_date,
            end_date=end_date,
            status=status,
        )

    @classmethod
    def get_attendance(cls, attendance_id):
        """Retrieve one attendance record."""
        attendance_id = cls._validate_positive_id(
            attendance_id, "attendance_id"
        )

        attendance = AttendanceRepository.find_by_id(attendance_id)

        if attendance is None:
            raise NotFoundError(
                f"Attendance record with ID {attendance_id} was not found"
            )

        return attendance

    @classmethod
    def create_attendance(
        cls, enrollment_id, attendance_date, status
    ):
        """Create an attendance record after business validation."""

        enrollment_id = cls._validate_positive_id(
            enrollment_id, "enrollment_id"
        )
        attendance_date = cls._validate_date(attendance_date)
        status = cls._validate_status(status)

        cls._get_enrollment(enrollment_id)

        existing = AttendanceRepository.find_by_enrollment_and_date(
            enrollment_id, attendance_date
        )

        if existing is not None:
            raise ConflictError(
                "Attendance already exists for this enrollment and date"
            )

        attendance_id = AttendanceRepository.create(
            enrollment_id=enrollment_id,
            attendance_date=attendance_date,
            status=status,
        )

        return cls.get_attendance(attendance_id)

    @classmethod
    def update_attendance(
        cls, attendance_id, enrollment_id, attendance_date, status
    ):
        """Update an existing attendance record."""

        attendance_id = cls._validate_positive_id(
            attendance_id, "attendance_id"
        )
        enrollment_id = cls._validate_positive_id(
            enrollment_id, "enrollment_id"
        )
        attendance_date = cls._validate_date(attendance_date)
        status = cls._validate_status(status)

        cls.get_attendance(attendance_id)
        cls._get_enrollment(enrollment_id)

        duplicate = AttendanceRepository.find_by_enrollment_and_date(
            enrollment_id, attendance_date
        )

        if duplicate is not None and duplicate["id"] != attendance_id:
            raise ConflictError(
                "Attendance already exists for this enrollment and date"
            )

        AttendanceRepository.update(
            attendance_id=attendance_id,
            enrollment_id=enrollment_id,
            attendance_date=attendance_date,
            status=status,
        )

        return cls.get_attendance(attendance_id)

    @classmethod
    def delete_attendance(cls, attendance_id):
        """Delete an existing attendance record."""
        attendance_id = cls._validate_positive_id(
            attendance_id, "attendance_id"
        )

        cls.get_attendance(attendance_id)
        AttendanceRepository.delete(attendance_id)

        return True

    @classmethod
    def count_by_status(
        cls, enrollment_id=None, start_date=None, end_date=None
    ):
        """Return attendance counts grouped by status."""

        if enrollment_id is not None:
            enrollment_id = cls._validate_positive_id(
                enrollment_id, "enrollment_id"
            )

        if start_date is not None:
            start_date = cls._validate_date(start_date, "start_date")

        if end_date is not None:
            end_date = cls._validate_date(end_date, "end_date")

        if start_date and end_date and start_date > end_date:
            raise ValidationError(
                "start_date cannot be later than end_date"
            )

        if enrollment_id is not None:
            cls._get_enrollment(enrollment_id)

        counts = AttendanceRepository.count_by_status(
        enrollment_id=enrollment_id,
        start_date=start_date,
        end_date=end_date,
        )

        return {
            "present": counts.get("present", 0),
            "absent": counts.get("absent", 0),
            "late": counts.get("late", 0),
            "excused": counts.get("excused", 0),
        }
