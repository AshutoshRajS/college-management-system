
from datetime import datetime
from decimal import Decimal
from uuid import uuid4

import pytest

from app.exceptions import ConflictError

from app.repositories.department_repository import (
    DepartmentRepository
)
from app.repositories.student_repository import (
    StudentRepository
)
from app.repositories.course_repository import (
    CourseRepository
)
from app.repositories.semester_repository import (
    SemesterRepository
)
from app.repositories.enrollment_repository import (
    EnrollmentRepository
)
from app.repositories.result_repository import (
    ResultRepository
)


# ==========================================
# Fixtures
# ==========================================

@pytest.fixture
def department_id():
    code = f"T{uuid4().hex[:8].upper()}"

    department_id = DepartmentRepository.create(
        name=f"Result Department {code}",
        code=code
    )

    yield department_id

    DepartmentRepository.delete(department_id)


@pytest.fixture
def student_factory(department_id):
    student_ids = []

    def create():
        student_id = StudentRepository.create(
            name="Result Test Student",
            city="Patna",
            email=f"{uuid4().hex}@example.com",
            age=22,
            department_id=department_id
        )

        student_ids.append(student_id)
        return student_id

    yield create

    for student_id in reversed(student_ids):
        StudentRepository.delete(student_id)


@pytest.fixture
def course_factory(department_id):
    course_ids = []

    def create():
        course_id = CourseRepository.create(
            code=f"T{uuid4().hex[:10].upper()}",
            name="Result Test Course",
            credits=3,
            department_id=department_id
        )

        course_ids.append(course_id)
        return course_id

    yield create

    for course_id in reversed(course_ids):
        CourseRepository.delete(course_id)


@pytest.fixture
def semester_factory():
    semester_ids = []

    def create():
        semester_id = SemesterRepository.create(
            name=f"Result-{uuid4().hex[:10]}",
            start_date="2027-01-01",
            end_date="2027-06-30"
        )

        semester_ids.append(semester_id)
        return semester_id

    yield create

    for semester_id in reversed(semester_ids):
        SemesterRepository.delete(semester_id)


@pytest.fixture
def enrollment_factory(student_factory, course_factory, semester_factory):
    created_ids = []

    def _create(student_id, course_id, semester_id):
        enrollment_id = EnrollmentRepository.create(
            student_id=student_id,
            course_id=course_id,
            semester_id=semester_id,
        )
        created_ids.append(enrollment_id)
        return enrollment_id

    yield _create

    for enrollment_id in reversed(created_ids):
        EnrollmentRepository.delete(enrollment_id)

@pytest.fixture
def enrollment_payload(
    student_factory,
    course_factory,
    semester_factory
):
    return {
        "student_id": student_factory(),
        "course_id": course_factory(),
        "semester_id": semester_factory()
    }


@pytest.fixture
def result_factory(enrollment_factory):
    created_ids = []

    def _create(enrollment_id, exam_type="midterm",
                marks=75.00, max_marks=100.00):
        result_id = ResultRepository.create(
            enrollment_id=enrollment_id,
            exam_type=exam_type,
            marks=marks,
            max_marks=max_marks,
        )
        created_ids.append(result_id)
        return result_id

    yield _create

    for result_id in reversed(created_ids):
        ResultRepository.delete(result_id)


@pytest.fixture
def result_payload(
    enrollment_factory,
    enrollment_payload
):
    return {
        "enrollment_id": enrollment_factory(
            **enrollment_payload
        ),
        "exam_type": "midterm",
        "marks": Decimal("75.00"),
        "max_marks": Decimal("100.00")
    }


@pytest.fixture
def created_result(
    result_payload,
    result_factory
):
    return result_factory(**result_payload)


# ==========================================
# Basic CRUD operations
# ==========================================

def test_create_and_read_result(
    created_result,
    result_payload
):
    result = ResultRepository.find_by_id(
        created_result
    )

    assert created_result > 0
    assert result is not None
    assert result["id"] == created_result

    for field, value in result_payload.items():
        assert result[field] == value


