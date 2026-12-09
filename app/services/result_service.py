
from decimal import Decimal, InvalidOperation

from app.repositories.result_repository import ResultRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.exceptions import (
    ValidationError,
    NotFoundError,
)


class ResultService:
    """Business logic for managing student examination results."""

    VALID_EXAM_TYPES = {
        "assignment",
        "quiz",
        "midterm",
        "endterm",
    }

    MAX_DECIMAL_VALUE = Decimal("9999.99")

    @staticmethod
    def _validate_id(value, field_name):
        """Validate that an ID is a positive integer."""
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValidationError(
                f"{field_name} must be a positive integer."
            )

        return value

    @staticmethod
    def _validate_optional_id(value, field_name):
        """Validate an optional filter ID."""
        if value is None:
            return None

        return ResultService._validate_id(value, field_name)

    @classmethod
    def _validate_exam_type(cls, exam_type):
        """Validate the examination type."""
        if not isinstance(exam_type, str):
            raise ValidationError("exam_type must be a string.")

        exam_type = exam_type.strip().lower()

        if exam_type not in cls.VALID_EXAM_TYPES:
            raise ValidationError(
                "exam_type must be one of: "
                "assignment, quiz, midterm, endterm."
            )

        return exam_type

    @staticmethod
    def _validate_marks(marks, max_marks):
        """Validate marks using Decimal to avoid floating-point errors."""

        if isinstance(marks, bool) or isinstance(max_marks, bool):
            raise ValidationError("Marks must be numeric values.")

        try:
            marks = Decimal(str(marks))
            max_marks = Decimal(str(max_marks))
        except (InvalidOperation, ValueError, TypeError):
            raise ValidationError("Marks must be valid numeric values.")

        if not marks.is_finite() or not max_marks.is_finite():
            raise ValidationError("Marks must be finite numeric values.")

        if marks < 0:
            raise ValidationError("marks cannot be negative.")

        if max_marks <= 0:
            raise ValidationError("max_marks must be greater than zero.")

        if marks > max_marks:
            raise ValidationError("marks cannot exceed max_marks.")

        if marks > ResultService.MAX_DECIMAL_VALUE:
            raise ValidationError("marks cannot exceed 9999.99.")

        if max_marks > ResultService.MAX_DECIMAL_VALUE:
            raise ValidationError("max_marks cannot exceed 9999.99.")

        if marks.as_tuple().exponent < -2:
            raise ValidationError("marks can have at most 2 decimal places.")

        if max_marks.as_tuple().exponent < -2:
            raise ValidationError(
                "max_marks can have at most 2 decimal places."
            )

        return marks, max_marks

    @classmethod
    def _validate_enrollment(cls, enrollment_id):
        """Check whether the referenced enrollment exists."""
        enrollment_id = cls._validate_id(
            enrollment_id,
            "enrollment_id",
        )

        enrollment = EnrollmentRepository.find_by_id(enrollment_id)

        if enrollment is None:
            raise ValidationError("Enrollment does not exist.")

        return enrollment_id

    @classmethod
    def get_all_results(
        cls,
        enrollment_id=None,
        student_id=None,
        course_id=None,
        semester_id=None,
        exam_type=None,
    ):
        """Retrieve results with optional filters."""

        enrollment_id = cls._validate_optional_id(
            enrollment_id, "enrollment_id"
        )
        student_id = cls._validate_optional_id(
            student_id, "student_id"
        )
        course_id = cls._validate_optional_id(
            course_id, "course_id"
        )
        semester_id = cls._validate_optional_id(
            semester_id, "semester_id"
        )

        if exam_type is not None:
            exam_type = cls._validate_exam_type(exam_type)

        return ResultRepository.find_all(
            enrollment_id=enrollment_id,
            student_id=student_id,
            course_id=course_id,
            semester_id=semester_id,
            exam_type=exam_type,
        )

    @classmethod
    def get_result_by_id(cls, result_id):
        """Retrieve a result by its ID."""

        result_id = cls._validate_id(result_id, "result_id")

        result = ResultRepository.find_by_id(result_id)

        if result is None:
            raise NotFoundError("Result not found.")

        return result

    @classmethod
    def get_results_by_enrollment(cls, enrollment_id):
        """Retrieve all results for an enrollment."""

        enrollment_id = cls._validate_enrollment(enrollment_id)

        return ResultRepository.find_by_enrollment(enrollment_id)

    @classmethod
    def create_result(
        cls,
        enrollment_id,
        exam_type,
        marks,
        max_marks,
    ):
        """Create a new examination result."""

        enrollment_id = cls._validate_enrollment(enrollment_id)
        exam_type = cls._validate_exam_type(exam_type)

        marks, max_marks = cls._validate_marks(
            marks,
            max_marks,
        )

        result_id = ResultRepository.create(
            enrollment_id=enrollment_id,
            exam_type=exam_type,
            marks=marks,
            max_marks=max_marks,
        )

        return cls.get_result_by_id(result_id)

    @classmethod
    def update_result(
        cls,
        result_id,
        enrollment_id,
        exam_type,
        marks,
        max_marks,
    ):
        """Update an existing examination result."""

        result_id = cls._validate_id(result_id, "result_id")

        # Verify that the result exists before updating.
        cls.get_result_by_id(result_id)

        enrollment_id = cls._validate_enrollment(enrollment_id)
        exam_type = cls._validate_exam_type(exam_type)

        marks, max_marks = cls._validate_marks(
            marks,
            max_marks,
        )

        ResultRepository.update(
            result_id=result_id,
            enrollment_id=enrollment_id,
            exam_type=exam_type,
            marks=marks,
            max_marks=max_marks,
        )

        return cls.get_result_by_id(result_id)


    @classmethod
    def delete_result(cls, result_id):
        """Delete an existing examination result."""

        result_id = cls._validate_id(result_id, "result_id")

        # Verify existence before deletion.
        cls.get_result_by_id(result_id)

        deleted = ResultRepository.delete(result_id)

        if deleted == 0:
            raise NotFoundError("Result not found.")

        return True
