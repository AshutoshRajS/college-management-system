
from app.database import get_cursor


class SemesterRepository:
    """Database operations for semester management."""

    @staticmethod
    def find_all():
        """Retrieve all semesters."""

        query = """
            SELECT *
            FROM semesters
            ORDER BY start_date DESC, id DESC
        """

        with get_cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()

    @staticmethod
    def find_by_id(semester_id):
        """Retrieve a semester by its ID."""

        query = """
            SELECT *
            FROM semesters
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (semester_id,))
            return cursor.fetchone()

    @staticmethod
    def find_by_name(name):
        """Retrieve a semester by its unique name."""

        query = """
            SELECT *
            FROM semesters
            WHERE name = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (name,))
            return cursor.fetchone()

    @staticmethod
    def exists(semester_id):
        """Check whether a semester exists."""

        query = """
            SELECT 1
            FROM semesters
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (semester_id,))
            return cursor.fetchone() is not None

    @staticmethod
    def create(name, start_date, end_date):
        """Create a semester and return its generated ID."""

        query = """
            INSERT INTO semesters (
                name,
                start_date,
                end_date
            )
            VALUES (%s, %s, %s)
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (name, start_date, end_date)
            )

            return cursor.lastrowid

    @staticmethod
    def update(
        semester_id,
        name,
        start_date,
        end_date
    ):
        """Update an existing semester."""

        query = """
            UPDATE semesters
            SET
                name = %s,
                start_date = %s,
                end_date = %s
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (
                    name,
                    start_date,
                    end_date,
                    semester_id
                )
            )

            return cursor.rowcount

    @staticmethod
    def delete(semester_id):
        """Delete a semester."""

        query = """
            DELETE FROM semesters
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (semester_id,))
            return cursor.rowcount

    @staticmethod
    def count():
        """Return the total number of semesters."""

        query = """
            SELECT COUNT(*) AS total
            FROM semesters
        """

        with get_cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()["total"]
