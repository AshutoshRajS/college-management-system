
from datetime import date, datetime
from itertools import combinations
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


# ==========================================
# Fixtures
# ==========================================


@pytest.fixture
def department_id():
    code = f"T{uuid4().hex[:8].upper()}"

    department_id = DepartmentRepository.create(
        name=f"Test Department {code}",
        code=code
    )

    try:
        yield department_id
    finally:
        DepartmentRepository.delete(department_id)


@pytest.fixture
def student_factory(department_id):
    student_ids = []

    def create():
        student_id = StudentRepository.create(
            name="Test Enrollment Student",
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
            name="Test Enrollment Course",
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
            name=f"Test-{uuid4().hex[:10]}",
            start_date=date(2027, 1, 1),
            end_date=date(2027, 6, 30)
        )

        semester_ids.append(semester_id)

        return semester_id

    yield create

    for semester_id in reversed(semester_ids):
        SemesterRepository.delete(semester_id)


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
def enrollment_factory(
    student_factory,
    course_factory,
    semester_factory
):
    enrollment_ids = []

    def create(**payload):
        enrollment_id = EnrollmentRepository.create(
            **payload
        )

        enrollment_ids.append(enrollment_id)

        return enrollment_id

    yield create

    for enrollment_id in reversed(enrollment_ids):
        EnrollmentRepository.delete(enrollment_id)


@pytest.fixture
def created_enrollment(
    enrollment_payload,
    enrollment_factory
):
    return enrollment_factory(
        **enrollment_payload
    )


# ==========================================
# Basic CRUD operations
# ==========================================


def test_create_and_read_enrollment(
    created_enrollment,
    enrollment_payload
):
    enrollment = EnrollmentRepository.find_by_id(
        created_enrollment
    )

    assert created_enrollment > 0
    assert enrollment is not None

    assert enrollment["id"] == created_enrollment

    for field, value in enrollment_payload.items():
        assert enrollment[field] == value


def test_find_all_enrollments(created_enrollment):
    enrollments = EnrollmentRepository.find_all()

    assert isinstance(enrollments, list)

    assert any(
        enrollment["id"] == created_enrollment
        for enrollment in enrollments
    )


def test_find_nonexistent_enrollment():
    assert EnrollmentRepository.find_by_id(-1) is None


def test_enrollment_exists(created_enrollment):
    assert EnrollmentRepository.exists(
        created_enrollment
    ) is True


def test_enrollment_does_not_exist():
    assert EnrollmentRepository.exists(-1) is False


def test_update_enrollment(
    created_enrollment,
    enrollment_payload,
    course_factory
):
    updated_payload = {
        **enrollment_payload,
        "course_id": course_factory()
    }

    affected_rows = EnrollmentRepository.update(
        enrollment_id=created_enrollment,
        **updated_payload
    )

    assert affected_rows == 1

    enrollment = EnrollmentRepository.find_by_id(
        created_enrollment
    )

    for field, value in updated_payload.items():
        assert enrollment[field] == value


def test_update_nonexistent_enrollment(
    enrollment_payload
):
    affected_rows = EnrollmentRepository.update(
        enrollment_id=-1,
        **enrollment_payload
    )

    assert affected_rows == 0


def test_update_unchanged_enrollment(
    created_enrollment,
    enrollment_payload
):
    affected_rows = EnrollmentRepository.update(
        enrollment_id=created_enrollment,
        **enrollment_payload
    )

    assert affected_rows == 0

    assert EnrollmentRepository.exists(
        created_enrollment
    )


def test_delete_enrollment(created_enrollment):
    affected_rows = EnrollmentRepository.delete(
        created_enrollment
    )

    assert affected_rows == 1

    assert EnrollmentRepository.find_by_id(
        created_enrollment
    ) is None


def test_delete_nonexistent_enrollment():
    assert EnrollmentRepository.delete(-1) == 0


def test_count_enrollments(
    enrollment_payload,
    enrollment_factory
):
    initial_count = EnrollmentRepository.count()

    enrollment_id = enrollment_factory(
        **enrollment_payload
    )

    assert EnrollmentRepository.count() == (
        initial_count + 1
    )

    EnrollmentRepository.delete(enrollment_id)

    assert EnrollmentRepository.count() == (
        initial_count
    )


# ==========================================
# Joined data
# ==========================================


def test_enrollment_student_join(
    created_enrollment,
    enrollment_payload
):
    enrollment = EnrollmentRepository.find_by_id(
        created_enrollment
    )

    student = StudentRepository.find_by_id(
        enrollment_payload["student_id"]
    )

    assert enrollment["student_name"] == (
        student["name"]
    )

    assert enrollment["student_email"] == (
        student["email"]
    )


def test_enrollment_course_join(
    created_enrollment,
    enrollment_payload
):
    enrollment = EnrollmentRepository.find_by_id(
        created_enrollment
    )

    course = CourseRepository.find_by_id(
        enrollment_payload["course_id"]
    )

    assert enrollment["course_code"] == course["code"]
    assert enrollment["course_name"] == course["name"]
    assert enrollment["credits"] == course["credits"]


def test_enrollment_semester_join(
    created_enrollment,
    enrollment_payload
):
    enrollment = EnrollmentRepository.find_by_id(
        created_enrollment
    )

    semester = SemesterRepository.find_by_id(
        enrollment_payload["semester_id"]
    )

    assert enrollment["semester_name"] == (
        semester["name"]
    )


