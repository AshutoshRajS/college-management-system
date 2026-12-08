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
    def exists(department_id: int) -> bool:
        query = """
            SELECT 1
            FROM departments
            WHERE id = %s
        """

        with get_cursor() as cursor:
            cursor.execute(query, (department_id,))
            return cursor.fetchone() is not None