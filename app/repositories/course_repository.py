
from app.database import get_cursor


class CourseRepository:
    """Repository for course database operations."""

    @staticmethod
    def find_all():
        """Retrieve all courses with department information."""

        query = """
            SELECT
                c.*,
                d.name AS department_name,
                d.code AS department_code
            FROM courses AS c
            INNER JOIN departments AS d
                ON c.department_id = d.id
            ORDER BY c.id
        """

        with get_cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()

    @staticmethod
    def find_by_id(course_id):
        """Retrieve a course by its ID."""

        query = """
            SELECT
                c.*,
                d.name AS department_name,
                d.code AS department_code
            FROM courses AS c
            INNER JOIN departments AS d
                ON c.department_id = d.id
            WHERE c.id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (course_id,))
            return cursor.fetchone()

    @staticmethod
    def find_by_code(code):
        """Retrieve a course by its unique code."""

        query = """
            SELECT *
            FROM courses
            WHERE code = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (code,))
            return cursor.fetchone()

    @staticmethod
    def find_by_department(department_id):
        """Retrieve courses belonging to a department."""

        query = """
            SELECT
                c.*,
                d.name AS department_name,
                d.code AS department_code
            FROM courses AS c
            INNER JOIN departments AS d
                ON c.department_id = d.id
            WHERE c.department_id = %s
            ORDER BY c.id
        """

        with get_cursor() as cursor:
            cursor.execute(query, (department_id,))
            return cursor.fetchall()

    @staticmethod
    def exists(course_id):
        """Check whether a course exists."""

        query = """
            SELECT 1
            FROM courses
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (course_id,))
            return cursor.fetchone() is not None

    @staticmethod
    def create(code, name, credits, department_id):
        """Create a course and return its ID."""

        query = """
            INSERT INTO courses (
                code,
                name,
                credits,
                department_id
            )
            VALUES (%s, %s, %s, %s)
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (code, name, credits, department_id)
            )

            return cursor.lastrowid

    @staticmethod
    def update(course_id, code, name, credits, department_id):
        """Update an existing course."""

        query = """
            UPDATE courses
            SET
                code = %s,
                name = %s,
                credits = %s,
                department_id = %s
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (
                    code,
                    name,
                    credits,
                    department_id,
                    course_id
                )
            )

            return cursor.rowcount

    @staticmethod
    def delete(course_id):
        """Delete a course."""

        query = """
            DELETE FROM courses
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (course_id,))
            return cursor.rowcount

    @staticmethod
    def count():
        """Return the total number of courses."""

        query = """
            SELECT COUNT(*) AS total
            FROM courses
        """

        with get_cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()["total"]
