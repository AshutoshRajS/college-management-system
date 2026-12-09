
from datetime import date
from uuid import uuid4

import pytest

from app.database import get_cursor
from app.exceptions import ConflictError

from app.repositories.department_repository import DepartmentRepository
from app.repositories.student_repository import StudentRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.semester_repository import SemesterRepository


# ==========================================
# Helper functions
# ==========================================


def insert_enrollment(payload):
    with get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO enrollments (
                student_id,
                course_id,
                semester_id
            )
            VALUES (%s, %s, %s)
            """,
            (
                payload["student_id"],
                payload["course_id"],
                payload["semester_id"]
            )
        )

        return cursor.lastrowid


def delete_enrollment(enrollment_id):
    with get_cursor() as cursor:
        cursor.execute(
            """
            DELETE FROM enrollments
            WHERE id = %s
            """,
            (enrollment_id,)
        )


# ==========================================
# Fixtures
# ==========================================


@pytest.fixture
def department_id():
    code = f"T{uuid4().hex[:8].upper()}"

    department_id = DepartmentRepository.create(
        name=f"Test Department {code}",
        code=code
    )

    try:
        yield department_id
    finally:
        DepartmentRepository.delete(department_id)


@pytest.fixture
def student_id(department_id):
    student_id = StudentRepository.create(
        name="Test Enrollment Student",
        city="Patna",
        email=f"{uuid4().hex}@example.com",
        age=22,
        department_id=department_id
    )

    try:
        yield student_id
    finally:
        StudentRepository.delete(student_id)


@pytest.fixture
def course_id(department_id):
    course_id = CourseRepository.create(
        code=f"T{uuid4().hex[:10].upper()}",
        name="Test Enrollment Course",
        credits=3,
        department_id=department_id
    )

    try:
        yield course_id
    finally:
        CourseRepository.delete(course_id)


@pytest.fixture
def semester_id():
    semester_id = SemesterRepository.create(
        name=f"Test-{uuid4().hex[:10]}",
        start_date=date(2027, 1, 1),
        end_date=date(2027, 6, 30)
    )

    try:
        yield semester_id
    finally:
        SemesterRepository.delete(semester_id)


@pytest.fixture
def enrollment_payload(
    student_id,
    course_id,
    semester_id
):
    return {
        "student_id": student_id,
        "course_id": course_id,
        "semester_id": semester_id
    }


@pytest.fixture
def created_enrollment(enrollment_payload):
    enrollment_id = insert_enrollment(
        enrollment_payload
    )

    try:
        yield enrollment_id
    finally:
        delete_enrollment(enrollment_id)


@pytest.fixture
def enrollment_columns():
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                COLUMN_NAME AS column_name,
                DATA_TYPE AS data_type,
                IS_NULLABLE AS is_nullable,
                COLUMN_KEY AS column_key,
                EXTRA AS extra
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'enrollments'
            """
        )

        return {
            row["column_name"]: row
            for row in cursor.fetchall()
        }


# ==========================================
# Table structure
# ==========================================


def test_enrollments_table_exists():
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT TABLE_NAME
            FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'enrollments'
            """
        )

        assert cursor.fetchone() is not None


def test_required_enrollment_columns(
    enrollment_columns
):
    required = {
        "id",
        "student_id",
        "course_id",
        "semester_id",
        "enrolled_at"
    }

    assert required.issubset(
        enrollment_columns.keys()
    )


def test_enrollment_primary_key(enrollment_columns):
    column = enrollment_columns["id"]

    assert column["column_key"] == "PRI"
    assert column["data_type"] == "int"


def test_enrollment_auto_increment(
    enrollment_columns
):
    assert "auto_increment" in (
        enrollment_columns["id"]["extra"]
    )


@pytest.mark.parametrize(
    "column_name",
    ["student_id", "course_id", "semester_id"]
)
def test_foreign_key_column_types(
    enrollment_columns,
    column_name
):
    assert (
        enrollment_columns[column_name]["data_type"]
        == "int"
    )


@pytest.mark.parametrize(
    "column_name",
    ["student_id", "course_id", "semester_id"]
)
def test_foreign_key_columns_not_nullable(
    enrollment_columns,
    column_name
):
    assert (
        enrollment_columns[column_name]["is_nullable"]
        == "NO"
    )


def test_enrolled_at_column_type(enrollment_columns):
    assert (
        enrollment_columns["enrolled_at"]["data_type"]
        == "datetime"
    )


# ==========================================
# Composite uniqueness
# ==========================================


def test_composite_unique_constraint():
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                INDEX_NAME AS index_name,
                COLUMN_NAME AS column_name,
                SEQ_IN_INDEX AS sequence_number
            FROM INFORMATION_SCHEMA.STATISTICS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'enrollments'
              AND NON_UNIQUE = 0
            ORDER BY INDEX_NAME, SEQ_IN_INDEX
            """
        )

        indexes = {}

        for row in cursor.fetchall():
            indexes.setdefault(
                row["index_name"], []
            ).append(row["column_name"])

    expected = {
        "student_id",
        "course_id",
        "semester_id"
    }

    assert any(
        len(columns) == 3
        and set(columns) == expected
        for columns in indexes.values()
    )


