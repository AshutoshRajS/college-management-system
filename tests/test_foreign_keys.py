from uuid import uuid4

import pytest

from app import create_app
from app.database import get_cursor

from app.repositories.student_repository import (
    StudentRepository
)

from app.repositories.department_repository import (
    DepartmentRepository
)


@pytest.fixture
def client():

    app = create_app({"TESTING": True})

    with app.test_client() as client:
        yield client


@pytest.fixture
def department():

    token = uuid4().hex[:8]

    department_id = DepartmentRepository.create(
        f"Foreign Key Test {token}",
        f"F{token}".upper()
    )

    try:

        yield department_id

    finally:

        DepartmentRepository.delete(department_id)


def test_department_delete_sets_student_fk_null(
    client,
    department
):

    student_id = StudentRepository.create(
        name="Foreign Key Student",
        city="Patna",
        email=f"{uuid4().hex[:12]}@test.com",
        age=22,
        department_id=department
    )

    try:

        response = client.delete(
            f"/api/v1/departments/{department}"
        )

        assert response.status_code == 200

        student = StudentRepository.find_by_id(
            student_id
        )

        assert student is not None
        assert student["department_id"] is None

    finally:

        StudentRepository.delete(student_id)


def test_department_delete_restricted_by_course(
    client,
    department
):

    token = uuid4().hex[:8]
    course_id = None

    try:

        with get_cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO courses
                    (name, code, credits, department_id)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    f"Test Course {token}",
                    f"C{token}".upper(),
                    3,
                    department
                )
            )

            course_id = cursor.lastrowid

        response = client.delete(
            f"/api/v1/departments/{department}"
        )

        assert response.status_code == 409

        assert (
            response.get_json()["error"]["code"]
            == "CONFLICT"
        )

        assert DepartmentRepository.exists(
            department
        )

    finally:

        if course_id is not None:

            with get_cursor() as cursor:

                cursor.execute(
                    "DELETE FROM courses WHERE id = %s",
                    (course_id,)
                )