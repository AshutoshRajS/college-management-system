
from datetime import date, datetime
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
from app.repositories.attendance_repository import (
    AttendanceRepository
)


# ==========================================
# Fixtures
# ==========================================

@pytest.fixture
def department_id():
    code = f"T{uuid4().hex[:8].upper()}"

    department_id = DepartmentRepository.create(
        name=f"Attendance Department {code}",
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
            name="Attendance Test Student",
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
            name="Attendance Test Course",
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
            name=f"Attendance-{uuid4().hex[:10]}",
            start_date=date(2027, 1, 1),
            end_date=date(2027, 6, 30)
        )

        semester_ids.append(semester_id)
        return semester_id

    yield create

    for semester_id in reversed(semester_ids):
        SemesterRepository.delete(semester_id)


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
def attendance_factory(enrollment_factory):
    attendance_ids = []

    def create(**payload):
        attendance_id = AttendanceRepository.create(
            **payload
        )

        attendance_ids.append(attendance_id)
        return attendance_id

    yield create

    for attendance_id in reversed(attendance_ids):
        AttendanceRepository.delete(attendance_id)


@pytest.fixture
def attendance_payload(
    enrollment_factory,
    enrollment_payload
):
    return {
        "enrollment_id": enrollment_factory(
            **enrollment_payload
        ),
        "attendance_date": date(2027, 2, 10),
        "status": "present"
    }


@pytest.fixture
def created_attendance(
    attendance_payload,
    attendance_factory
):
    return attendance_factory(**attendance_payload)


# ==========================================
# Basic CRUD operations
# ==========================================

def test_create_and_read_attendance(
    created_attendance,
    attendance_payload
):
    attendance = AttendanceRepository.find_by_id(
        created_attendance
    )

    assert created_attendance > 0
    assert attendance is not None
    assert attendance["id"] == created_attendance

    for field, value in attendance_payload.items():
        assert attendance[field] == value


def test_find_all_attendance(created_attendance):
    records = AttendanceRepository.find_all()

    assert isinstance(records, list)

    assert any(
        record["id"] == created_attendance
        for record in records
    )


def test_find_nonexistent_attendance():
    assert AttendanceRepository.find_by_id(-1) is None


def test_attendance_exists(created_attendance):
    assert AttendanceRepository.exists(
        created_attendance
    ) is True


def test_attendance_does_not_exist():
    assert AttendanceRepository.exists(-1) is False


def test_update_attendance(
    created_attendance,
    attendance_payload
):
    updated_date = date(2027, 2, 11)

    affected_rows = AttendanceRepository.update(
        attendance_id=created_attendance,
        enrollment_id=attendance_payload["enrollment_id"],
        attendance_date=updated_date,
        status="absent"
    )

    assert affected_rows == 1

    attendance = AttendanceRepository.find_by_id(
        created_attendance
    )

    assert attendance["attendance_date"] == updated_date
    assert attendance["status"] == "absent"


def test_update_nonexistent_attendance(
    attendance_payload
):
    affected_rows = AttendanceRepository.update(
        attendance_id=-1,
        **attendance_payload
    )

    assert affected_rows == 0


def test_update_unchanged_attendance(
    created_attendance,
    attendance_payload
):
    affected_rows = AttendanceRepository.update(
        attendance_id=created_attendance,
        **attendance_payload
    )

    assert affected_rows == 0

    assert AttendanceRepository.exists(
        created_attendance
    )


def test_delete_attendance(created_attendance):
    affected_rows = AttendanceRepository.delete(
        created_attendance
    )

    assert affected_rows == 1

    assert AttendanceRepository.find_by_id(
        created_attendance
    ) is None


def test_delete_nonexistent_attendance():
    assert AttendanceRepository.delete(-1) == 0


def test_count_attendance(
    attendance_payload,
    attendance_factory
):
    initial_count = AttendanceRepository.count()

    attendance_id = attendance_factory(
        **attendance_payload
    )

    assert AttendanceRepository.count() == initial_count + 1

    AttendanceRepository.delete(attendance_id)

    assert AttendanceRepository.count() == initial_count


# ==========================================
# Joined data
# ==========================================

def test_attendance_student_join(
    created_attendance,
    attendance_payload,
    enrollment_payload
):
    attendance = AttendanceRepository.find_by_id(
        created_attendance
    )

    student = StudentRepository.find_by_id(
        enrollment_payload["student_id"]
    )

    assert attendance["student_id"] == student["id"]
    assert attendance["student_name"] == student["name"]
    assert attendance["student_email"] == student["email"]


