
from unittest.mock import MagicMock, patch

import pymysql
import pytest

from app.database import get_cursor
from app.exceptions import DatabaseError, ConflictError


@pytest.fixture
def mock_connection():
    connection = MagicMock()

    with patch(
        "app.database.get_connection",
        return_value=connection
    ):
        yield connection


@pytest.mark.parametrize(
    "error_code",
    [1062, 1048, 1451, 1452]
)
def test_integrity_error_mapping(
    mock_connection,
    error_code
):
    with pytest.raises(ConflictError):
        with get_cursor():
            raise pymysql.IntegrityError(
                error_code,
                "Integrity constraint violation"
            )

    mock_connection.rollback.assert_called_once()
    mock_connection.commit.assert_not_called()
    mock_connection.close.assert_called_once()


def test_check_constraint_error_mapping(mock_connection):
    with pytest.raises(ConflictError) as exc_info:
        with get_cursor():
            raise pymysql.OperationalError(
                3819,
                "Check constraint is violated"
            )

    assert isinstance(
        exc_info.value.__cause__,
        pymysql.OperationalError
    )

    mock_connection.rollback.assert_called_once()
    mock_connection.commit.assert_not_called()
    mock_connection.close.assert_called_once()


@pytest.mark.parametrize(
    "error_code",
    [2006, 2013, 1205, 1213]
)
def test_operational_error_mapping(
    mock_connection,
    error_code
):
    with pytest.raises(DatabaseError) as exc_info:
        with get_cursor():
            raise pymysql.OperationalError(
                error_code,
                "Database operation failed"
            )

    # ConflictError inherits from DatabaseError.
    # Ensure ordinary operational failures are not
    # incorrectly classified as conflicts.
    assert type(exc_info.value) is DatabaseError

    mock_connection.rollback.assert_called_once()
    mock_connection.commit.assert_not_called()
    mock_connection.close.assert_called_once()


def test_unexpected_python_exception(mock_connection):
    with pytest.raises(RuntimeError):
        with get_cursor():
            raise RuntimeError("Unexpected error")

    mock_connection.rollback.assert_called_once()
    mock_connection.commit.assert_not_called()
    mock_connection.close.assert_called_once()


def test_successful_database_operation(mock_connection):
    with get_cursor() as cursor:
        cursor.execute("SELECT 1")

    mock_connection.commit.assert_called_once()
    mock_connection.rollback.assert_not_called()
    mock_connection.close.assert_called_once()
