
from decimal import Decimal

import pytest

from app.services.result_service import ResultService
from app.repositories.result_repository import ResultRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.exceptions import ValidationError, NotFoundError


# ---------------------------------------------------------
# Fixtures and helpers
# ---------------------------------------------------------

@pytest.fixture
def sample_result():
    return {
        "id": 1,
        "enrollment_id": 10,
        "exam_type": "midterm",
        "marks": Decimal("75.00"),
        "max_marks": Decimal("100.00"),
    }


@pytest.fixture
def mock_enrollment(monkeypatch):
    """Mock an existing enrollment."""

    monkeypatch.setattr(
        EnrollmentRepository,
        "find_by_id",
        lambda enrollment_id: {
            "id": enrollment_id,
            "student_id": 1,
            "course_id": 1,
            "semester_id": 1,
        },
    )


# ---------------------------------------------------------
# ID validation tests
# ---------------------------------------------------------

@pytest.mark.parametrize("invalid_id", [
    0,
    -1,
    "1",
    1.5,
    None,
    True,
])
def test_get_result_by_id_rejects_invalid_id(invalid_id):
    with pytest.raises(ValidationError):
        ResultService.get_result_by_id(invalid_id)


@pytest.mark.parametrize("invalid_id", [
    0,
    -1,
    "10",
    1.5,
    True,
])
def test_create_result_rejects_invalid_enrollment_id(
    invalid_id,
):
    with pytest.raises(ValidationError):
        ResultService.create_result(
            enrollment_id=invalid_id,
            exam_type="midterm",
            marks=75,
            max_marks=100,
        )


# ---------------------------------------------------------
# Exam type validation tests
# ---------------------------------------------------------

@pytest.mark.parametrize("exam_type", [
    "assignment",
    "quiz",
    "midterm",
    "endterm",
])
def test_valid_exam_types(exam_type, monkeypatch, mock_enrollment):
    monkeypatch.setattr(
        ResultRepository,
        "create",
        lambda **kwargs: 1,
    )

    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: {"id": result_id, "exam_type": exam_type},
    )

    result = ResultService.create_result(
        enrollment_id=10,
        exam_type=exam_type,
        marks=75,
        max_marks=100,
    )

    assert result["exam_type"] == exam_type


@pytest.mark.parametrize("exam_type", [
    "final",
    "practical",
    "project",
    "",
    "invalid",
    None,
    123,
])
def test_invalid_exam_type_rejected(exam_type):
    with pytest.raises(ValidationError):
        ResultService.create_result(
            enrollment_id=10,
            exam_type=exam_type,
            marks=75,
            max_marks=100,
        )


def test_exam_type_is_case_insensitive(
    monkeypatch,
    mock_enrollment,
):
    captured = {}

    def mock_create(**kwargs):
        captured.update(kwargs)
        return 1

    monkeypatch.setattr(
        ResultRepository,
        "create",
        mock_create,
    )

    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: {
            "id": result_id,
            "exam_type": "midterm",
        },
    )

    ResultService.create_result(
        enrollment_id=10,
        exam_type="MIDTERM",
        marks=75,
        max_marks=100,
    )

    assert captured["exam_type"] == "midterm"


# ---------------------------------------------------------
# Marks validation tests
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "marks, max_marks",
    [
        (-1, 100),
        (101, 100),
        (75, 0),
        (75, -100),
        ("invalid", 100),
        (75, "invalid"),
        (True, 100),
        (75, False),
        ("NaN", 100),
        ("Infinity", 100),
        (75, "Infinity"),
        (10000, 10000),
        (75, 10000),
        (75.123, 100),
        (75, 100.123),
    ],
)
def test_invalid_marks_rejected(marks, max_marks):
    with pytest.raises(ValidationError):
        ResultService.create_result(
            enrollment_id=10,
            exam_type="midterm",
            marks=marks,
            max_marks=max_marks,
        )


@pytest.mark.parametrize(
    "marks, max_marks",
    [
        (0, 100),
        (75, 100),
        (100, 100),
        ("75.50", "100.00"),
        ("0.25", "1.00"),
        (9999.99, 9999.99),
    ],
)
def test_valid_marks_accepted(
    marks,
    max_marks,
    monkeypatch,
    mock_enrollment,
):
    monkeypatch.setattr(
        ResultRepository,
        "create",
        lambda **kwargs: 1,
    )

    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: {"id": result_id},
    )

    result = ResultService.create_result(
        enrollment_id=10,
        exam_type="midterm",
        marks=marks,
        max_marks=max_marks,
    )

    assert result["id"] == 1


def test_marks_are_passed_as_decimal(
    monkeypatch,
    mock_enrollment,
):
    captured = {}

    def mock_create(**kwargs):
        captured.update(kwargs)
        return 1

    monkeypatch.setattr(
        ResultRepository,
        "create",
        mock_create,
    )

    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: {"id": result_id},
    )

    ResultService.create_result(
        enrollment_id=10,
        exam_type="midterm",
        marks="75.50",
        max_marks="100.00",
    )

    assert isinstance(captured["marks"], Decimal)
    assert isinstance(captured["max_marks"], Decimal)

    assert captured["marks"] == Decimal("75.50")
    assert captured["max_marks"] == Decimal("100.00")


# ---------------------------------------------------------
# Enrollment validation tests
# ---------------------------------------------------------

def test_create_result_with_nonexistent_enrollment(monkeypatch):
    monkeypatch.setattr(
        EnrollmentRepository,
        "find_by_id",
        lambda enrollment_id: None,
    )

    with pytest.raises(ValidationError):
        ResultService.create_result(
            enrollment_id=999,
            exam_type="midterm",
            marks=75,
            max_marks=100,
        )


