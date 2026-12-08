from contextlib import contextmanager

import pymysql
from pymysql.cursors import DictCursor

from app.config import Config
from app.exceptions import DatabaseError, ConflictError


def get_connection():
    Config.validate()

    try:
        return pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            connect_timeout=Config.DB_CONNECT_TIMEOUT,
            cursorclass=DictCursor,
            charset="utf8mb4",
            autocommit=False,
        )

    except pymysql.MySQLError as error:
        raise DatabaseError(
            "Unable to connect to MySQL."
        ) from error


@contextmanager
def get_cursor():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            yield cursor

        connection.commit()

    except pymysql.IntegrityError as error:
        connection.rollback()

        raise ConflictError(
            "Database constraint violated."
        ) from error

    except pymysql.MySQLError as error:
        connection.rollback()

        # MySQL CHECK constraint violation
        error_code = error.args[0] if error.args else None

        if error_code == 3819:
            raise ConflictError(
                "Database constraint violated."
            ) from error

        raise DatabaseError(
            "Database operation failed."
        ) from error

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
