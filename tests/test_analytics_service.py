
from decimal import Decimal

import pytest

from app.services.analytics_service import AnalyticsService
from app.repositories.analytics_repository import AnalyticsRepository
from app.exceptions import ValidationError, NotFoundError


# ==========================================
# Fixtures and sample data
# ==========================================

@pytest.fixture
def sample_overview():
    return {
        "total_students": 36,
        "total_courses": 35,
        "total_departments": 32,
        "total_enrollments": 13,
        "total_attendance_records": 10,
        "total_result_records": 8,
    }


@pytest.fixture
def sample_performance():
    return {
        "student_id": 10,
        "student_name": "Analytics Test Student",
        "total_assessments": 2,
        "total_marks": Decimal("85.00"),
        "maximum_marks": Decimal("150.00"),
    }


@pytest.fixture
def sample_attendance():
    return {
        "student_id": 10,
        "student_name": "Analytics Test Student",
        "total_records": 5,
        "present_count": 2,
        "absent_count": 1,
        "late_count": 1,
        "excused_count": 1,
        "attendance_percentage": Decimal("75.00"),
    }


# ==========================================
# ID validation tests
# ==========================================

@pytest.mark.parametrize("invalid_id", [
    0,
    -1,
    1.5,
    None,
    True,
    False,
    "",
    "0",
    "-1",
    "01",
    "1.5",
    "abc",
    " 1",
])
def test_get_student_performance_rejects_invalid_id(invalid_id):
    with pytest.raises(ValidationError):
        AnalyticsService.get_student_performance(invalid_id)


@pytest.mark.parametrize(
    "method_name",
    [
        "get_course_performance",
        "get_semester_performance",
        "get_student_attendance",
        "get_course_attendance",
    ],
)
@pytest.mark.parametrize("invalid_id", [
    0,
    -1,
    1.5,
    None,
    True,
    False,
    "abc",
])
def test_analytics_methods_reject_invalid_ids(
    method_name,
    invalid_id,
):
    method = getattr(AnalyticsService, method_name)

    with pytest.raises(ValidationError):
        method(invalid_id)


def test_numeric_string_id_is_converted_to_integer(monkeypatch):
    captured = {}

    def mock_get_performance(student_id):
        captured["student_id"] = student_id

        return {
            "student_id": student_id,
            "student_name": "Test Student",
            "total_assessments": 0,
            "total_marks": Decimal("0.00"),
            "maximum_marks": Decimal("0.00"),
        }

    monkeypatch.setattr(
        AnalyticsRepository,
        "get_student_performance",
        mock_get_performance,
    )

    result = AnalyticsService.get_student_performance("10")

    assert captured["student_id"] == 10
    assert result["student_id"] == 10


# ==========================================
# Institutional overview tests
# ==========================================

def test_get_overview(monkeypatch, sample_overview):
    monkeypatch.setattr(
        AnalyticsRepository,
        "get_overview",
        lambda: sample_overview,
    )

    overview = AnalyticsService.get_overview()

    assert overview == sample_overview
    assert overview["total_students"] == 36
    assert overview["total_courses"] == 35


# ==========================================
# Performance percentage calculation tests
# ==========================================

@pytest.mark.parametrize(
    "total_marks, maximum_marks, expected",
    [
        (Decimal("85.00"), Decimal("100.00"), Decimal("85.00")),
        (Decimal("85.00"), Decimal("150.00"), Decimal("56.67")),
        (Decimal("0.00"), Decimal("100.00"), Decimal("0.00")),
        (Decimal("100.00"), Decimal("100.00"), Decimal("100.00")),
        (Decimal("1.00"), Decimal("3.00"), Decimal("33.33")),
        (Decimal("2.00"), Decimal("3.00"), Decimal("66.67")),
    ],
)
def test_performance_percentage_calculation(
    total_marks,
    maximum_marks,
    expected,
):
    percentage = AnalyticsService._performance_percentage(
        total_marks,
        maximum_marks,
    )

    assert percentage == expected


