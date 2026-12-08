from uuid import uuid4

import pytest

from app.repositories.student_repository import StudentRepository


@pytest.fixture
def student_id():
    email = f"test-{uuid4().hex}@example.com"

    created_id = StudentRepository.create(
        name="Integration Test",
        city="Bhubaneswar",
        email=email,
        age=23
    )

    yield created_id

    StudentRepository.delete(created_id)


def test_create_and_read_student(student_id):
    student = StudentRepository.find_by_id(student_id)

    assert student is not None
    assert student["name"] == "Integration Test"
    assert student["age"] == 23


def test_update_student(student_id):
    student = StudentRepository.find_by_id(student_id)

    StudentRepository.update(
        student_id=student_id,
        name="Updated Student",
        city="Delhi",
        email=student["email"],
        age=24
    )

    updated = StudentRepository.find_by_id(student_id)

    assert updated["name"] == "Updated Student"
    assert updated["city"] == "Delhi"
    assert updated["age"] == 24


def test_verify_student(student_id):
    StudentRepository.verify(student_id)

    student = StudentRepository.find_by_id(student_id)

    assert student["verified"] == 1


def test_delete_student(student_id):
    StudentRepository.delete(student_id)

    assert StudentRepository.find_by_id(student_id) is None