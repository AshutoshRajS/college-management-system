from uuid import uuid4

import pytest

from app.database import get_cursor
from app.exceptions import ConflictError

from app.repositories.department_repository import (
    DepartmentRepository
)


def test_successful_transaction_commit():

    token = uuid4().hex[:8]
    code = f"C{token}".upper()
    department_id = None

    try:

        with get_cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO departments (name, code)
                VALUES (%s, %s)
                """,
                (f"Commit Test {token}", code)
            )

            department_id = cursor.lastrowid

        department = DepartmentRepository.get_by_id(
            department_id
        )

        assert department is not None
        assert department["code"] == code

    finally:

        if department_id is not None:
            DepartmentRepository.delete(department_id)


def test_transaction_rollback_on_conflict():

    token = uuid4().hex[:8]
    code = f"R{token}".upper()

    try:

        with pytest.raises(ConflictError):

            with get_cursor() as cursor:

                cursor.execute(
                    """
                    INSERT INTO departments (name, code)
                    VALUES (%s, %s)
                    """,
                    (f"Rollback A {token}", code)
                )

                cursor.execute(
                    """
                    INSERT INTO departments (name, code)
                    VALUES (%s, %s)
                    """,
                    (f"Rollback B {token}", code)
                )

        department = DepartmentRepository.find_by_code(
            code
        )

        assert department is None

    finally:

        with get_cursor() as cursor:

            cursor.execute(
                "DELETE FROM departments WHERE code = %s",
                (code,)
            )


def test_transaction_rollback_on_python_exception():

    token = uuid4().hex[:8]
    code = f"P{token}".upper()

    try:

        with pytest.raises(RuntimeError):

            with get_cursor() as cursor:

                cursor.execute(
                    """
                    INSERT INTO departments (name, code)
                    VALUES (%s, %s)
                    """,
                    (f"Python Error {token}", code)
                )

                raise RuntimeError(
                    "Simulated application failure"
                )

        department = DepartmentRepository.find_by_code(
            code
        )

        assert department is None

    finally:

        with get_cursor() as cursor:

            cursor.execute(
                "DELETE FROM departments WHERE code = %s",
                (code,)
            )