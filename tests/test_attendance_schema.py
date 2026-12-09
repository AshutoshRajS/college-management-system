
import pytest
import pymysql

from app.database import get_connection


@pytest.fixture(scope="module")
def db_cursor():
    connection = get_connection()
    cursor = connection.cursor(pymysql.cursors.Cursor)

    yield cursor

    cursor.close()
    connection.close()


def test_attendance_table_exists(db_cursor):
    db_cursor.execute("""
        SELECT COUNT(*)
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'attendance'
    """)

    assert db_cursor.fetchone()[0] == 1


def test_attendance_columns(db_cursor):
    db_cursor.execute("""
        SELECT COLUMN_NAME
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'attendance'
        ORDER BY ORDINAL_POSITION
    """)

    columns = [row[0] for row in db_cursor.fetchall()]

    assert columns == [
        "id",
        "enrollment_id",
        "attendance_date",
        "status",
        "created_at",
    ]


def test_attendance_id_is_primary_key_and_auto_increment(db_cursor):
    db_cursor.execute("""
        SELECT COLUMN_KEY, EXTRA
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'attendance'
          AND COLUMN_NAME = 'id'
    """)

    column_key, extra = db_cursor.fetchone()

    assert column_key == "PRI"
    assert "auto_increment" in extra.lower()


@pytest.mark.parametrize(
    "column_name",
    ["enrollment_id", "attendance_date", "status"],
)
def test_required_attendance_columns_are_not_nullable(
    db_cursor, column_name
):
    db_cursor.execute("""
        SELECT IS_NULLABLE
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'attendance'
          AND COLUMN_NAME = %s
    """, (column_name,))

    result = db_cursor.fetchone()

    assert result is not None
    assert result[0] == "NO"


def test_attendance_status_enum_values(db_cursor):
    db_cursor.execute("""
        SELECT COLUMN_TYPE
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'attendance'
          AND COLUMN_NAME = 'status'
    """)

    column_type = db_cursor.fetchone()[0].lower()

    assert column_type == (
        "enum('present','absent','late','excused')"
    )


def test_attendance_created_at_default(db_cursor):
    db_cursor.execute("""
        SELECT COLUMN_DEFAULT, DATA_TYPE
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'attendance'
          AND COLUMN_NAME = 'created_at'
    """)

    default_value, data_type = db_cursor.fetchone()

    assert data_type == "datetime"
    assert str(default_value).upper() == "CURRENT_TIMESTAMP"


def test_attendance_unique_enrollment_date_index(db_cursor):
    db_cursor.execute("""
        SELECT COLUMN_NAME
        FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'attendance'
          AND INDEX_NAME = 'uq_attendance_enrollment_date'
          AND NON_UNIQUE = 0
        ORDER BY SEQ_IN_INDEX
    """)

    columns = [row[0] for row in db_cursor.fetchall()]

    assert columns == ["enrollment_id", "attendance_date"]


def test_attendance_date_index_exists(db_cursor):
    db_cursor.execute("""
        SELECT COLUMN_NAME, NON_UNIQUE
        FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'attendance'
          AND INDEX_NAME = 'idx_attendance_date'
    """)

    result = db_cursor.fetchall()

    assert len(result) == 1
    assert result[0][0] == "attendance_date"
    assert result[0][1] == 1


def test_attendance_enrollment_foreign_key(db_cursor):
    db_cursor.execute("""
        SELECT
            k.COLUMN_NAME,
            k.REFERENCED_TABLE_NAME,
            k.REFERENCED_COLUMN_NAME,
            r.DELETE_RULE,
            r.UPDATE_RULE
        FROM information_schema.KEY_COLUMN_USAGE k
        JOIN information_schema.REFERENTIAL_CONSTRAINTS r
          ON r.CONSTRAINT_SCHEMA = k.CONSTRAINT_SCHEMA
         AND r.CONSTRAINT_NAME = k.CONSTRAINT_NAME
        WHERE k.TABLE_SCHEMA = DATABASE()
          AND k.TABLE_NAME = 'attendance'
          AND k.CONSTRAINT_NAME = 'fk_attendance_enrollment'
    """)

    result = db_cursor.fetchone()

    assert result is not None
    assert result[0] == "enrollment_id"
    assert result[1] == "enrollments"
    assert result[2] == "id"
    assert result[3] == "RESTRICT"
    assert result[4] == "CASCADE"


def test_attendance_uses_innodb(db_cursor):
    db_cursor.execute("""
        SELECT ENGINE
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'attendance'
    """)

    assert db_cursor.fetchone()[0].upper() == "INNODB"
