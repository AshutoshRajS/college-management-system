from app.database import get_cursor


def test_database_connection():
    with get_cursor() as cursor:
        cursor.execute("SELECT 1 AS result")

        result = cursor.fetchone()

        assert result["result"] == 1


def test_required_tables_exist():
    expected_tables = {
        "students",
        "departments",
        "courses",
        "semesters",
        "enrollments",
        "attendance",
        "results",
    }

    with get_cursor() as cursor:
        cursor.execute("SHOW TABLES")

        tables = {
            next(iter(row.values()))
            for row in cursor.fetchall()
        }

    assert expected_tables.issubset(tables)