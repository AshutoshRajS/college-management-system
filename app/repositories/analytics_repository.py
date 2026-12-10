
from app.database import get_cursor


class AnalyticsRepository:
    """
    Repository responsible for read-only analytical queries.

    All calculations are performed by MySQL using aggregate functions.
    """

    @staticmethod
    def get_overview():
        """
        Return institution-wide record counts.

        Scalar subqueries prevent accidental multiplication of counts
        caused by joining tables with one-to-many relationships.
        """
        query = """
            SELECT
                (SELECT COUNT(*) FROM students)
                    AS total_students,
                (SELECT COUNT(*) FROM courses)
                    AS total_courses,
                (SELECT COUNT(*) FROM departments)
                    AS total_departments,
                (SELECT COUNT(*) FROM enrollments)
                    AS total_enrollments,
                (SELECT COUNT(*) FROM attendance)
                    AS total_attendance_records,
                (SELECT COUNT(*) FROM results)
                    AS total_result_records
        """

        with get_cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()

    @staticmethod
    def get_student_performance(student_id):
        """
        Return aggregate academic performance for one student.

        Students without results are included with zero totals.
        A nonexistent student returns None.
        """
        query = """
            SELECT
                s.id AS student_id,
                s.name AS student_name,
                COUNT(r.id) AS total_assessments,
                COALESCE(SUM(r.marks), 0.00) AS total_marks,
                COALESCE(SUM(r.max_marks), 0.00) AS maximum_marks
            FROM students s
            LEFT JOIN enrollments e
                ON s.id = e.student_id
            LEFT JOIN results r
                ON e.id = r.enrollment_id
            WHERE s.id = %s
            GROUP BY s.id, s.name
        """

        with get_cursor() as cursor:
            cursor.execute(query, (student_id,))
            return cursor.fetchone()

    @staticmethod
    def get_course_performance(course_id):
        """
        Return aggregate academic performance for one course.
        """
        query = """
            SELECT
                c.id AS course_id,
                c.code AS course_code,
                c.name AS course_name,
                COUNT(r.id) AS total_assessments,
                COALESCE(SUM(r.marks), 0.00) AS total_marks,
                COALESCE(SUM(r.max_marks), 0.00) AS maximum_marks
            FROM courses c
            LEFT JOIN enrollments e
                ON c.id = e.course_id
            LEFT JOIN results r
                ON e.id = r.enrollment_id
            WHERE c.id = %s
            GROUP BY c.id, c.code, c.name
        """

        with get_cursor() as cursor:
            cursor.execute(query, (course_id,))
            return cursor.fetchone()

    @staticmethod
    def get_semester_performance(semester_id):
        """
        Return aggregate academic performance for one semester.
        """
        query = """
            SELECT
                sem.id AS semester_id,
                sem.name AS semester_name,
                COUNT(r.id) AS total_assessments,
                COALESCE(SUM(r.marks), 0.00) AS total_marks,
                COALESCE(SUM(r.max_marks), 0.00) AS maximum_marks
            FROM semesters sem
            LEFT JOIN enrollments e
                ON sem.id = e.semester_id
            LEFT JOIN results r
                ON e.id = r.enrollment_id
            WHERE sem.id = %s
            GROUP BY sem.id, sem.name
        """

        with get_cursor() as cursor:
            cursor.execute(query, (semester_id,))
            return cursor.fetchone()

    @staticmethod
    def get_student_attendance(student_id):
        """
        Return attendance statistics for one student.

        Present and late count as attended sessions.
        Excused records are excluded from the percentage denominator.
        """
        query = """
            SELECT
                s.id AS student_id,
                s.name AS student_name,
                COUNT(a.id) AS total_records,

                COALESCE(
                    SUM(CASE WHEN a.status = 'present'
                        THEN 1 ELSE 0 END), 0
                ) AS present_count,

                COALESCE(
                    SUM(CASE WHEN a.status = 'absent'
                        THEN 1 ELSE 0 END), 0
                ) AS absent_count,

                COALESCE(
                    SUM(CASE WHEN a.status = 'late'
                        THEN 1 ELSE 0 END), 0
                ) AS late_count,

                COALESCE(
                    SUM(CASE WHEN a.status = 'excused'
                        THEN 1 ELSE 0 END), 0
                ) AS excused_count,

                ROUND(
                    (
                        SUM(CASE WHEN a.status IN ('present', 'late')
                            THEN 1 ELSE 0 END)
                        /
                        NULLIF(
                            SUM(CASE WHEN a.status IN
                                ('present', 'absent', 'late')
                                THEN 1 ELSE 0 END),
                            0
                        )
                    ) * 100,
                    2
                ) AS attendance_percentage

            FROM students s
            LEFT JOIN enrollments e
                ON s.id = e.student_id
            LEFT JOIN attendance a
                ON e.id = a.enrollment_id
            WHERE s.id = %s
            GROUP BY s.id, s.name
        """

        with get_cursor() as cursor:
            cursor.execute(query, (student_id,))
            return cursor.fetchone()

    @staticmethod
    def get_course_attendance(course_id):
        """
        Return attendance statistics for one course.

        Excused records are excluded from the attendance percentage.
        """
        query = """
            SELECT
                c.id AS course_id,
                c.code AS course_code,
                c.name AS course_name,
                COUNT(a.id) AS total_records,

                COALESCE(
                    SUM(CASE WHEN a.status = 'present'
                        THEN 1 ELSE 0 END), 0
                ) AS present_count,

                COALESCE(
                    SUM(CASE WHEN a.status = 'absent'
                        THEN 1 ELSE 0 END), 0
                ) AS absent_count,

                COALESCE(
                    SUM(CASE WHEN a.status = 'late'
                        THEN 1 ELSE 0 END), 0
                ) AS late_count,

                COALESCE(
                    SUM(CASE WHEN a.status = 'excused'
                        THEN 1 ELSE 0 END), 0
                ) AS excused_count,

                ROUND(
                    (
                        SUM(CASE WHEN a.status IN ('present', 'late')
                            THEN 1 ELSE 0 END)
                        /
                        NULLIF(
                            SUM(CASE WHEN a.status IN
                                ('present', 'absent', 'late')
                                THEN 1 ELSE 0 END),
                            0
                        )
                    ) * 100,
                    2
                ) AS attendance_percentage

            FROM courses c
            LEFT JOIN enrollments e
                ON c.id = e.course_id
            LEFT JOIN attendance a
                ON e.id = a.enrollment_id
            WHERE c.id = %s
            GROUP BY c.id, c.code, c.name
        """

        with get_cursor() as cursor:
            cursor.execute(query, (course_id,))
            return cursor.fetchone()
