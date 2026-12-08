
from datetime import date
from uuid import uuid4

import pytest

from app.database import get_cursor
from app.exceptions import ConflictError


@pytest.fixture
def semester_payload():
    return {
        "name": f"Test-{uuid4().hex[:10]}",
        "start_date": date(2027, 1, 1),
        "end_date": date(2027, 6, 30)
    }


def insert_semester(payload):
    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO semesters (
                name,
                start_date,
                end_date
            )
            VALUES (%s, %s, %s)
            """,
            (
                payload["name"],
                payload["start_date"],
                payload["end_date"]
            )
        )

        return cursor.lastrowid


def delete_semester(semester_id):
    with get_cursor() as cursor:
        cursor.execute(
            "DELETE FROM semesters WHERE id = %s",
            (semester_id,)
        )


@pytest.fixture
def created_semester(semester_payload):
    semester_id = insert_semester(semester_payload)

    try:
        yield semester_id
    finally:
        delete_semester(semester_id)


@pytest.fixture
def semester_columns():
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                COLUMN_NAME AS column_name,
                DATA_TYPE AS data_type,
                IS_NULLABLE AS is_nullable,
                COLUMN_KEY AS column_key,
                EXTRA AS extra,
                CHARACTER_MAXIMUM_LENGTH AS max_length
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'semesters'
            """
        )

        return {
            row["column_name"]: row
            for row in cursor.fetchall()
        }


def test_semesters_table_exists():
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT TABLE_NAME
            FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'semesters'
            """
        )

        assert cursor.fetchone() is not None


def test_required_semester_columns(semester_columns):
    required_columns = {
        "id",
        "name",
        "start_date",
        "end_date"
    }

    assert required_columns.issubset(
        semester_columns.keys()
    )


def test_semester_primary_key(semester_columns):
    column = semester_columns["id"]

    assert column["column_key"] == "PRI"
    assert column["data_type"] == "int"


def test_semester_auto_increment(semester_columns):
    assert (
        "auto_increment"
        in semester_columns["id"]["extra"]
    )


def test_semester_name_type(semester_columns):
    column = semester_columns["name"]

    assert column["data_type"] == "varchar"
    assert column["max_length"] > 0


@pytest.mark.parametrize(
    "column_name",
    ["start_date", "end_date"]
)
def test_semester_date_column_types(
    semester_columns,
    column_name
):
    assert (
        semester_columns[column_name]["data_type"]
        == "date"
    )


@pytest.mark.parametrize(
    "column_name",
    ["name", "start_date", "end_date"]
)
def test_required_columns_not_nullable(
    semester_columns,
    column_name
):
    assert (
        semester_columns[column_name]["is_nullable"]
        == "NO"
    )


def test_valid_semester_insertion(
    created_semester,
    semester_payload
):
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT *
            FROM semesters
            WHERE id = %s
            """,
            (created_semester,)
        )

        semester = cursor.fetchone()

    assert semester is not None
    assert semester["name"] == semester_payload["name"]
    assert semester["start_date"] == semester_payload["start_date"]
    assert semester["end_date"] == semester_payload["end_date"]


def test_duplicate_semester_name(
    created_semester,
    semester_payload
):
    duplicate_id = None

    try:
        with pytest.raises(ConflictError):
            duplicate_id = insert_semester(
                semester_payload
            )
    finally:
        if duplicate_id is not None:
            delete_semester(duplicate_id)


def test_invalid_semester_date_range(semester_payload):
    semester_payload["start_date"] = date(2027, 6, 30)
    semester_payload["end_date"] = date(2027, 1, 1)

    semester_id = None

    try:
        with pytest.raises(ConflictError):
            semester_id = insert_semester(
                semester_payload
            )
    finally:
        if semester_id is not None:
            delete_semester(semester_id)


@pytest.mark.parametrize(
    "field",
    ["name", "start_date", "end_date"]
)
def test_null_required_semester_fields(
    semester_payload,
    field
):
    semester_payload[field] = None
    semester_id = None

    try:
        with pytest.raises(ConflictError):
            semester_id = insert_semester(
                semester_payload
            )
    finally:
        if semester_id is not None:
            delete_semester(semester_id)


def test_enrollment_semester_foreign_key():
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                REFERENCED_TABLE_NAME AS referenced_table,
                REFERENCED_COLUMN_NAME AS referenced_column
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'enrollments'
              AND COLUMN_NAME = 'semester_id'
              AND REFERENCED_TABLE_NAME = 'semesters'
            """
        )

        foreign_key = cursor.fetchone()

    assert foreign_key is not None
    assert foreign_key["referenced_table"] == "semesters"
    assert foreign_key["referenced_column"] == "id"


def test_semester_delete_restriction():
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                rc.DELETE_RULE AS delete_rule
            FROM INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS rc
            INNER JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
                ON rc.CONSTRAINT_SCHEMA = kcu.CONSTRAINT_SCHEMA
                AND rc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
                AND rc.TABLE_NAME = kcu.TABLE_NAME
            WHERE rc.CONSTRAINT_SCHEMA = DATABASE()
              AND rc.TABLE_NAME = 'enrollments'
              AND kcu.COLUMN_NAME = 'semester_id'
              AND kcu.REFERENCED_TABLE_NAME = 'semesters'
            """
        )

        constraint = cursor.fetchone()

    assert constraint is not None
    assert constraint["delete_rule"] in (
        "RESTRICT",
        "NO ACTION"
    )


def test_semester_update_cascade():
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                rc.UPDATE_RULE AS update_rule
            FROM INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS rc
            INNER JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
                ON rc.CONSTRAINT_SCHEMA = kcu.CONSTRAINT_SCHEMA
                AND rc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
                AND rc.TABLE_NAME = kcu.TABLE_NAME
            WHERE rc.CONSTRAINT_SCHEMA = DATABASE()
              AND rc.TABLE_NAME = 'enrollments'
              AND kcu.COLUMN_NAME = 'semester_id'
              AND kcu.REFERENCED_TABLE_NAME = 'semesters'
            """
        )

        constraint = cursor.fetchone()

    assert constraint is not None
    assert constraint["update_rule"] == "CASCADE"
