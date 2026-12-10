
from decimal import Decimal, ROUND_HALF_UP

from app.exceptions import ValidationError, NotFoundError
from app.repositories.analytics_repository import AnalyticsRepository


class AnalyticsService:
    """Business logic for institutional and academic analytics."""

    @staticmethod
    def _validate_id(value, field_name="id"):
        """
        Validate a positive integer ID.

        Reject booleans, floats, zero, negative values and
        noncanonical numeric strings.
        """
        if isinstance(value, bool):
            raise ValidationError(
                f"{field_name} must be a positive integer."
            )

        if isinstance(value, str):
            if not value.isdigit() or value.startswith("0"):
                raise ValidationError(
                    f"{field_name} must be a positive integer."
                )
            value = int(value)

        if not isinstance(value, int) or value <= 0:
            raise ValidationError(
                f"{field_name} must be a positive integer."
            )

        return value

    @staticmethod
    def _performance_percentage(total_marks, maximum_marks):
        """Calculate weighted performance percentage."""
        total = Decimal(str(total_marks))
        maximum = Decimal(str(maximum_marks))

        if maximum == 0:
            return None

        percentage = (total / maximum) * Decimal("100")

        return percentage.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

    @staticmethod
    def _attendance_percentage(present, absent, late):
        """
        Calculate attendance percentage.

        Present and late count as attended sessions.
        Excused sessions are excluded from the denominator.
        """
        present = int(present or 0)
        absent = int(absent or 0)
        late = int(late or 0)

        denominator = present + absent + late

        if denominator == 0:
            return None

        numerator = present + late

        percentage = (
            Decimal(numerator) / Decimal(denominator)
        ) * Decimal("100")

        return percentage.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

    @classmethod
    def _add_performance_percentage(cls, data):
        """Add the calculated percentage to performance statistics."""
        data = dict(data)

        data["percentage"] = cls._performance_percentage(
            data["total_marks"],
            data["maximum_marks"]
        )

        return data

    @classmethod
    def _add_attendance_percentage(cls, data):
        """
        Normalize attendance counts and calculate attendance percentage.

        Database aggregate functions may return Decimal values.
        API attendance counts should always be JSON integers.
        """
        data = dict(data)

        count_fields = (
            "total_records",
            "present_count",
            "absent_count",
            "late_count",
            "excused_count",
        )

        for field in count_fields:
            data[field] = int(data[field] or 0)

        data["attendance_percentage"] = (
            cls._attendance_percentage(
                data["present_count"],
                data["absent_count"],
                data["late_count"]
            )
        )

        return data

    # ==========================================
    # Institutional overview
    # ==========================================

    @staticmethod
    def get_overview():
        """Return institution-wide analytics."""
        overview = AnalyticsRepository.get_overview()

        return dict(overview)

    # ==========================================
    # Student performance
    # ==========================================

    @classmethod
    def get_student_performance(cls, student_id):
        student_id = cls._validate_id(
            student_id,
            "student_id"
        )

        performance = AnalyticsRepository.get_student_performance(
            student_id
        )

        if performance is None:
            raise NotFoundError("Student not found.")

        return cls._add_performance_percentage(performance)

    # ==========================================
    # Course performance
    # ==========================================

    @classmethod
    def get_course_performance(cls, course_id):
        course_id = cls._validate_id(
            course_id,
            "course_id"
        )

        performance = AnalyticsRepository.get_course_performance(
            course_id
        )

        if performance is None:
            raise NotFoundError("Course not found.")

        return cls._add_performance_percentage(performance)

    # ==========================================
    # Semester performance
    # ==========================================

    @classmethod
    def get_semester_performance(cls, semester_id):
        semester_id = cls._validate_id(
            semester_id,
            "semester_id"
        )

        performance = AnalyticsRepository.get_semester_performance(
            semester_id
        )

        if performance is None:
            raise NotFoundError("Semester not found.")

        return cls._add_performance_percentage(performance)

    # ==========================================
    # Student attendance
    # ==========================================

    @classmethod
    def get_student_attendance(cls, student_id):
        student_id = cls._validate_id(
            student_id,
            "student_id"
        )

        attendance = AnalyticsRepository.get_student_attendance(
            student_id
        )

        if attendance is None:
            raise NotFoundError("Student not found.")

        return cls._add_attendance_percentage(attendance)

    # ==========================================
    # Course attendance
    # ==========================================

    @classmethod
    def get_course_attendance(cls, course_id):
        course_id = cls._validate_id(
            course_id,
            "course_id"
        )

        attendance = AnalyticsRepository.get_course_attendance(
            course_id
        )

        if attendance is None:
            raise NotFoundError("Course not found.")

        return cls._add_attendance_percentage(attendance)
