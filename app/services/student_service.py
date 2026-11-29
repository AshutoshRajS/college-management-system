import re

from app.repositories.student_repository import StudentRepository
from app.repositories.department_repository import DepartmentRepository
from app.exceptions import ValidationError, NotFoundError


class StudentService:

    @staticmethod
    def validate_student(
        name,
        city,
        email,
        age,
        department_id
    ):
        if not isinstance(name, str) or not name.strip():
            raise ValidationError("Name is required.")

        if len(name.strip()) > 50:
            raise ValidationError("Name is too long.")

        if not isinstance(city, str) or not city.strip():
            raise ValidationError("City is required.")

        if len(city.strip()) > 50:
            raise ValidationError("City is too long.")

        if (
            not isinstance(email, str)
            or len(email.strip()) > 100
            or not re.fullmatch(
                r"[^@\s]+@[^@\s]+\.[^@\s]+",
                email.strip()
            )
        ):
            raise ValidationError("Invalid email address.")

        if type(age) is not int or age < 18:
            raise ValidationError(
                "Age must be an integer of at least 18."
            )

        if department_id is not None:
            if type(department_id) is not int or department_id < 1:
                raise ValidationError("Invalid department ID.")

            department = DepartmentRepository.find_by_id(
                department_id
            )

            if department is None:
                raise ValidationError(
                    "Department does not exist."
                )

    @staticmethod
    def get_all_students():
        return StudentRepository.find_all()

    @staticmethod
    def get_student(student_id):
        student = StudentRepository.find_by_id(student_id)

        if student is None:
            raise NotFoundError("Student not found.")

        return student

    @classmethod
    def add_student(
        cls,
        name,
        city,
        email,
        age,
        department_id=None
    ):
        cls.validate_student(
            name,
            city,
            email,
            age,
            department_id
        )

        return StudentRepository.create(
            name.strip(),
            city.strip(),
            email.strip().lower(),
            age,
            department_id
        )

    @classmethod
    def update_student(
        cls,
        student_id,
        name,
        city,
        email,
        age,
        department_id=None
    ):
        cls.get_student(student_id)

        cls.validate_student(
            name,
            city,
            email,
            age,
            department_id
        )

        StudentRepository.update(
            student_id,
            name.strip(),
            city.strip(),
            email.strip().lower(),
            age,
            department_id
        )

        return cls.get_student(student_id)

    @staticmethod
    def delete_student(student_id):
        deleted = StudentRepository.delete(student_id)

        if deleted == 0:
            raise NotFoundError("Student not found.")

        return deleted

    @classmethod
    def verify_student(cls, student_id):
        cls.get_student(student_id)

        StudentRepository.verify(student_id)

        return cls.get_student(student_id)

    @staticmethod
    def search_students(keyword):
        if not isinstance(keyword, str):
            raise ValidationError("Invalid search keyword.")

        return StudentRepository.search(keyword.strip())