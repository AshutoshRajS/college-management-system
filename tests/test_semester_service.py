
from datetime import date
from unittest.mock import patch

import pytest

from app.services.semester_service import SemesterService
from app.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError
)


@pytest.fixture
def semester_payload():
    return {
        "name": "Spring 2027",
        "start_date": "2027-01-01",
        "end_date": "2027-06-30"
    }


@pytest.fixture
def semester_record():
    return {
        "id": 1,
        "name": "Spring 2027",
        "start_date": date(2027, 1, 1),
        "end_date": date(2027, 6, 30)
    }


@pytest.fixture
def mock_repository():
    with patch(
        "app.services.semester_service.SemesterRepository"
    ) as repository:
        yield repository


# ==========================================
# Semester name validation
# ==========================================


@pytest.mark.parametrize(
    "name",
    [
        None,
        "",
        "   ",
        123,
        True,
        [],
        {}
    ]
)
def test_invalid_semester_name(name):
    with pytest.raises(ValidationError):
        SemesterService.validate_name(name)


def test_semester_name_too_long():
    name = "A" * (
        SemesterService.MAX_NAME_LENGTH + 1
    )

    with pytest.raises(ValidationError):
        SemesterService.validate_name(name)


def test_semester_name_maximum_length():
    name = "A" * SemesterService.MAX_NAME_LENGTH

    assert SemesterService.validate_name(name) == name


def test_semester_name_normalization():
    result = SemesterService.validate_name(
        "   Spring 2027   "
    )

    assert result == "Spring 2027"


# ==========================================
# Date parsing and validation
# ==========================================


@pytest.mark.parametrize(
    "value",
    [
        None,
        "",
        " ",
        20270101,
        True,
        [],
        {},
        "2027-1-1",
        "01-01-2027",
        "2027/01/01",
        "20270101",
        "2027-13-01",
        "2027-00-01",
        "2027-02-30",
        "2027-02-29",
        "2027-01-00",
        "2027-01-32",
        "2027-01-01T00:00:00",
        " 2027-01-01 ",
        "0000-01-01",
        "0999-12-31"
    ]
)
def test_invalid_date(value):
    with pytest.raises(ValidationError):
        SemesterService.parse_date(
            value,
            "Start date"
        )


@pytest.mark.parametrize(
    "value, expected",
    [
        (
            "2027-01-01",
            date(2027, 1, 1)
        ),
        (
            "2028-02-29",
            date(2028, 2, 29)
        ),
        (
            "1000-01-01",
            date(1000, 1, 1)
        ),
        (
            "9999-12-31",
            date(9999, 12, 31)
        )
    ]
)
def test_valid_date(value, expected):
    result = SemesterService.parse_date(
        value,
        "Start date"
    )

    assert result == expected


def test_date_validation_error_field_name():
    with pytest.raises(
        ValidationError,
        match="End date"
    ):
        SemesterService.parse_date(
            "invalid-date",
            "End date"
        )


# ==========================================
# Complete semester validation
# ==========================================


def test_valid_semester(semester_payload):
    result = SemesterService.validate_semester(
        **semester_payload
    )

    assert result == {
        "name": "Spring 2027",
        "start_date": date(2027, 1, 1),
        "end_date": date(2027, 6, 30)
    }


def test_end_date_before_start_date():
    with pytest.raises(ValidationError):
        SemesterService.validate_semester(
            name="Spring 2027",
            start_date="2027-06-30",
            end_date="2027-01-01"
        )


def test_equal_start_and_end_dates():
    with pytest.raises(ValidationError):
        SemesterService.validate_semester(
            name="Spring 2027",
            start_date="2027-01-01",
            end_date="2027-01-01"
        )


def test_invalid_start_date():
    with pytest.raises(ValidationError):
        SemesterService.validate_semester(
            name="Spring 2027",
            start_date="invalid",
            end_date="2027-06-30"
        )


def test_invalid_end_date():
    with pytest.raises(ValidationError):
        SemesterService.validate_semester(
            name="Spring 2027",
            start_date="2027-01-01",
            end_date="invalid"
        )


# ==========================================
# Retrieve semesters
# ==========================================


def test_get_all_semesters(
    mock_repository,
    semester_record
):
    mock_repository.find_all.return_value = [
        semester_record
    ]

    result = SemesterService.get_all_semesters()

    assert result == [semester_record]

    mock_repository.find_all.assert_called_once_with()


def test_get_all_semesters_empty(mock_repository):
    mock_repository.find_all.return_value = []

    result = SemesterService.get_all_semesters()

    assert result == []


def test_get_semester(
    mock_repository,
    semester_record
):
    mock_repository.find_by_id.return_value = (
        semester_record
    )

    result = SemesterService.get_semester(1)

    assert result == semester_record

    mock_repository.find_by_id.assert_called_once_with(1)