def test_performance_percentage_with_zero_maximum():
    percentage = AnalyticsService._performance_percentage(
        Decimal("0.00"),
        Decimal("0.00"),
    )

    assert percentage is None


def test_performance_percentage_uses_weighted_totals():
    # Assignment: 40/50 = 80%
    # Midterm:    45/100 = 45%
    # Correct overall percentage = 85/150 = 56.67%
    percentage = AnalyticsService._performance_percentage(
        Decimal("85.00"),
        Decimal("150.00"),
    )

    assert percentage == Decimal("56.67")


# ==========================================
# Student performance tests
# ==========================================

def test_get_student_performance_success(
    monkeypatch,
    sample_performance,
):
    monkeypatch.setattr(
        AnalyticsRepository,
        "get_student_performance",
        lambda student_id: sample_performance,
    )

    performance = AnalyticsService.get_student_performance(10)

    assert performance["student_id"] == 10
    assert performance["total_assessments"] == 2
    assert performance["percentage"] == Decimal("56.67")


def test_get_student_performance_without_results(monkeypatch):
    empty_performance = {
        "student_id": 10,
        "student_name": "Aditya Das",
        "total_assessments": 0,
        "total_marks": Decimal("0.00"),
        "maximum_marks": Decimal("0.00"),
    }

    monkeypatch.setattr(
        AnalyticsRepository,
        "get_student_performance",
        lambda student_id: empty_performance,
    )

    performance = AnalyticsService.get_student_performance(10)

    assert performance["total_assessments"] == 0
    assert performance["total_marks"] == Decimal("0.00")
    assert performance["maximum_marks"] == Decimal("0.00")
    assert performance["percentage"] is None


def test_get_nonexistent_student_performance(monkeypatch):
    monkeypatch.setattr(
        AnalyticsRepository,
        "get_student_performance",
        lambda student_id: None,
    )

    with pytest.raises(NotFoundError):
        AnalyticsService.get_student_performance(999)


# ==========================================
# Course performance tests
# ==========================================

def test_get_course_performance_success(
    monkeypatch,
):
    sample = {
        "course_id": 5,
        "course_code": "CS101",
        "course_name": "Database Systems",
        "total_assessments": 2,
        "total_marks": Decimal("85.00"),
        "maximum_marks": Decimal("150.00"),
    }

    monkeypatch.setattr(
        AnalyticsRepository,
        "get_course_performance",
        lambda course_id: sample,
    )

    performance = AnalyticsService.get_course_performance(5)

    assert performance["course_id"] == 5
    assert performance["percentage"] == Decimal("56.67")


def test_get_nonexistent_course_performance(monkeypatch):
    monkeypatch.setattr(
        AnalyticsRepository,
        "get_course_performance",
        lambda course_id: None,
    )

    with pytest.raises(NotFoundError):
        AnalyticsService.get_course_performance(999)


# ==========================================
# Semester performance tests
# ==========================================

def test_get_semester_performance_success(monkeypatch):
    sample = {
        "semester_id": 3,
        "semester_name": "Semester 3",
        "total_assessments": 1,
        "total_marks": Decimal("75.00"),
        "maximum_marks": Decimal("100.00"),
    }

    monkeypatch.setattr(
        AnalyticsRepository,
        "get_semester_performance",
        lambda semester_id: sample,
    )

    performance = AnalyticsService.get_semester_performance(3)

    assert performance["semester_id"] == 3
    assert performance["percentage"] == Decimal("75.00")


def test_get_nonexistent_semester_performance(monkeypatch):
    monkeypatch.setattr(
        AnalyticsRepository,
        "get_semester_performance",
        lambda semester_id: None,
    )

    with pytest.raises(NotFoundError):
        AnalyticsService.get_semester_performance(999)


# ==========================================
# Attendance percentage calculation tests
# ==========================================

