
from app.database import get_cursor


class ResultRepository:
    """Database operations for student academic results."""

    BASE_SELECT = """
        SELECT
            r.id,
            r.enrollment_id,
            r.exam_type,
            r.marks,
            r.max_marks,
            r.created_at,
            e.student_id,
            e.course_id,
            e.semester_id,
            s.name AS student_name,
            s.email AS student_email,
            c.code AS course_code,
            c.name AS course_name,
            sem.name AS semester_name
        FROM results r
        INNER JOIN enrollments e
            ON r.enrollment_id = e.id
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
        enrollment_id=None,
        student_id=None,
        course_id=None,
        semester_id=None,
        exam_type=None,
    ):
        """Retrieve results with optional filters."""

        conditions = []
        params = []

        filters = {
            "r.enrollment_id": enrollment_id,
            "e.student_id": student_id,
            "e.course_id": course_id,
            "e.semester_id": semester_id,
            "r.exam_type": exam_type,
        }

        for column, value in filters.items():
            if value is not None:
                conditions.append(f"{column} = %s")
                params.append(value)

        query = cls.BASE_SELECT

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY r.created_at DESC, r.id DESC"

        with get_cursor() as cursor:
            cursor.execute(query, params)
            return list(cursor.fetchall())

    @classmethod
    def find_by_id(cls, result_id):
        """Retrieve one result by its ID."""

        query = cls.BASE_SELECT + " WHERE r.id = %s"

        with get_cursor() as cursor:
            cursor.execute(query, (result_id,))
            return cursor.fetchone()

    @classmethod
    def find_by_enrollment(cls, enrollment_id):
        """Retrieve all results belonging to an enrollment."""

        return cls.find_all(enrollment_id=enrollment_id)

    @classmethod
    def create(
        cls,
        enrollment_id,
        exam_type,
        marks,
        max_marks,
    ):
        """Insert a new result and return its generated ID."""

        query = """
            INSERT INTO results (
                enrollment_id,
                exam_type,
                marks,
                max_marks
            )
            VALUES (%s, %s, %s, %s)
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (
                    enrollment_id,
                    exam_type,
                    marks,
                    max_marks,
                ),
            )
            return cursor.lastrowid

    @staticmethod
    def update(
        result_id,
        enrollment_id,
        exam_type,
        marks,
        max_marks,
    ):
        """Update an existing result."""

        query = """
            UPDATE results
            SET
                enrollment_id = %s,
                exam_type = %s,
                marks = %s,
                max_marks = %s
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (
                    enrollment_id,
                    exam_type,
                    marks,
                    max_marks,
                    result_id,
                ),
            )
            return cursor.rowcount

    @staticmethod
    def delete(result_id):
        """Delete a result by its ID."""

        query = "DELETE FROM results WHERE id = %s"

        with get_cursor() as cursor:
            cursor.execute(query, (result_id,))
            return cursor.rowcount

    @staticmethod
    def count():
        """Return the total number of results."""

        with get_cursor() as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM results")
            return cursor.fetchone()["total"]
