from app.database import get_cursor


class DepartmentRepository:

    @staticmethod
    def get_all():
        query = """
            SELECT id, name, code, created_at
            FROM departments
            ORDER BY name
        """

        with get_cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()

    @staticmethod
    def get_by_id(department_id: int):
        query = """
            SELECT id, name, code, created_at
            FROM departments
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (department_id,))
            return cursor.fetchone()

    @staticmethod
    def find_by_id(department_id: int):
        return DepartmentRepository.get_by_id(
            department_id
        )

    @staticmethod
    def exists(department_id: int) -> bool:
        query = """
            SELECT 1
            FROM departments
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (department_id,))
            return cursor.fetchone() is not None

    @staticmethod
    def find_by_code(code):
        query = """
            SELECT id, name, code, created_at
            FROM departments
            WHERE code = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (code,))
            return cursor.fetchone()

    @staticmethod
    def create(name, code):
        query = """
            INSERT INTO departments (name, code)
            VALUES (%s, %s)
        """

        with get_cursor() as cursor:
            cursor.execute(query, (name, code))
            return cursor.lastrowid

    @staticmethod
    def update(department_id, name, code):
        query = """
            UPDATE departments
            SET name = %s,
                code = %s
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (name, code, department_id)
            )

            return cursor.rowcount

    @staticmethod
    def delete(department_id):
        query = """
            DELETE FROM departments
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(
                query,
                (department_id,)
            )

            return cursor.rowcount