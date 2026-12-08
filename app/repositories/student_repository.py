from app.database import get_cursor


class StudentRepository:

    @staticmethod
    def find_all():
        query = """
            SELECT
                s.*,
                d.name AS department_name
            FROM students AS s
            LEFT JOIN departments AS d
                ON s.department_id = d.id
            ORDER BY s.id
        """

        with get_cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()

    @staticmethod
    def find_by_id(student_id):
        query = """
            SELECT *
            FROM students
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (student_id,))
            return cursor.fetchone()

    @staticmethod
    def find_by_email(email):
        query = """
            SELECT *
            FROM students
            WHERE email = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (email,))
            return cursor.fetchone()

    @staticmethod
    def create(
        name,
        city,
        email,
        age,
        department_id=None
    ):
        query = """
            INSERT INTO students
                (name, city, email, age, department_id)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            name,
            city,
            email,
            age,
            department_id
        )

        with get_cursor() as cursor:
            cursor.execute(query, values)
            return cursor.lastrowid

    @staticmethod
    def update(
        student_id,
        name,
        city,
        email,
        age,
        department_id=None
    ):
        query = """
            UPDATE students
            SET
                name = %s,
                city = %s,
                email = %s,
                age = %s,
                department_id = %s
            WHERE id = %s
        """

        values = (
            name,
            city,
            email,
            age,
            department_id,
            student_id
        )

        with get_cursor() as cursor:
            cursor.execute(query, values)
            return cursor.rowcount

    @staticmethod
    def delete(student_id):
        query = """
            DELETE FROM students
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (student_id,))
            return cursor.rowcount

    @staticmethod
    def verify(student_id):
        query = """
            UPDATE students
            SET verified = TRUE
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (student_id,))
            return cursor.rowcount

    @staticmethod
    def search(keyword):
        query = """
            SELECT *
            FROM students
            WHERE name LIKE %s
               OR city LIKE %s
               OR email LIKE %s
            ORDER BY name
        """

        pattern = f"%{keyword}%"

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (pattern, pattern, pattern)
            )

            return cursor.fetchall()

    @staticmethod
    def count():
        with get_cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM students
            """)

            return cursor.fetchone()["total"]