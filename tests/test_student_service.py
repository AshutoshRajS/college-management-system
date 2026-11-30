import pytest

from app.services.student_service import StudentService
from app.exceptions import ValidationError


def test_invalid_age():
    with pytest.raises(ValidationError):
        StudentService.add_student(
            name="Test Student",
            city="Delhi",
            email="test@example.com",
            age=16
        )


def test_empty_name():
    with pytest.raises(ValidationError):
        StudentService.add_student(
            name="",
            city="Delhi",
            email="test@example.com",
            age=22
        )


def test_invalid_email():
    with pytest.raises(ValidationError):
        StudentService.add_student(
            name="Test Student",
            city="Delhi",
            email="invalid-email",
            age=22
        )


def test_empty_city():
    with pytest.raises(ValidationError):
        StudentService.add_student(
            name="Test Student",
            city="",
            email="test@example.com",
            age=22
        )