def test_find_all_results(created_result):
    results = ResultRepository.find_all()

    assert isinstance(results, list)

    assert any(
        result["id"] == created_result
        for result in results
    )


def test_find_nonexistent_result():
    assert ResultRepository.find_by_id(-1) is None


def test_update_result(
    created_result,
    result_payload
):
    affected_rows = ResultRepository.update(
        result_id=created_result,
        enrollment_id=result_payload["enrollment_id"],
        exam_type="endterm",
        marks=Decimal("85.00"),
        max_marks=Decimal("100.00")
    )

    assert affected_rows == 1

    result = ResultRepository.find_by_id(
        created_result
    )

    assert result["exam_type"] == "endterm"
    assert result["marks"] == Decimal("85.00")
    assert result["max_marks"] == Decimal("100.00")


def test_update_nonexistent_result(result_payload):
    affected_rows = ResultRepository.update(
        result_id=-1,
        **result_payload
    )

    assert affected_rows == 0


def test_update_unchanged_result(
    created_result,
    result_payload
):
    affected_rows = ResultRepository.update(
        result_id=created_result,
        **result_payload
    )

    assert affected_rows == 0

    assert ResultRepository.find_by_id(
        created_result
    ) is not None


def test_delete_result(created_result):
    affected_rows = ResultRepository.delete(
        created_result
    )

    assert affected_rows == 1

    assert ResultRepository.find_by_id(
        created_result
    ) is None


def test_delete_nonexistent_result():
    assert ResultRepository.delete(-1) == 0


def test_count_results(
    result_payload,
    result_factory
):
    initial_count = ResultRepository.count()

    result_id = result_factory(**result_payload)

    assert ResultRepository.count() == initial_count + 1

    ResultRepository.delete(result_id)

    assert ResultRepository.count() == initial_count


# ==========================================
# Joined data
# ==========================================

def test_result_student_join(
    created_result,
    enrollment_payload
):
    result = ResultRepository.find_by_id(
        created_result
    )

    student = StudentRepository.find_by_id(
        enrollment_payload["student_id"]
    )

    assert result["student_id"] == student["id"]
    assert result["student_name"] == student["name"]
    assert result["student_email"] == student["email"]


def test_result_course_join(
    created_result,
    enrollment_payload
):
    result = ResultRepository.find_by_id(
        created_result
    )

    course = CourseRepository.find_by_id(
        enrollment_payload["course_id"]
    )

    assert result["course_id"] == course["id"]
    assert result["course_code"] == course["code"]
    assert result["course_name"] == course["name"]


def test_result_semester_join(
    created_result,
    enrollment_payload
):
    result = ResultRepository.find_by_id(
        created_result
    )

    semester = SemesterRepository.find_by_id(
        enrollment_payload["semester_id"]
    )

    assert result["semester_id"] == semester["id"]
    assert result["semester_name"] == semester["name"]


def test_result_created_at(created_result):
    result = ResultRepository.find_by_id(
        created_result
    )

    assert isinstance(
        result["created_at"],
        datetime
    )


# ==========================================
# Enrollment lookup
# ==========================================

def test_find_by_enrollment(
    created_result,
    result_payload
):
    results = ResultRepository.find_by_enrollment(
        result_payload["enrollment_id"]
    )

    assert any(
        result["id"] == created_result
        for result in results
    )

    assert all(
        result["enrollment_id"] == result_payload["enrollment_id"]
        for result in results
    )


def test_find_by_nonexistent_enrollment():
    results = ResultRepository.find_by_enrollment(-1)

    assert results == []


# ==========================================
# Dynamic filtering
# ==========================================

def test_filter_by_enrollment(
    created_result,
    result_payload
):
    results = ResultRepository.find_all(
        enrollment_id=result_payload["enrollment_id"]
    )

    assert any(
        result["id"] == created_result
        for result in results
    )

    assert all(
        result["enrollment_id"] == result_payload["enrollment_id"]
        for result in results
    )