def test_get_results_by_enrollment_with_invalid_id():
    with pytest.raises(ValidationError):
        ResultService.get_results_by_enrollment(-1)


def test_get_results_by_enrollment_with_nonexistent_enrollment(
    monkeypatch,
):
    monkeypatch.setattr(
        EnrollmentRepository,
        "find_by_id",
        lambda enrollment_id: None,
    )

    with pytest.raises(ValidationError):
        ResultService.get_results_by_enrollment(999)


# ---------------------------------------------------------
# Read operation tests
# ---------------------------------------------------------

def test_get_all_results(monkeypatch, sample_result):
    monkeypatch.setattr(
        ResultRepository,
        "find_all",
        lambda **kwargs: [sample_result],
    )

    results = ResultService.get_all_results()

    assert len(results) == 1
    assert results[0]["id"] == 1


def test_get_result_by_id(monkeypatch, sample_result):
    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: sample_result,
    )

    result = ResultService.get_result_by_id(1)

    assert result["id"] == 1


def test_get_nonexistent_result(monkeypatch):
    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: None,
    )

    with pytest.raises(NotFoundError):
        ResultService.get_result_by_id(999)


def test_get_results_by_enrollment(
    monkeypatch,
    sample_result,
    mock_enrollment,
):
    monkeypatch.setattr(
        ResultRepository,
        "find_by_enrollment",
        lambda enrollment_id: [sample_result],
    )

    results = ResultService.get_results_by_enrollment(10)

    assert len(results) == 1
    assert results[0]["enrollment_id"] == 10


# ---------------------------------------------------------
# Filter tests
# ---------------------------------------------------------

def test_get_all_results_with_filters(
    monkeypatch,
    sample_result,
):
    captured = {}

    def mock_find_all(**kwargs):
        captured.update(kwargs)
        return [sample_result]

    monkeypatch.setattr(
        ResultRepository,
        "find_all",
        mock_find_all,
    )

    ResultService.get_all_results(
        enrollment_id=10,
        student_id=20,
        course_id=30,
        semester_id=40,
        exam_type="midterm",
    )

    assert captured == {
        "enrollment_id": 10,
        "student_id": 20,
        "course_id": 30,
        "semester_id": 40,
        "exam_type": "midterm",
    }


@pytest.mark.parametrize(
    "filter_name",
    [
        "enrollment_id",
        "student_id",
        "course_id",
        "semester_id",
    ],
)
def test_get_all_results_rejects_invalid_filter_id(filter_name):
    filters = {filter_name: -1}

    with pytest.raises(ValidationError):
        ResultService.get_all_results(**filters)


def test_get_all_results_rejects_invalid_exam_type():
    with pytest.raises(ValidationError):
        ResultService.get_all_results(exam_type="practical")


# ---------------------------------------------------------
# Create operation tests
# ---------------------------------------------------------

def test_create_result_success(
    monkeypatch,
    mock_enrollment,
):
    captured = {}

    def mock_create(**kwargs):
        captured.update(kwargs)
        return 5

    monkeypatch.setattr(
        ResultRepository,
        "create",
        mock_create,
    )

    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: {
            "id": result_id,
            "enrollment_id": 10,
            "exam_type": "midterm",
            "marks": Decimal("75.00"),
            "max_marks": Decimal("100.00"),
        },
    )

    result = ResultService.create_result(
        enrollment_id=10,
        exam_type="midterm",
        marks=75,
        max_marks=100,
    )

    assert result["id"] == 5
    assert captured["enrollment_id"] == 10
    assert captured["exam_type"] == "midterm"


# ---------------------------------------------------------
# Update operation tests
# ---------------------------------------------------------

def test_update_result_success(
    monkeypatch,
    mock_enrollment,
):
    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: {
            "id": result_id,
            "enrollment_id": 10,
            "exam_type": "midterm",
        },
    )

    captured = {}

    def mock_update(**kwargs):
        captured.update(kwargs)
        return 1

    monkeypatch.setattr(
        ResultRepository,
        "update",
        mock_update,
    )

    result = ResultService.update_result(
        result_id=1,
        enrollment_id=10,
        exam_type="endterm",
        marks=85,
        max_marks=100,
    )

    assert result["id"] == 1
    assert captured["exam_type"] == "endterm"


def test_update_nonexistent_result(monkeypatch):
    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: None,
    )

    with pytest.raises(NotFoundError):
        ResultService.update_result(
            result_id=999,
            enrollment_id=10,
            exam_type="midterm",
            marks=75,
            max_marks=100,
        )


def test_update_result_with_unchanged_values(
    monkeypatch,
    mock_enrollment,
):
    existing_result = {
        "id": 1,
        "enrollment_id": 10,
        "exam_type": "midterm",
        "marks": Decimal("75.00"),
        "max_marks": Decimal("100.00"),
    }

    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: existing_result,
    )

    # MySQL may return 0 when no values actually change.
    monkeypatch.setattr(
        ResultRepository,
        "update",
        lambda **kwargs: 0,
    )

    result = ResultService.update_result(
        result_id=1,
        enrollment_id=10,
        exam_type="midterm",
        marks=75,
        max_marks=100,
    )

    assert result["id"] == 1


# ---------------------------------------------------------
# Delete operation tests
# ---------------------------------------------------------

def test_delete_result_success(monkeypatch, sample_result):
    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: sample_result,
    )

    monkeypatch.setattr(
        ResultRepository,
        "delete",
        lambda result_id: 1,
    )

    result = ResultService.delete_result(1)

    assert result is True


def test_delete_nonexistent_result(monkeypatch):
    monkeypatch.setattr(
        ResultRepository,
        "find_by_id",
        lambda result_id: None,
    )

    with pytest.raises(NotFoundError):
        ResultService.delete_result(999)