def test_attendance_course_join(
    created_attendance,
    attendance_payload,
    enrollment_payload
):
    attendance = AttendanceRepository.find_by_id(
        created_attendance
    )

    course = CourseRepository.find_by_id(
        enrollment_payload["course_id"]
    )

    assert attendance["course_id"] == course["id"]
    assert attendance["course_code"] == course["code"]
    assert attendance["course_name"] == course["name"]


def test_attendance_semester_join(
    created_attendance,
    enrollment_payload
):
    attendance = AttendanceRepository.find_by_id(
        created_attendance
    )

    semester = SemesterRepository.find_by_id(
        enrollment_payload["semester_id"]
    )

    assert attendance["semester_id"] == semester["id"]
    assert attendance["semester_name"] == semester["name"]


def test_attendance_created_at(
    created_attendance
):
    attendance = AttendanceRepository.find_by_id(
        created_attendance
    )

    assert isinstance(
        attendance["created_at"],
        datetime
    )


def test_attendance_date_type(created_attendance):
    attendance = AttendanceRepository.find_by_id(
        created_attendance
    )

    assert isinstance(
        attendance["attendance_date"],
        date
    )


def test_attendance_ordering(created_attendance):
    records = AttendanceRepository.find_all()

    ordering_keys = [
        (record["attendance_date"], record["id"])
        for record in records
    ]

    assert ordering_keys == sorted(
        ordering_keys,
        reverse=True
    )


# ==========================================
# Composite lookup
# ==========================================

def test_find_by_enrollment_and_date(
    created_attendance,
    attendance_payload
):
    attendance = (
        AttendanceRepository.find_by_enrollment_and_date(
            enrollment_id=attendance_payload["enrollment_id"],
            attendance_date=attendance_payload["attendance_date"]
        )
    )

    assert attendance is not None
    assert attendance["id"] == created_attendance


def test_find_nonexistent_enrollment_and_date(
    attendance_payload
):
    attendance = (
        AttendanceRepository.find_by_enrollment_and_date(
            enrollment_id=attendance_payload["enrollment_id"],
            attendance_date=date(2027, 3, 1)
        )
    )

    assert attendance is None


# ==========================================
# Dynamic filtering
# ==========================================

def test_filter_by_enrollment(
    created_attendance,
    attendance_payload
):
    records = AttendanceRepository.find_all(
        enrollment_id=attendance_payload["enrollment_id"]
    )

    assert any(
        record["id"] == created_attendance
        for record in records
    )

    assert all(
        record["enrollment_id"] == attendance_payload["enrollment_id"]
        for record in records
    )


def test_filter_by_attendance_date(
    created_attendance,
    attendance_payload
):
    records = AttendanceRepository.find_all(
        attendance_date=attendance_payload["attendance_date"]
    )

    assert any(
        record["id"] == created_attendance
        for record in records
    )


def test_filter_by_status(created_attendance):
    records = AttendanceRepository.find_all(
        status="present"
    )

    assert any(
        record["id"] == created_attendance
        for record in records
    )

    assert all(
        record["status"] == "present"
        for record in records
    )


def test_filter_by_student(
    created_attendance,
    enrollment_payload
):
    records = AttendanceRepository.find_all(
        student_id=enrollment_payload["student_id"]
    )

    assert any(
        record["id"] == created_attendance
        for record in records
    )


def test_filter_by_course(
    created_attendance,
    enrollment_payload
):
    records = AttendanceRepository.find_all(
        course_id=enrollment_payload["course_id"]
    )

    assert any(
        record["id"] == created_attendance
        for record in records
    )


def test_filter_by_semester(
    created_attendance,
    enrollment_payload
):
    records = AttendanceRepository.find_all(
        semester_id=enrollment_payload["semester_id"]
    )

    assert any(
        record["id"] == created_attendance
        for record in records
    )


def test_filter_by_date_range(
    created_attendance,
    attendance_payload
):
    records = AttendanceRepository.find_all(
        start_date=date(2027, 2, 1),
        end_date=date(2027, 2, 28)
    )

    assert any(
        record["id"] == created_attendance
        for record in records
    )


def test_filter_without_matching_records():
    records = AttendanceRepository.find_all(
        enrollment_id=-1
    )

    assert records == []