def test_enrollment_timestamp(created_enrollment):
    enrollment = EnrollmentRepository.find_by_id(
        created_enrollment
    )

    assert isinstance(
        enrollment["enrolled_at"],
        datetime
    )


def test_enrollment_ordering(created_enrollment):
    enrollments = EnrollmentRepository.find_all()

    ordering_keys = [
        (
            enrollment["enrolled_at"],
            enrollment["id"]
        )
        for enrollment in enrollments
    ]

    assert ordering_keys == sorted(
        ordering_keys,
        reverse=True
    )


# ==========================================
# Composite lookup
# ==========================================


def test_find_by_combination(
    created_enrollment,
    enrollment_payload
):
    enrollment = (
        EnrollmentRepository.find_by_combination(
            **enrollment_payload
        )
    )

    assert enrollment is not None

    assert enrollment["id"] == created_enrollment


def test_find_nonexistent_combination(
    enrollment_payload
):
    enrollment_payload["student_id"] = -1

    enrollment = (
        EnrollmentRepository.find_by_combination(
            **enrollment_payload
        )
    )

    assert enrollment is None


# ==========================================
# Dynamic filtering
# ==========================================


FILTER_FIELDS = (
    "student_id",
    "course_id",
    "semester_id"
)

FILTER_COMBINATIONS = [
    fields
    for size in range(1, 4)
    for fields in combinations(FILTER_FIELDS, size)
]


@pytest.mark.parametrize(
    "fields",
    FILTER_COMBINATIONS
)
def test_filter_enrollments(
    created_enrollment,
    enrollment_payload,
    enrollment_factory,
    student_factory,
    course_factory,
    semester_factory,
    fields
):
    factories = {
        "student_id": student_factory,
        "course_id": course_factory,
        "semester_id": semester_factory
    }

    excluded_ids = []

    # Create records differing in exactly one filter.
    # Each must be excluded by the combined AND condition.
    for field in fields:
        other_payload = {
            **enrollment_payload,
            field: factories[field]()
        }

        excluded_ids.append(
            enrollment_factory(**other_payload)
        )

    filters = {
        field: enrollment_payload[field]
        for field in fields
    }

    enrollments = EnrollmentRepository.find_all(
        **filters
    )

    returned_ids = {
        enrollment["id"]
        for enrollment in enrollments
    }

    assert created_enrollment in returned_ids

    assert returned_ids.isdisjoint(excluded_ids)

    for enrollment in enrollments:
        for field, value in filters.items():
            assert enrollment[field] == value


@pytest.mark.parametrize(
    "field",
    FILTER_FIELDS
)
def test_filter_without_matching_records(field):
    enrollments = EnrollmentRepository.find_all(
        **{field: -1}
    )

    assert enrollments == []


# ==========================================
# Composite uniqueness
# ==========================================


def test_duplicate_enrollment(
    created_enrollment,
    enrollment_payload,
    enrollment_factory
):
    with pytest.raises(ConflictError):
        enrollment_factory(
            **enrollment_payload
        )


def test_same_student_different_course(
    created_enrollment,
    enrollment_payload,
    enrollment_factory,
    course_factory
):
    second_id = enrollment_factory(
        **{
            **enrollment_payload,
            "course_id": course_factory()
        }
    )

    assert second_id != created_enrollment


def test_same_student_different_semester(
    created_enrollment,
    enrollment_payload,
    enrollment_factory,
    semester_factory
):
    second_id = enrollment_factory(
        **{
            **enrollment_payload,
            "semester_id": semester_factory()
        }
    )

    assert second_id != created_enrollment


def test_different_student_same_course_and_semester(
    created_enrollment,
    enrollment_payload,
    enrollment_factory,
    student_factory
):
    second_id = enrollment_factory(
        **{
            **enrollment_payload,
            "student_id": student_factory()
        }
    )

    assert second_id != created_enrollment


def test_update_duplicate_enrollment(
    created_enrollment,
    enrollment_payload,
    enrollment_factory,
    course_factory
):
    second_payload = {
        **enrollment_payload,
        "course_id": course_factory()
    }

    second_id = enrollment_factory(
        **second_payload
    )

    with pytest.raises(ConflictError):
        EnrollmentRepository.update(
            enrollment_id=second_id,
            **enrollment_payload
        )

    # Verify that the failed update was rolled back.
    enrollment = EnrollmentRepository.find_by_id(
        second_id
    )

    for field, value in second_payload.items():
        assert enrollment[field] == value


# ==========================================
# Foreign key integrity
# ==========================================


@pytest.mark.parametrize(
    "field",
    FILTER_FIELDS
)
def test_create_with_invalid_foreign_key(
    enrollment_payload,
    enrollment_factory,
    field
):
    enrollment_payload[field] = -1

    with pytest.raises(ConflictError):
        enrollment_factory(
            **enrollment_payload
        )


@pytest.mark.parametrize(
    "field",
    FILTER_FIELDS
)
def test_update_with_invalid_foreign_key(
    created_enrollment,
    enrollment_payload,
    field
):
    invalid_payload = {
        **enrollment_payload,
        field: -1
    }

    with pytest.raises(ConflictError):
        EnrollmentRepository.update(
            enrollment_id=created_enrollment,
            **invalid_payload
        )

    enrollment = EnrollmentRepository.find_by_id(
        created_enrollment
    )

    # Original data must remain unchanged.
    for key, value in enrollment_payload.items():
        assert enrollment[key] == value