def test_filter_by_student(
    created_result,
    enrollment_payload
):
    results = ResultRepository.find_all(
        student_id=enrollment_payload["student_id"]
    )

    assert any(
        result["id"] == created_result
        for result in results
    )


def test_filter_by_course(
    created_result,
    enrollment_payload
):
    results = ResultRepository.find_all(
        course_id=enrollment_payload["course_id"]
    )

    assert any(
        result["id"] == created_result
        for result in results
    )


def test_filter_by_semester(
    created_result,
    enrollment_payload
):
    results = ResultRepository.find_all(
        semester_id=enrollment_payload["semester_id"]
    )

    assert any(
        result["id"] == created_result
        for result in results
    )


def test_filter_by_exam_type(created_result):
    results = ResultRepository.find_all(
        exam_type="midterm"
    )

    assert any(
        result["id"] == created_result
        for result in results
    )

    assert all(
        result["exam_type"] == "midterm"
        for result in results
    )


def test_combined_filters(
    created_result,
    result_payload,
    enrollment_payload
):
    results = ResultRepository.find_all(
        enrollment_id=result_payload["enrollment_id"],
        student_id=enrollment_payload["student_id"],
        course_id=enrollment_payload["course_id"],
        semester_id=enrollment_payload["semester_id"],
        exam_type="midterm"
    )

    assert any(
        result["id"] == created_result
        for result in results
    )


def test_filter_without_matching_records():
    results = ResultRepository.find_all(
        enrollment_id=-1
    )

    assert results == []


# ==========================================
# Multiple results of same exam type
# ==========================================

def test_multiple_results_same_exam_type_allowed(
    result_payload,
    result_factory
):
    first_id = result_factory(**result_payload)

    second_payload = {
        **result_payload,
        "marks": Decimal("80.00")
    }

    second_id = result_factory(**second_payload)

    assert first_id != second_id

    results = ResultRepository.find_by_enrollment(
        result_payload["enrollment_id"]
    )

    matching_results = [
        result
        for result in results
        if result["exam_type"] == "midterm"
    ]

    assert len(matching_results) >= 2


def test_different_exam_types_same_enrollment(
    result_payload,
    result_factory
):
    first_id = result_factory(**result_payload)

    second_payload = {
        **result_payload,
        "exam_type": "endterm"
    }

    second_id = result_factory(**second_payload)

    assert first_id != second_id


# ==========================================
# Database constraint enforcement
# ==========================================

def test_create_with_invalid_enrollment(
    result_payload,
    result_factory
):
    result_payload["enrollment_id"] = -1

    with pytest.raises(ConflictError):
        result_factory(**result_payload)


@pytest.mark.parametrize(
    "marks,max_marks",
    [
        (Decimal("-1.00"), Decimal("100.00")),
        (Decimal("101.00"), Decimal("100.00")),
        (Decimal("50.00"), Decimal("0.00")),
    ]
)
def test_create_with_invalid_marks(
    result_payload,
    result_factory,
    marks,
    max_marks
):
    payload = {
        **result_payload,
        "marks": marks,
        "max_marks": max_marks
    }

    with pytest.raises(ConflictError):
        result_factory(**payload)


def test_update_with_invalid_marks(
    created_result,
    result_payload
):
    with pytest.raises(ConflictError):
        ResultRepository.update(
            result_id=created_result,
            enrollment_id=result_payload["enrollment_id"],
            exam_type="midterm",
            marks=Decimal("110.00"),
            max_marks=Decimal("100.00")
        )

    # Failed update must preserve the original record.
    result = ResultRepository.find_by_id(
        created_result
    )

    assert result["marks"] == Decimal("75.00")
    assert result["max_marks"] == Decimal("100.00")


def test_enrollment_cannot_be_deleted_with_results(
    created_result,
    result_payload
):
    with pytest.raises(ConflictError):
        EnrollmentRepository.delete(
            result_payload["enrollment_id"]
        )

    assert ResultRepository.find_by_id(
        created_result
    ) is not None
