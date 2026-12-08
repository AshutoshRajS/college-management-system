
from datetime import date
from uuid import uuid4

import pytest

from app.repositories.semester_repository import SemesterRepository
from app.exceptions import ConflictError


@pytest.fixture
def semester_payload():
    """Generate unique semester test data."""

    return {
        "name": f"Test-{uuid4().hex[:10]}",
        "start_date": date(2027, 1, 1),
        "end_date": date(2027, 6, 30)
    }


@pytest.fixture
def created_semester(semester_payload):
    """Create and automatically clean up a semester."""

    semester_id = SemesterRepository.create(
        **semester_payload
    )

    try:
        yield semester_id

    finally:
        SemesterRepository.delete(semester_id)


def test_create_and_read_semester(
    created_semester,
    semester_payload
):
    semester = SemesterRepository.find_by_id(
        created_semester
    )

    assert created_semester > 0
    assert semester is not None
    assert semester["id"] == created_semester

    assert semester["name"] == semester_payload["name"]

    assert (
        semester["start_date"]
        == semester_payload["start_date"]
    )

    assert (
        semester["end_date"]
        == semester_payload["end_date"]
    )


def test_find_all_semesters(created_semester):
    semesters = SemesterRepository.find_all()

    assert isinstance(semesters, list)

    assert any(
        semester["id"] == created_semester
        for semester in semesters
    )


def test_semester_ordering():
    semesters = SemesterRepository.find_all()

    ordering_keys = [
        (semester["start_date"], semester["id"])
        for semester in semesters
    ]

    assert ordering_keys == sorted(
        ordering_keys,
        reverse=True
    )


def test_find_semester_by_name(
    created_semester,
    semester_payload
):
    semester = SemesterRepository.find_by_name(
        semester_payload["name"]
    )

    assert semester is not None
    assert semester["id"] == created_semester


def test_find_nonexistent_semester_by_name():
    name = f"Missing-{uuid4().hex[:10]}"

    semester = SemesterRepository.find_by_name(name)

    assert semester is None


def test_find_nonexistent_semester():
    semester = SemesterRepository.find_by_id(-1)

    assert semester is None


def test_semester_exists(created_semester):
    assert SemesterRepository.exists(
        created_semester
    ) is True


def test_semester_does_not_exist():
    assert SemesterRepository.exists(-1) is False


def test_update_semester(created_semester):
    updated_name = f"Updated-{uuid4().hex[:10]}"
    updated_start = date(2027, 7, 1)
    updated_end = date(2027, 12, 31)

    affected_rows = SemesterRepository.update(
        semester_id=created_semester,
        name=updated_name,
        start_date=updated_start,
        end_date=updated_end
    )

    assert affected_rows == 1

    semester = SemesterRepository.find_by_id(
        created_semester
    )

    assert semester["name"] == updated_name
    assert semester["start_date"] == updated_start
    assert semester["end_date"] == updated_end


def test_update_nonexistent_semester(semester_payload):
    affected_rows = SemesterRepository.update(
        semester_id=-1,
        **semester_payload
    )

    assert affected_rows == 0


def test_update_unchanged_semester(
    created_semester,
    semester_payload
):
    affected_rows = SemesterRepository.update(
        semester_id=created_semester,
        **semester_payload
    )

    assert affected_rows == 0

    assert SemesterRepository.exists(
        created_semester
    ) is True


def test_delete_semester(created_semester):
    affected_rows = SemesterRepository.delete(
        created_semester
    )

    assert affected_rows == 1

    assert SemesterRepository.find_by_id(
        created_semester
    ) is None


def test_delete_nonexistent_semester():
    affected_rows = SemesterRepository.delete(-1)

    assert affected_rows == 0


def test_count_semesters(semester_payload):
    initial_count = SemesterRepository.count()

    semester_id = SemesterRepository.create(
        **semester_payload
    )

    try:
        assert (
            SemesterRepository.count()
            == initial_count + 1
        )

    finally:
        SemesterRepository.delete(semester_id)

    assert SemesterRepository.count() == initial_count


def test_duplicate_semester_name(
    created_semester,
    semester_payload
):
    duplicate_id = None

    try:
        with pytest.raises(ConflictError):
            duplicate_id = SemesterRepository.create(
                **semester_payload
            )

    finally:
        if duplicate_id is not None:
            SemesterRepository.delete(duplicate_id)


def test_invalid_date_range(semester_payload):
    semester_payload["start_date"] = date(2027, 6, 30)
    semester_payload["end_date"] = date(2027, 1, 1)

    semester_id = None

    try:
        with pytest.raises(ConflictError):
            semester_id = SemesterRepository.create(
                **semester_payload
            )

    finally:
        if semester_id is not None:
            SemesterRepository.delete(semester_id)


def test_invalid_date_range_update(
    created_semester,
    semester_payload
):
    with pytest.raises(ConflictError):
        SemesterRepository.update(
            semester_id=created_semester,
            name=semester_payload["name"],
            start_date=date(2027, 6, 30),
            end_date=date(2027, 1, 1)
        )

    # Verify that the failed update was rolled back.
    semester = SemesterRepository.find_by_id(
        created_semester
    )

    assert (
        semester["start_date"]
        == semester_payload["start_date"]
    )

    assert (
        semester["end_date"]
        == semester_payload["end_date"]
    )
