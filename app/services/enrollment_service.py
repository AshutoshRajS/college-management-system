
from app.repositories.enrollment_repository import (
    EnrollmentRepository
)
from app.repositories.student_repository import (
    StudentRepository
)
from app.repositories.course_repository import (
    CourseRepository
)
from app.repositories.semester_repository import (
    SemesterRepository
)

from app.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError
)


class EnrollmentService:
    """Business logic for enrollment management."""

    @staticmethod
    def validate_id(value, field_name):
        """Validate that an ID is a positive integer."""

        if type(value) is not int or value < 1:
            raise ValidationError(
                f"{field_name} must be a positive integer."
            )

    @classmethod
    def validate_student(cls, student_id):
        cls.validate_id(student_id, "Student ID")

        if not StudentRepository.find_by_id(student_id):
            raise ValidationError("Student does not exist.")

    @classmethod
    def validate_course(cls, course_id):
        cls.validate_id(course_id, "Course ID")

        if not CourseRepository.exists(course_id):
            raise ValidationError("Course does not exist.")

    @classmethod
    def validate_semester(cls, semester_id):
        cls.validate_id(semester_id, "Semester ID")

        if not SemesterRepository.exists(semester_id):
            raise ValidationError("Semester does not exist.")

    @classmethod
    def validate_enrollment(
        cls,
        student_id,
        course_id,
        semester_id
    ):
        """Validate all three enrollment references."""

        cls.validate_student(student_id)
        cls.validate_course(course_id)
        cls.validate_semester(semester_id)

        return {
            "student_id": student_id,
            "course_id": course_id,
            "semester_id": semester_id
        }

    @classmethod
    def validate_filters(
        cls,
        student_id=None,
        course_id=None,
        semester_id=None
    ):
        """Validate optional enrollment filters."""

        if student_id is not None:
            cls.validate_student(student_id)

        if course_id is not None:
            cls.validate_course(course_id)

        if semester_id is not None:
            cls.validate_semester(semester_id)

        return {
            "student_id": student_id,
            "course_id": course_id,
            "semester_id": semester_id
        }

    @classmethod
    def get_all_enrollments(
        cls,
        student_id=None,
        course_id=None,
        semester_id=None
    ):
        filters = cls.validate_filters(
            student_id=student_id,
            course_id=course_id,
            semester_id=semester_id
        )

        return EnrollmentRepository.find_all(**filters)

    @staticmethod
    def get_enrollment(enrollment_id):
        EnrollmentService.validate_id(
            enrollment_id,
            "Enrollment ID"
        )

        enrollment = EnrollmentRepository.find_by_id(
            enrollment_id
        )

        if enrollment is None:
            raise NotFoundError("Enrollment not found.")

        return enrollment

    @classmethod
    def add_enrollment(
        cls,
        student_id,
        course_id,
        semester_id
    ):
        payload = cls.validate_enrollment(
            student_id,
            course_id,
            semester_id
        )

        existing = EnrollmentRepository.find_by_combination(
            **payload
        )

        if existing is not None:
            raise ConflictError(
                "Student is already enrolled in this course for this semester."
            )

        return EnrollmentRepository.create(**payload)

    @classmethod
    def update_enrollment(
        cls,
        enrollment_id,
        student_id,
        course_id,
        semester_id
    ):
        existing = cls.get_enrollment(enrollment_id)

        payload = cls.validate_enrollment(
            student_id,
            course_id,
            semester_id
        )

        current_payload = {
            "student_id": existing["student_id"],
            "course_id": existing["course_id"],
            "semester_id": existing["semester_id"]
        }

        # An unchanged update does not alter the enrollment's meaning.
        if payload == current_payload:
            return existing

        # Academic records must remain associated with the original
        # student, course and semester.
        if EnrollmentRepository.has_academic_records(
            enrollment_id
        ):
            raise ConflictError(
                "Enrollment cannot be changed after attendance or results have been recorded."
            )

        duplicate = EnrollmentRepository.find_by_combination(
            **payload
        )

        if (
            duplicate is not None
            and duplicate["id"] != enrollment_id
        ):
            raise ConflictError(
                "The student is already enrolled in this course for this semester."
            )

        EnrollmentRepository.update(
            enrollment_id=enrollment_id,
            **payload
        )

        return cls.get_enrollment(enrollment_id)

    @classmethod
    def delete_enrollment(cls, enrollment_id):
        cls.get_enrollment(enrollment_id)

        deleted = EnrollmentRepository.delete(
            enrollment_id
        )

        if deleted == 0:
            raise NotFoundError("Enrollment not found.")

        return deleted
