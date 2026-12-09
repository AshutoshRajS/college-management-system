
from app.database import get_cursor


class AttendanceRepository:
    """Database operations for attendance management."""

    BASE_SELECT = """
        SELECT
            a.id,
            a.enrollment_id,
            a.attendance_date,
            a.status,
            a.created_at,
            e.student_id,
            s.name AS student_name,
            s.email AS student_email,
            e.course_id,
            c.code AS course_code,
            c.name AS course_name,
            e.semester_id,
            sem.name AS semester_name
        FROM attendance a
        INNER JOIN enrollments e
            ON a.enrollment_id = e.id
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
        attendance_date=None,
        start_date=None,
        end_date=None,
        status=None
    ):
        """Retrieve attendance records with optional filters."""

        query = cls.BASE_SELECT

        conditions = []
        parameters = []

        if enrollment_id is not None:
            conditions.append("a.enrollment_id = %s")
            parameters.append(enrollment_id)

        if student_id is not None:
            conditions.append("e.student_id = %s")
            parameters.append(student_id)

        if course_id is not None:
            conditions.append("e.course_id = %s")
            parameters.append(course_id)

        if semester_id is not None:
            conditions.append("e.semester_id = %s")
            parameters.append(semester_id)

        if attendance_date is not None:
            conditions.append("a.attendance_date = %s")
            parameters.append(attendance_date)

        if start_date is not None:
            conditions.append("a.attendance_date >= %s")
            parameters.append(start_date)

        if end_date is not None:
            conditions.append("a.attendance_date <= %s")
            parameters.append(end_date)

        if status is not None:
            conditions.append("a.status = %s")
            parameters.append(status)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += """
            ORDER BY a.attendance_date DESC, a.id DESC
        """

        with get_cursor() as cursor:
            cursor.execute(query, tuple(parameters))
            return list(cursor.fetchall())

    @classmethod
    def find_by_id(cls, attendance_id):
        """Retrieve an attendance record by its ID."""

        query = cls.BASE_SELECT + """
            WHERE a.id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (attendance_id,))
            return cursor.fetchone()

    @classmethod
    def find_by_enrollment_and_date(
        cls,
        enrollment_id,
        attendance_date
    ):
        """Retrieve attendance for an enrollment on a specific date."""

        query = cls.BASE_SELECT + """
            WHERE a.enrollment_id = %s
              AND a.attendance_date = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (enrollment_id, attendance_date)
            )
            return cursor.fetchone()

    @staticmethod
    def exists(attendance_id):
        """Check whether an attendance record exists."""

        query = """
            SELECT 1
            FROM attendance
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (attendance_id,))
            return cursor.fetchone() is not None

    @staticmethod
    def create(
        enrollment_id,
        attendance_date,
        status
    ):
        """Create an attendance record."""

        query = """
            INSERT INTO attendance (
                enrollment_id,
                attendance_date,
                status
            )
            VALUES (%s, %s, %s)
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (
                    enrollment_id,
                    attendance_date,
                    status
                )
            )

            return cursor.lastrowid

    @staticmethod
    def update(
        attendance_id,
        enrollment_id,
        attendance_date,
        status
    ):
        """Update an existing attendance record."""

        query = """
            UPDATE attendance
            SET
                enrollment_id = %s,
                attendance_date = %s,
                status = %s
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (
                    enrollment_id,
                    attendance_date,
                    status,
                    attendance_id
                )
            )

            return cursor.rowcount

    @staticmethod
    def delete(attendance_id):
        """Delete an attendance record."""

        query = """
            DELETE FROM attendance
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (attendance_id,))
            return cursor.rowcount

    @staticmethod
    def count():
        """Return the total number of attendance records."""

        query = """
            SELECT COUNT(*) AS total
            FROM attendance
        """

        with get_cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()["total"]

    
    @staticmethod
    def count_by_status(
        enrollment_id=None,
        start_date=None,
        end_date=None
    ):
        """Count attendance records grouped by status."""

        query = """
            SELECT
                status,
                COUNT(*) AS total
            FROM attendance
        """

        conditions = []
        parameters = []

        if enrollment_id is not None:
            conditions.append("enrollment_id = %s")
            parameters.append(enrollment_id)

        if start_date is not None:
            conditions.append("attendance_date >= %s")
            parameters.append(start_date)

        if end_date is not None:
            conditions.append("attendance_date <= %s")
            parameters.append(end_date)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " GROUP BY status ORDER BY status"

        with get_cursor() as cursor:
            cursor.execute(query, tuple(parameters))

            return {
                row["status"]: row["total"]
                for row in cursor.fetchall()
            }