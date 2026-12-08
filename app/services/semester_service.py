
import re
from datetime import date

from app.repositories.semester_repository import SemesterRepository
from app.exceptions import ValidationError, NotFoundError


class SemesterService:
    """Business logic for semester management."""

    MAX_NAME_LENGTH = 50

    @classmethod
    def validate_name(cls, name):
        """Validate and normalize the semester name."""

        if not isinstance(name, str) or not name.strip():
            raise ValidationError(
                "Semester name is required."
            )

        name = name.strip()

        if len(name) > cls.MAX_NAME_LENGTH:
            raise ValidationError(
                f"Semester name must not exceed "
                f"{cls.MAX_NAME_LENGTH} characters."
            )

        return name

    @staticmethod
    def parse_date(value, field_name):
        """Convert a YYYY-MM-DD string into a date object."""

        if not isinstance(value, str):
            raise ValidationError(
                f"{field_name} must be a date string "
                "in YYYY-MM-DD format."
            )

        if not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}",
            value
        ):
            raise ValidationError(
                f"{field_name} must be in "
                "YYYY-MM-DD format."
            )

        try:
            parsed_date = date.fromisoformat(value)

        except ValueError as error:
            raise ValidationError(
                f"{field_name} is not a valid date."
            ) from error

        # MySQL DATE supported range starts at year 1000.
        if parsed_date.year < 1000:
            raise ValidationError(
                f"{field_name} is outside the "
                "supported date range."
            )

        return parsed_date

    @classmethod
    def validate_semester(
        cls,
        name,
        start_date,
        end_date
    ):
        """Validate and normalize semester information."""

        name = cls.validate_name(name)

        start_date = cls.parse_date(
            start_date,
            "Start date"
        )

        end_date = cls.parse_date(
            end_date,
            "End date"
        )

        if end_date <= start_date:
            raise ValidationError(
                "End date must be after start date."
            )

        return {
            "name": name,
            "start_date": start_date,
            "end_date": end_date
        }

    @staticmethod
    def get_all_semesters():
        """Retrieve all semesters."""

        return SemesterRepository.find_all()

    @staticmethod
    def get_semester(semester_id):
        """Retrieve a semester or raise NotFoundError."""

        semester = SemesterRepository.find_by_id(
            semester_id
        )

        if semester is None:
            raise NotFoundError(
                "Semester not found."
            )

        return semester

    @classmethod
    def add_semester(
        cls,
        name,
        start_date,
        end_date
    ):
        """Validate and create a semester."""

        payload = cls.validate_semester(
            name,
            start_date,
            end_date
        )

        return SemesterRepository.create(**payload)

    @classmethod
    def update_semester(
        cls,
        semester_id,
        name,
        start_date,
        end_date
    ):
        """Validate and update an existing semester."""

        cls.get_semester(semester_id)

        payload = cls.validate_semester(
            name,
            start_date,
            end_date
        )

        SemesterRepository.update(
            semester_id=semester_id,
            **payload
        )

        return cls.get_semester(semester_id)

    @staticmethod
    def delete_semester(semester_id):
        """Delete an existing semester."""

        affected_rows = SemesterRepository.delete(
            semester_id
        )

        if affected_rows == 0:
            raise NotFoundError(
                "Semester not found."
            )

        return affected_rows
