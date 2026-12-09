
import pytest
from datetime import date

from app.exceptions import (
    ConflictError,
    NotFoundError,
    ValidationError,
)
from app.repositories.attendance_repository import AttendanceRepository
from app.services.attendance_service import AttendanceService


def test_create_attendance_success(monkeypatch):
    monkeypatch.setattr(
        AttendanceService,
        "_get_enrollment",
        lambda enrollment_id: {"id": enrollment_id},
    )
    monkeypatch.setattr(
        AttendanceRepository,
        "find_by_enrollment_and_date",
        lambda enrollment_id, attendance_date: None,
    )
    monkeypatch.setattr(
        AttendanceRepository,
        "create",
        lambda **kwargs: 10,
    )
    monkeypatch.setattr(
        AttendanceService,
        "get_attendance",
        lambda attendance_id: {
            "id": attendance_id,
            "enrollment_id": 1,
            "attendance_date": date(2027, 2, 10),
            "status": "present",
        },
    )

    result = AttendanceService.create_attendance(
        1, "2027-02-10", "PRESENT"
    )

    assert result["id"] == 10
    assert result["status"] == "present"


@pytest.mark.parametrize(
    "status",
    ["invalid", "", "PENDING", None, 123],
)
def test_create_attendance_rejects_invalid_status(status):
    with pytest.raises(ValidationError):
        AttendanceService._validate_status(status)


@pytest.mark.parametrize(
    "status",
    ["present", "absent", "late", "excused"],
)
def test_valid_attendance_statuses(status):
    assert AttendanceService._validate_status(status) == status


@pytest.mark.parametrize(
    "attendance_date",
    [
        "10-02-2027",
        "2027/02/10",
        "2027-02-30",
        "",
        None,
    ],
)
def test_create_attendance_rejects_invalid_dates(attendance_date):
    with pytest.raises(ValidationError):
        AttendanceService._validate_date(attendance_date)


def test_validate_date_accepts_date_object():
    value = date(2027, 2, 10)

    assert AttendanceService._validate_date(value) == value


def test_create_attendance_rejects_nonexistent_enrollment(monkeypatch):
    monkeypatch.setattr(
        AttendanceService,
        "_get_enrollment",
        lambda enrollment_id: (
            None
            if (_ for _ in ()).throw(
                NotFoundError("Enrollment not found")
            )
            else None
        ),
    )

    with pytest.raises(NotFoundError):
        AttendanceService.create_attendance(
            999, "2027-02-10", "present"
        )


def test_create_attendance_rejects_duplicate(monkeypatch):
    monkeypatch.setattr(
        AttendanceService,
        "_get_enrollment",
        lambda enrollment_id: {"id": enrollment_id},
    )
    monkeypatch.setattr(
        AttendanceRepository,
        "find_by_enrollment_and_date",
        lambda enrollment_id, attendance_date: {"id": 5},
    )

    with pytest.raises(ConflictError):
        AttendanceService.create_attendance(
            1, "2027-02-10", "present"
        )


def test_get_nonexistent_attendance(monkeypatch):
    monkeypatch.setattr(
        AttendanceRepository,
        "find_by_id",
        lambda attendance_id: None,
    )

    with pytest.raises(NotFoundError):
        AttendanceService.get_attendance(999)


def test_update_nonexistent_attendance(monkeypatch):
    monkeypatch.setattr(
        AttendanceRepository,
        "find_by_id",
        lambda attendance_id: None,
    )

    with pytest.raises(NotFoundError):
        AttendanceService.update_attendance(
            999, 1, "2027-02-10", "present"
        )


def test_update_attendance_rejects_duplicate(monkeypatch):
    monkeypatch.setattr(
        AttendanceService,
        "get_attendance",
        lambda attendance_id: {"id": attendance_id},
    )
    monkeypatch.setattr(
        AttendanceService,
        "_get_enrollment",
        lambda enrollment_id: {"id": enrollment_id},
    )
    monkeypatch.setattr(
        AttendanceRepository,
        "find_by_enrollment_and_date",
        lambda enrollment_id, attendance_date: {"id": 20},
    )

    with pytest.raises(ConflictError):
        AttendanceService.update_attendance(
            10, 1, "2027-02-10", "present"
        )


def test_update_attendance_success(monkeypatch):
    updated = {
        "id": 10,
        "enrollment_id": 1,
        "attendance_date": date(2027, 2, 10),
        "status": "late",
    }

    monkeypatch.setattr(
        AttendanceService,
        "get_attendance",
        lambda attendance_id: {"id": attendance_id},
    )
    monkeypatch.setattr(
        AttendanceService,
        "_get_enrollment",
        lambda enrollment_id: {"id": enrollment_id},
    )
    monkeypatch.setattr(
        AttendanceRepository,
        "find_by_enrollment_and_date",
        lambda enrollment_id, attendance_date: None,
    )
    monkeypatch.setattr(
        AttendanceRepository,
        "update",
        lambda **kwargs: 1,
    )

    # Return the updated record on the second lookup.
    calls = {"count": 0}

    def get_record(attendance_id):
        calls["count"] += 1
        return {"id": attendance_id} if calls["count"] == 1 else updated

    monkeypatch.setattr(
        AttendanceService, "get_attendance", get_record
    )

    result = AttendanceService.update_attendance(
        10, 1, "2027-02-10", "late"
    )

    assert result == updated


def test_delete_attendance_success(monkeypatch):
    monkeypatch.setattr(
        AttendanceService,
        "get_attendance",
        lambda attendance_id: {"id": attendance_id},
    )

    deleted = []
    monkeypatch.setattr(
        AttendanceRepository,
        "delete",
        lambda attendance_id: deleted.append(attendance_id),
    )

    assert AttendanceService.delete_attendance(10) is True
    assert deleted == [10]


def test_list_attendance_validates_date_range():
    with pytest.raises(ValidationError):
        AttendanceService.list_attendance(
            start_date="2027-02-20",
            end_date="2027-02-10",
        )


def test_count_by_status_validates_date_range():
    with pytest.raises(ValidationError):
        AttendanceService.count_by_status(
            start_date="2027-02-20",
            end_date="2027-02-10",
        )
