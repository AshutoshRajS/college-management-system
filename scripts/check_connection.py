from app.database import get_cursor


def main():
    with get_cursor() as cursor:
        cursor.execute("""
            SELECT
                DATABASE() AS database_name,
                VERSION() AS mysql_version
        """)

        information = cursor.fetchone()

        print("Database connection successful!")
        print("Database:", information["database_name"])
        print("MySQL version:", information["mysql_version"])

        cursor.execute("SHOW TABLES")

        tables = cursor.fetchall()

        print("\nAvailable tables:")

        for table in tables:
            print("-", next(iter(table.values())))

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM students
        """)

        result = cursor.fetchone()

        print("\nTotal students:", result["total"])


if __name__ == "__main__":
    main()