
import re

from app.repositories.course_repository import CourseRepository
from app.repositories.department_repository import DepartmentRepository
from app.exceptions import ValidationError, NotFoundError


class CourseService:
    """Business logic and validation for course management."""

    @staticmethod
    def validate_department(department_id):
        """Validate department ID and existence."""

        if type(department_id) is not int or department_id < 1:
            raise ValidationError("Invalid department ID.")

        if not DepartmentRepository.exists(department_id):
            raise ValidationError("Department does not exist.")

    @classmethod
    def validate_course(cls, code, name, credits, department_id):
        """Validate course information."""

        if not isinstance(code, str) or not code.strip():
            raise ValidationError("Course code is required.")

        if len(code.strip()) > 15:
            raise ValidationError("Course code is too long.")

        if not re.fullmatch(r"[A-Za-z0-9_-]+", code.strip()):
            raise ValidationError(
                "Course code contains invalid characters."
            )

        if not isinstance(name, str) or not name.strip():
            raise ValidationError("Course name is required.")

        if len(name.strip()) > 100:
            raise ValidationError("Course name is too long.")

        if type(credits) is not int or not 1 <= credits <= 6:
            raise ValidationError(
                "Credits must be an integer between 1 and 6."
            )

        cls.validate_department(department_id)

    @classmethod
    def get_all_courses(cls, department_id=None):
        """Retrieve all courses or filter by department."""

        if department_id is not None:
            cls.validate_department(department_id)

            return CourseRepository.find_by_department(
                department_id
            )

        return CourseRepository.find_all()

    @staticmethod
    def get_course(course_id):
        """Retrieve a course or raise a not-found error."""

        course = CourseRepository.find_by_id(course_id)

        if course is None:
            raise NotFoundError("Course not found.")

        return course

    @classmethod
    def add_course(cls, code, name, credits, department_id):
        """Validate and create a course."""

        cls.validate_course(
            code,
            name,
            credits,
            department_id
        )

        return CourseRepository.create(
            code.strip().upper(),
            name.strip(),
            credits,
            department_id
        )

    @classmethod
    def update_course(
        cls,
        course_id,
        code,
        name,
        credits,
        department_id
    ):
        """Validate and update an existing course."""

        cls.get_course(course_id)

        cls.validate_course(
            code,
            name,
            credits,
            department_id
        )

        CourseRepository.update(
            course_id,
            code.strip().upper(),
            name.strip(),
            credits,
            department_id
        )

        return cls.get_course(course_id)

    @staticmethod
    def delete_course(course_id):
        """Delete an existing course."""

        deleted = CourseRepository.delete(course_id)

        if deleted == 0:
            raise NotFoundError("Course not found.")

        return deleted