def test_get_nonexistent_semester(mock_repository):
    mock_repository.find_by_id.return_value = None

    with pytest.raises(
        NotFoundError,
        match="Semester not found"
    ):
        SemesterService.get_semester(999)


# ==========================================
# Create semester
# ==========================================


def test_add_semester(
    mock_repository,
    semester_payload
):
    mock_repository.create.return_value = 1

    result = SemesterService.add_semester(
        **semester_payload
    )

    assert result == 1

    mock_repository.create.assert_called_once_with(
        name="Spring 2027",
        start_date=date(2027, 1, 1),
        end_date=date(2027, 6, 30)
    )


def test_add_semester_normalization(
    mock_repository,
    semester_payload
):
    semester_payload["name"] = "  Spring 2027  "

    mock_repository.create.return_value = 1

    SemesterService.add_semester(
        **semester_payload
    )

    mock_repository.create.assert_called_once_with(
        name="Spring 2027",
        start_date=date(2027, 1, 1),
        end_date=date(2027, 6, 30)
    )


def test_add_invalid_semester(mock_repository):
    with pytest.raises(ValidationError):
        SemesterService.add_semester(
            name="",
            start_date="2027-01-01",
            end_date="2027-06-30"
        )

    mock_repository.create.assert_not_called()


def test_add_semester_invalid_date_range(
    mock_repository
):
    with pytest.raises(ValidationError):
        SemesterService.add_semester(
            name="Spring 2027",
            start_date="2027-06-30",
            end_date="2027-01-01"
        )

    mock_repository.create.assert_not_called()


def test_add_duplicate_semester(
    mock_repository,
    semester_payload
):
    mock_repository.create.side_effect = ConflictError(
        "Database constraint violated."
    )

    with pytest.raises(ConflictError):
        SemesterService.add_semester(
            **semester_payload
        )


# ==========================================
# Update semester
# ==========================================


def test_update_semester(
    mock_repository,
    semester_record
):
    updated_record = {
        "id": 1,
        "name": "Autumn 2027",
        "start_date": date(2027, 7, 1),
        "end_date": date(2027, 12, 31)
    }

    mock_repository.find_by_id.side_effect = [
        semester_record,
        updated_record
    ]

    mock_repository.update.return_value = 1

    result = SemesterService.update_semester(
        semester_id=1,
        name="Autumn 2027",
        start_date="2027-07-01",
        end_date="2027-12-31"
    )

    assert result == updated_record

    mock_repository.update.assert_called_once_with(
        semester_id=1,
        name="Autumn 2027",
        start_date=date(2027, 7, 1),
        end_date=date(2027, 12, 31)
    )

    assert mock_repository.find_by_id.call_count == 2


def test_update_nonexistent_semester(
    mock_repository,
    semester_payload
):
    mock_repository.find_by_id.return_value = None

    with pytest.raises(NotFoundError):
        SemesterService.update_semester(
            semester_id=999,
            **semester_payload
        )

    mock_repository.update.assert_not_called()


def test_update_invalid_semester(
    mock_repository,
    semester_record
):
    mock_repository.find_by_id.return_value = (
        semester_record
    )

    with pytest.raises(ValidationError):
        SemesterService.update_semester(
            semester_id=1,
            name="Spring 2027",
            start_date="2027-06-30",
            end_date="2027-01-01"
        )

    mock_repository.update.assert_not_called()


def test_update_unchanged_semester(
    mock_repository,
    semester_record,
    semester_payload
):
    mock_repository.find_by_id.return_value = (
        semester_record
    )

    mock_repository.update.return_value = 0

    result = SemesterService.update_semester(
        semester_id=1,
        **semester_payload
    )

    assert result == semester_record


def test_update_duplicate_semester(
    mock_repository,
    semester_record,
    semester_payload
):
    mock_repository.find_by_id.return_value = (
        semester_record
    )

    mock_repository.update.side_effect = ConflictError(
        "Database constraint violated."
    )

    with pytest.raises(ConflictError):
        SemesterService.update_semester(
            semester_id=1,
            **semester_payload
        )


# ==========================================
# Delete semester
# ==========================================


def test_delete_semester(mock_repository):
    mock_repository.delete.return_value = 1

    result = SemesterService.delete_semester(1)

    assert result == 1

    mock_repository.delete.assert_called_once_with(1)


def test_delete_nonexistent_semester(mock_repository):
    mock_repository.delete.return_value = 0

    with pytest.raises(NotFoundError):
        SemesterService.delete_semester(999)


def test_delete_semester_with_enrollments(
    mock_repository
):
    mock_repository.delete.side_effect = ConflictError(
        "Database constraint violated."
    )

    with pytest.raises(ConflictError):
        SemesterService.delete_semester(1)