# ==========================================
# Foreign key definitions
# ==========================================


@pytest.mark.parametrize(
    "column_name, referenced_table",
    [
        ("student_id", "students"),
        ("course_id", "courses"),
        ("semester_id", "semesters")
    ]
)
def test_enrollment_foreign_keys(
    column_name,
    referenced_table
):
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                REFERENCED_TABLE_NAME AS referenced_table,
                REFERENCED_COLUMN_NAME AS referenced_column
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'enrollments'
              AND COLUMN_NAME = %s
              AND REFERENCED_TABLE_NAME IS NOT NULL
            """,
            (column_name,)
        )

        foreign_key = cursor.fetchone()

    assert foreign_key is not None

    assert (
        foreign_key["referenced_table"]
        == referenced_table
    )

    assert foreign_key["referenced_column"] == "id"


@pytest.mark.parametrize(
    "column_name",
    ["student_id", "course_id", "semester_id"]
)
def test_foreign_key_referential_actions(column_name):
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                rc.DELETE_RULE AS delete_rule,
                rc.UPDATE_RULE AS update_rule
            FROM INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS rc
            JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu
              ON rc.CONSTRAINT_SCHEMA = kcu.CONSTRAINT_SCHEMA
             AND rc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
             AND rc.TABLE_NAME = kcu.TABLE_NAME
            WHERE rc.CONSTRAINT_SCHEMA = DATABASE()
              AND rc.TABLE_NAME = 'enrollments'
              AND kcu.COLUMN_NAME = %s
            """,
            (column_name,)
        )

        constraint = cursor.fetchone()

    assert constraint is not None

    assert constraint["delete_rule"] in (
        "RESTRICT",
        "NO ACTION"
    )

    assert constraint["update_rule"] == "CASCADE"


# ==========================================
# Data integrity
# ==========================================


def test_valid_enrollment_insertion(
    created_enrollment,
    enrollment_payload
):
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT *
            FROM enrollments
            WHERE id = %s
            """,
            (created_enrollment,)
        )

        enrollment = cursor.fetchone()

    assert enrollment is not None
    assert enrollment["id"] == created_enrollment

    for field, value in enrollment_payload.items():
        assert enrollment[field] == value


def test_enrollment_timestamp_generated(
    created_enrollment
):
    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT enrolled_at
            FROM enrollments
            WHERE id = %s
            """,
            (created_enrollment,)
        )

        enrollment = cursor.fetchone()

    assert enrollment["enrolled_at"] is not None


def test_duplicate_enrollment(
    created_enrollment,
    enrollment_payload
):
    duplicate_id = None

    try:
        with pytest.raises(ConflictError):
            duplicate_id = insert_enrollment(
                enrollment_payload
            )

    finally:
        if duplicate_id is not None:
            delete_enrollment(duplicate_id)


@pytest.mark.parametrize(
    "field",
    ["student_id", "course_id", "semester_id"]
)
def test_invalid_foreign_key(
    enrollment_payload,
    field
):
    enrollment_payload[field] = -1

    enrollment_id = None

    try:
        with pytest.raises(ConflictError):
            enrollment_id = insert_enrollment(
                enrollment_payload
            )

    finally:
        if enrollment_id is not None:
            delete_enrollment(enrollment_id)


@pytest.mark.parametrize(
    "field",
    ["student_id", "course_id", "semester_id"]
)
def test_null_foreign_key(
    enrollment_payload,
    field
):
    enrollment_payload[field] = None

    enrollment_id = None

    try:
        with pytest.raises(ConflictError):
            enrollment_id = insert_enrollment(
                enrollment_payload
            )

    finally:
        if enrollment_id is not None:
            delete_enrollment(enrollment_id)


# ==========================================
# Parent deletion restrictions
# ==========================================


@pytest.mark.parametrize(
    "table, field",
    [
        ("students", "student_id"),
        ("courses", "course_id"),
        ("semesters", "semester_id")
    ]
)
def test_referenced_parent_deletion_restricted(
    created_enrollment,
    enrollment_payload,
    table,
    field
):
    # Table names are fixed by the test parameters.
    parent_id = enrollment_payload[field]

    with pytest.raises(ConflictError):
        with get_cursor() as cursor:
            cursor.execute(
                f"DELETE FROM {table} WHERE id = %s",
                (parent_id,)
            )

    with get_cursor() as cursor:
        cursor.execute(
            """
            SELECT id
            FROM enrollments
            WHERE id = %s
            """,
            (created_enrollment,)
        )

        assert cursor.fetchone() is not None