@pytest.mark.parametrize(
    "present, absent, late, expected",
    [
        (2, 1, 1, Decimal("75.00")),
        (10, 0, 0, Decimal("100.00")),
        (0, 10, 0, Decimal("0.00")),
        (0, 0, 5, Decimal("100.00")),
        (1, 2, 0, Decimal("33.33")),
        (0, 0, 0, None),
    ],
)
def test_attendance_percentage_calculation(
    present,
    absent,
    late,
    expected,
):
    percentage = AnalyticsService._attendance_percentage(
        present,
        absent,
        late,
    )

    assert percentage == expected


def test_attendance_percentage_excludes_excused_records():
    # Excused records are intentionally not part of the denominator.
    percentage = AnalyticsService._attendance_percentage(
        present=2,
        absent=1,
        late=1,
    )

    assert percentage == Decimal("75.00")


# ==========================================
# Student attendance tests
# ==========================================

def test_get_student_attendance_success(
    monkeypatch,
    sample_attendance,
):
    monkeypatch.setattr(
        AnalyticsRepository,
        "get_student_attendance",
        lambda student_id: sample_attendance,
    )

    attendance = AnalyticsService.get_student_attendance(10)

    assert attendance["student_id"] == 10
    assert attendance["present_count"] == 2
    assert attendance["absent_count"] == 1
    assert attendance["late_count"] == 1
    assert attendance["excused_count"] == 1
    assert attendance["attendance_percentage"] == Decimal("75.00")


def test_get_student_attendance_without_records(monkeypatch):
    sample = {
        "student_id": 10,
        "student_name": "Aditya Das",
        "total_records": 0,
        "present_count": 0,
        "absent_count": 0,
        "late_count": 0,
        "excused_count": 0,
        "attendance_percentage": None,
    }

    monkeypatch.setattr(
        AnalyticsRepository,
        "get_student_attendance",
        lambda student_id: sample,
    )

    attendance = AnalyticsService.get_student_attendance(10)

    assert attendance["total_records"] == 0
    assert attendance["attendance_percentage"] is None


def test_get_nonexistent_student_attendance(monkeypatch):
    monkeypatch.setattr(
        AnalyticsRepository,
        "get_student_attendance",
        lambda student_id: None,
    )

    with pytest.raises(NotFoundError):
        AnalyticsService.get_student_attendance(999)


# ==========================================
# Course attendance tests
# ==========================================

def test_get_course_attendance_success(monkeypatch):
    sample = {
        "course_id": 5,
        "course_code": "CS101",
        "course_name": "Database Systems",
        "total_records": 3,
        "present_count": 1,
        "absent_count": 1,
        "late_count": 0,
        "excused_count": 1,
        "attendance_percentage": Decimal("50.00"),
    }

    monkeypatch.setattr(
        AnalyticsRepository,
        "get_course_attendance",
        lambda course_id: sample,
    )

    attendance = AnalyticsService.get_course_attendance(5)

    assert attendance["course_id"] == 5
    assert attendance["attendance_percentage"] == Decimal("50.00")


def test_get_course_attendance_without_records(monkeypatch):
    sample = {
        "course_id": 5,
        "course_code": "CS101",
        "course_name": "Database Systems",
        "total_records": 0,
        "present_count": 0,
        "absent_count": 0,
        "late_count": 0,
        "excused_count": 0,
        "attendance_percentage": None,
    }

    monkeypatch.setattr(
        AnalyticsRepository,
        "get_course_attendance",
        lambda course_id: sample,
    )

    attendance = AnalyticsService.get_course_attendance(5)

    assert attendance["total_records"] == 0
    assert attendance["attendance_percentage"] is None


def test_get_nonexistent_course_attendance(monkeypatch):
    monkeypatch.setattr(
        AnalyticsRepository,
        "get_course_attendance",
        lambda course_id: None,
    )

    with pytest.raises(NotFoundError):
        AnalyticsService.get_course_attendance(999)