def test_combined_filters(
    created_attendance,
    attendance_payload
):
    records = AttendanceRepository.find_all(
        enrollment_id=attendance_payload["enrollment_id"],
        attendance_date=attendance_payload["attendance_date"],
        status=attendance_payload["status"]
    )

    assert any(
        record["id"] == created_attendance
        for record in records
    )


# ==========================================
# Composite uniqueness
# ==========================================

def test_duplicate_attendance_same_date(
    created_attendance,
    attendance_payload,
    attendance_factory
):
    with pytest.raises(ConflictError):
        attendance_factory(**attendance_payload)


def test_same_enrollment_different_date(
    attendance_payload,
    attendance_factory
):
    first_id = attendance_factory(**attendance_payload)

    second_payload = {
        **attendance_payload,
        "attendance_date": date(2027, 2, 11)
    }

    second_id = attendance_factory(**second_payload)

    assert first_id != second_id


def test_different_enrollment_same_date(
    attendance_payload,
    attendance_factory,
    enrollment_factory,
    student_factory,
    course_factory,
    semester_factory
):
    first_id = attendance_factory(**attendance_payload)

    second_enrollment_id = enrollment_factory(
        student_id=student_factory(),
        course_id=course_factory(),
        semester_id=semester_factory()
    )

    second_id = attendance_factory(
        enrollment_id=second_enrollment_id,
        attendance_date=attendance_payload["attendance_date"],
        status="present"
    )

    assert first_id != second_id


def test_update_duplicate_attendance(
    attendance_payload,
    attendance_factory,
    enrollment_factory,
    student_factory,
    course_factory,
    semester_factory
):
    first_id = attendance_factory(**attendance_payload)

    second_enrollment_id = enrollment_factory(
        student_id=student_factory(),
        course_id=course_factory(),
        semester_id=semester_factory()
    )

    second_id = attendance_factory(
        enrollment_id=second_enrollment_id,
        attendance_date=attendance_payload["attendance_date"],
        status="absent"
    )

    with pytest.raises(ConflictError):
        AttendanceRepository.update(
            attendance_id=second_id,
            **attendance_payload
        )

    # A failed update must not modify the original record.
    attendance = AttendanceRepository.find_by_id(second_id)

    assert attendance["enrollment_id"] == second_enrollment_id
    assert attendance["status"] == "absent"


# ==========================================
# Foreign key integrity
# ==========================================

def test_create_with_invalid_enrollment(
    attendance_payload,
    attendance_factory
):
    attendance_payload["enrollment_id"] = -1

    with pytest.raises(ConflictError):
        attendance_factory(**attendance_payload)


def test_update_with_invalid_enrollment(
    created_attendance,
    attendance_payload
):
    with pytest.raises(ConflictError):
        AttendanceRepository.update(
            attendance_id=created_attendance,
            enrollment_id=-1,
            attendance_date=attendance_payload["attendance_date"],
            status=attendance_payload["status"]
        )

    attendance = AttendanceRepository.find_by_id(
        created_attendance
    )

    assert attendance["enrollment_id"] == (
        attendance_payload["enrollment_id"]
    )


def test_enrollment_cannot_be_deleted_with_attendance(
    created_attendance,
    attendance_payload
):
    with pytest.raises(ConflictError):
        EnrollmentRepository.delete(
            attendance_payload["enrollment_id"]
        )

    assert AttendanceRepository.exists(
        created_attendance
    )


# ==========================================
# Attendance statistics
# ==========================================

def test_count_by_status(
    attendance_payload,
    attendance_factory
):
    attendance_factory(**attendance_payload)

    attendance_factory(
        **{
            **attendance_payload,
            "attendance_date": date(2027, 2, 11),
            "status": "absent"
        }
    )

    attendance_factory(
        **{
            **attendance_payload,
            "attendance_date": date(2027, 2, 12),
            "status": "late"
        }
    )

    counts = AttendanceRepository.count_by_status(
        enrollment_id=attendance_payload["enrollment_id"]
    )

    assert counts == {
        "absent": 1,
        "late": 1,
        "present": 1
    }


def test_count_by_status_date_range(
    attendance_payload,
    attendance_factory
):
    attendance_factory(**attendance_payload)

    attendance_factory(
        **{
            **attendance_payload,
            "attendance_date": date(2027, 3, 10),
            "status": "absent"
        }
    )

    counts = AttendanceRepository.count_by_status(
        enrollment_id=attendance_payload["enrollment_id"],
        start_date=date(2027, 2, 1),
        end_date=date(2027, 2, 28)
    )

    assert counts == {"present": 1}
