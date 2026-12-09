
from app.database import get_cursor


class EnrollmentRepository:
    """Database operations for enrollment management."""

    BASE_SELECT = """
        SELECT
            e.id,
            e.student_id,
            s.name AS student_name,
            s.email AS student_email,
            e.course_id,
            c.code AS course_code,
            c.name AS course_name,
            c.credits,
            e.semester_id,
            sem.name AS semester_name,
            e.enrolled_at
        FROM enrollments e
        INNER JOIN students s
            ON e.student_id = s.id
        INNER JOIN courses c
            ON e.course_id = c.id
        INNER JOIN semesters sem
            ON e.semester_id = sem.id
    """

    @classmethod
    def find_all(
        cls,
        student_id=None,
        course_id=None,
        semester_id=None
    ):
        """Retrieve enrollments with optional filters."""

        query = cls.BASE_SELECT

        conditions = []
        parameters = []

        if student_id is not None:
            conditions.append("e.student_id = %s")
            parameters.append(student_id)

        if course_id is not None:
            conditions.append("e.course_id = %s")
            parameters.append(course_id)

        if semester_id is not None:
            conditions.append("e.semester_id = %s")
            parameters.append(semester_id)

        if conditions:
            query += " WHERE " + " AND ".join(
                conditions
            )

        query += """
            ORDER BY e.enrolled_at DESC, e.id DESC
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                tuple(parameters)
            )

            return list(cursor.fetchall())

    @classmethod
    def find_by_id(cls, enrollment_id):
        """Retrieve an enrollment by its ID."""

        query = cls.BASE_SELECT + """
            WHERE e.id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (enrollment_id,)
            )

            return cursor.fetchone()

    @classmethod
    def find_by_combination(
        cls,
        student_id,
        course_id,
        semester_id
    ):
        """Retrieve a specific enrollment combination."""

        query = cls.BASE_SELECT + """
            WHERE e.student_id = %s
              AND e.course_id = %s
              AND e.semester_id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (
                    student_id,
                    course_id,
                    semester_id
                )
            )

            return cursor.fetchone()

    @staticmethod
    def exists(enrollment_id):
        """Check whether an enrollment exists."""

        query = """
            SELECT 1
            FROM enrollments
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (enrollment_id,)
            )

            return cursor.fetchone() is not None

    @staticmethod
    def create(
        student_id,
        course_id,
        semester_id
    ):
        """Create a new enrollment."""

        query = """
            INSERT INTO enrollments (
                student_id,
                course_id,
                semester_id
            )
            VALUES (%s, %s, %s)
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (
                    student_id,
                    course_id,
                    semester_id
                )
            )

            return cursor.lastrowid

    @staticmethod
    def update(
        enrollment_id,
        student_id,
        course_id,
        semester_id
    ):
        """Update an existing enrollment."""

        query = """
            UPDATE enrollments
            SET
                student_id = %s,
                course_id = %s,
                semester_id = %s
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (
                    student_id,
                    course_id,
                    semester_id,
                    enrollment_id
                )
            )

            return cursor.rowcount

    @staticmethod
    def delete(enrollment_id):
        """Delete an enrollment."""

        query = """
            DELETE FROM enrollments
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (enrollment_id,)
            )

            return cursor.rowcount

    @staticmethod
    def count():
        """Return the total number of enrollments."""

        query = """
            SELECT COUNT(*) AS total
            FROM enrollments
        """

        with get_cursor() as cursor:
            cursor.execute(query)

            return cursor.fetchone()["total"]

    @staticmethod
    def has_academic_records(enrollment_id):
        """Check whether attendance or results exist for an enrollment."""

        query = """
            SELECT EXISTS (
                SELECT 1
                FROM attendance
                WHERE enrollment_id = %s

                UNION ALL

                SELECT 1
                FROM results
                WHERE enrollment_id = %s
            ) AS has_records
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (enrollment_id, enrollment_id)
            )

            return bool(cursor.fetchone()["has_records"])
