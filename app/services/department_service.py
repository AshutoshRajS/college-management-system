import re

from app.repositories.department_repository import (
    DepartmentRepository
)

from app.exceptions import (
    ValidationError,
    NotFoundError
)


class DepartmentService:

    @staticmethod
    def validate_department(name, code):

        if not isinstance(name, str) or not name.strip():
            raise ValidationError(
                "Department name is required."
            )

        if len(name.strip()) > 50:
            raise ValidationError(
                "Department name is too long."
            )

        if not isinstance(code, str) or not code.strip():
            raise ValidationError(
                "Department code is required."
            )

        if len(code.strip()) > 10:
            raise ValidationError(
                "Department code is too long."
            )

        if not re.fullmatch(
            r"[A-Za-z0-9_-]+",
            code.strip()
        ):
            raise ValidationError(
                "Department code contains invalid characters."
            )

    @staticmethod
    def get_all_departments():

        return DepartmentRepository.get_all()

    @staticmethod
    def get_department(department_id):

        department = DepartmentRepository.get_by_id(
            department_id
        )

        if department is None:
            raise NotFoundError(
                "Department not found."
            )

        return department

    @classmethod
    def add_department(cls, name, code):

        cls.validate_department(name, code)

        return DepartmentRepository.create(
            name.strip(),
            code.strip().upper()
        )

    @classmethod
    def update_department(
        cls,
        department_id,
        name,
        code
    ):

        cls.get_department(department_id)

        cls.validate_department(name, code)

        DepartmentRepository.update(
            department_id,
            name.strip(),
            code.strip().upper()
        )

        return cls.get_department(department_id)

    @staticmethod
    def delete_department(department_id):

        deleted = DepartmentRepository.delete(
            department_id
        )

        if deleted == 0:
            raise NotFoundError(
                "Department not found."
            )

        return deleted