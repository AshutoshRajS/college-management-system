
from uuid import uuid4
from datetime import date
from decimal import Decimal

import pytest

from app import create_app

from app.repositories.department_repository import DepartmentRepository
from app.repositories.student_repository import StudentRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.semester_repository import SemesterRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.result_repository import ResultRepository
from app.repositories.attendance_repository import AttendanceRepository


# ---------------------------------------------------------
# Fixtures
# ---------------------------------------------------------

@pytest.fixture
def client():
    app = create_app({"TESTING": True})

    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def analytics_setup():
    """Create temporary department, student, course and semester."""

    token = uuid4().hex[:8]

    department_id = DepartmentRepository.create(
        name=f"Analytics Test {token}",
        code=f"AT{token[:6]}".upper(),
    )

    student_id = None
    course_id = None
    semester_id = None

    try:
        student_id = StudentRepository.create(
            name="Analytics Test Student",
            city="Bhubaneswar",
            email=f"analytics-{token}@example.com",
            age=23,
            department_id=department_id,
        )

        course_id = CourseRepository.create(
            code=f"AT{token[:6]}".upper(),
            name="Analytics Test Course",
            credits=3,
            department_id=department_id,
        )

        semester_id = SemesterRepository.create(
            name=f"Analytics Semester {token}",
            start_date=date(2027, 1, 1),
            end_date=date(2027, 5, 31),
        )

        yield {
            "department_id": department_id,
            "student_id": student_id,
            "course_id": course_id,
            "semester_id": semester_id,
        }

    finally:
        # Dependent fixtures clean up enrollments and their
        # attendance/results before this fixture is torn down.

        if course_id is not None:
            CourseRepository.delete(course_id)

        if semester_id is not None:
            SemesterRepository.delete(semester_id)

        if student_id is not None:
            StudentRepository.delete(student_id)

        DepartmentRepository.delete(department_id)


@pytest.fixture
def analytics_enrollment(analytics_setup):
    """Create one enrollment for Analytics API tests."""

    enrollment_id = EnrollmentRepository.create(
        student_id=analytics_setup["student_id"],
        course_id=analytics_setup["course_id"],
        semester_id=analytics_setup["semester_id"],
    )

    yield enrollment_id

    EnrollmentRepository.delete(enrollment_id)


@pytest.fixture
def analytics_results(analytics_enrollment):
    """Create two results with different maximum marks."""

    result_ids = []

    try:
        result_ids.append(
            ResultRepository.create(
                enrollment_id=analytics_enrollment,
                exam_type="assignment",
                marks=Decimal("75.00"),
                max_marks=Decimal("100.00"),
            )
        )

        result_ids.append(
            ResultRepository.create(
                enrollment_id=analytics_enrollment,
                exam_type="quiz",
                marks=Decimal("18.00"),
                max_marks=Decimal("20.00"),
            )
        )

        yield result_ids

    finally:
        for result_id in reversed(result_ids):
            ResultRepository.delete(result_id)


@pytest.fixture
def analytics_attendance(analytics_enrollment):
    """
    Create one record for each attendance status.

    Expected attendance percentage:
        (present + late) / (present + absent + late) * 100

        (1 + 1) / (1 + 1 + 1) * 100 = 66.67%
    """

    records = [
        (date(2027, 2, 1), "present"),
        (date(2027, 2, 2), "absent"),
        (date(2027, 2, 3), "late"),
        (date(2027, 2, 4), "excused"),
    ]

    attendance_ids = []

    try:
        for attendance_date, status in records:
            attendance_id = AttendanceRepository.create(
                enrollment_id=analytics_enrollment,
                attendance_date=attendance_date,
                status=status,
            )

            attendance_ids.append(attendance_id)

        yield attendance_ids

    finally:
        for attendance_id in reversed(attendance_ids):
            AttendanceRepository.delete(attendance_id)


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

def assert_success(response, expected_status=200):
    assert response.status_code == expected_status

    body = response.get_json()

    assert body["status"] == "success"
    assert "message" in body
    assert "data" in body

    return body


def assert_error(response, expected_status):
    assert response.status_code == expected_status

    body = response.get_json()

    assert body["status"] == "error"
    assert "message" in body

    return body


# ---------------------------------------------------------
# GET /api/v1/analytics/overview
# ---------------------------------------------------------

def test_get_analytics_overview(client):
    response = client.get(
        "/api/v1/analytics/overview"
    )

    body = assert_success(response)

    overview = body["data"]

    expected_fields = {
        "total_students",
        "total_courses",
        "total_departments",
        "total_enrollments",
        "total_attendance_records",
        "total_result_records",
    }

    assert expected_fields.issubset(overview.keys())

    for field in expected_fields:
        assert isinstance(overview[field], int)
        assert overview[field] >= 0


def test_analytics_overview_reflects_created_records(
    client,
    analytics_setup,
    analytics_enrollment,
    analytics_results,
    analytics_attendance,
):
    response = client.get(
        "/api/v1/analytics/overview"
    )

    body = assert_success(response)

    overview = body["data"]

    # The records created by this test must be included
    # in the institution-wide totals.
    assert overview["total_students"] >= 1
    assert overview["total_courses"] >= 1
    assert overview["total_departments"] >= 1
    assert overview["total_enrollments"] >= 1
    assert overview["total_result_records"] >= 2
    assert overview["total_attendance_records"] >= 4


# ---------------------------------------------------------
# GET /api/v1/analytics/students/<student_id>/performance
# ---------------------------------------------------------

def test_get_student_performance(
    client,
    analytics_setup,
    analytics_results,
):
    student_id = analytics_setup["student_id"]

    response = client.get(
        f"/api/v1/analytics/students/{student_id}/performance"
    )

    body = assert_success(response)

    performance = body["data"]

    assert performance["student_id"] == student_id
    assert performance["student_name"] == "Analytics Test Student"

    assert performance["total_assessments"] == 2

    assert Decimal(str(performance["total_marks"])) == Decimal("93.00")
    assert Decimal(str(performance["maximum_marks"])) == Decimal("120.00")

    assert Decimal(str(performance["percentage"])) == Decimal("77.50")


def test_get_student_performance_without_results(
    client,
    analytics_setup,
    analytics_enrollment,
):
    student_id = analytics_setup["student_id"]

    response = client.get(
        f"/api/v1/analytics/students/{student_id}/performance"
    )

    body = assert_success(response)

    performance = body["data"]

    assert performance["student_id"] == student_id
    assert performance["total_assessments"] == 0

    assert Decimal(str(performance["total_marks"])) == Decimal("0.00")
    assert Decimal(str(performance["maximum_marks"])) == Decimal("0.00")

    assert performance["percentage"] is None


def test_get_nonexistent_student_performance(client):
    response = client.get(
        "/api/v1/analytics/students/999999999/performance"
    )

    assert_error(response, 404)


def test_get_student_performance_with_invalid_id(client):
    response = client.get(
        "/api/v1/analytics/students/0/performance"
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# GET /api/v1/analytics/courses/<course_id>/performance
# ---------------------------------------------------------

def test_get_course_performance(
    client,
    analytics_setup,
    analytics_results,
):
    course_id = analytics_setup["course_id"]

    response = client.get(
        f"/api/v1/analytics/courses/{course_id}/performance"
    )

    body = assert_success(response)

    performance = body["data"]

    assert performance["course_id"] == course_id
    assert performance["course_code"].startswith("AT")
    assert performance["course_name"] == "Analytics Test Course"

    assert performance["total_assessments"] == 2

    assert Decimal(str(performance["total_marks"])) == Decimal("93.00")
    assert Decimal(str(performance["maximum_marks"])) == Decimal("120.00")

    assert Decimal(str(performance["percentage"])) == Decimal("77.50")


def test_get_course_performance_without_results(
    client,
    analytics_setup,
    analytics_enrollment,
):
    course_id = analytics_setup["course_id"]

    response = client.get(
        f"/api/v1/analytics/courses/{course_id}/performance"
    )

    body = assert_success(response)

    performance = body["data"]

    assert performance["course_id"] == course_id
    assert performance["total_assessments"] == 0
    assert performance["percentage"] is None


def test_get_nonexistent_course_performance(client):
    response = client.get(
        "/api/v1/analytics/courses/999999999/performance"
    )

    assert_error(response, 404)


def test_get_course_performance_with_invalid_id(client):
    response = client.get(
        "/api/v1/analytics/courses/0/performance"
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# GET /api/v1/analytics/semesters/<semester_id>/performance
# ---------------------------------------------------------

def test_get_semester_performance(
    client,
    analytics_setup,
    analytics_results,
):
    semester_id = analytics_setup["semester_id"]

    response = client.get(
        f"/api/v1/analytics/semesters/{semester_id}/performance"
    )

    body = assert_success(response)

    performance = body["data"]

    assert performance["semester_id"] == semester_id
    assert performance["semester_name"].startswith("Analytics Semester")

    assert performance["total_assessments"] == 2

    assert Decimal(str(performance["total_marks"])) == Decimal("93.00")
    assert Decimal(str(performance["maximum_marks"])) == Decimal("120.00")

    assert Decimal(str(performance["percentage"])) == Decimal("77.50")


def test_get_semester_performance_without_results(
    client,
    analytics_setup,
    analytics_enrollment,
):
    semester_id = analytics_setup["semester_id"]

    response = client.get(
        f"/api/v1/analytics/semesters/{semester_id}/performance"
    )

    body = assert_success(response)

    performance = body["data"]

    assert performance["semester_id"] == semester_id
    assert performance["total_assessments"] == 0
    assert performance["percentage"] is None


def test_get_nonexistent_semester_performance(client):
    response = client.get(
        "/api/v1/analytics/semesters/999999999/performance"
    )

    assert_error(response, 404)


def test_get_semester_performance_with_invalid_id(client):
    response = client.get(
        "/api/v1/analytics/semesters/0/performance"
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# GET /api/v1/analytics/students/<student_id>/attendance
# ---------------------------------------------------------

def test_get_student_attendance(
    client,
    analytics_setup,
    analytics_attendance,
):
    student_id = analytics_setup["student_id"]

    response = client.get(
        f"/api/v1/analytics/students/{student_id}/attendance"
    )

    body = assert_success(response)

    attendance = body["data"]

    assert attendance["student_id"] == student_id
    assert attendance["student_name"] == "Analytics Test Student"

    assert attendance["total_records"] == 4
    assert attendance["present_count"] == 1
    assert attendance["absent_count"] == 1
    assert attendance["late_count"] == 1
    assert attendance["excused_count"] == 1

    assert Decimal(
        str(attendance["attendance_percentage"])
    ) == Decimal("66.67")


def test_get_student_attendance_without_records(
    client,
    analytics_setup,
    analytics_enrollment,
):
    student_id = analytics_setup["student_id"]

    response = client.get(
        f"/api/v1/analytics/students/{student_id}/attendance"
    )

    body = assert_success(response)

    attendance = body["data"]

    assert attendance["student_id"] == student_id
    assert attendance["total_records"] == 0

    assert attendance["present_count"] == 0
    assert attendance["absent_count"] == 0
    assert attendance["late_count"] == 0
    assert attendance["excused_count"] == 0

    assert attendance["attendance_percentage"] is None


def test_get_nonexistent_student_attendance(client):
    response = client.get(
        "/api/v1/analytics/students/999999999/attendance"
    )

    assert_error(response, 404)


def test_get_student_attendance_with_invalid_id(client):
    response = client.get(
        "/api/v1/analytics/students/0/attendance"
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# GET /api/v1/analytics/courses/<course_id>/attendance
# ---------------------------------------------------------

def test_get_course_attendance(
    client,
    analytics_setup,
    analytics_attendance,
):
    course_id = analytics_setup["course_id"]

    response = client.get(
        f"/api/v1/analytics/courses/{course_id}/attendance"
    )

    body = assert_success(response)

    attendance = body["data"]

    assert attendance["course_id"] == course_id
    assert attendance["course_code"].startswith("AT")
    assert attendance["course_name"] == "Analytics Test Course"

    assert attendance["total_records"] == 4
    assert attendance["present_count"] == 1
    assert attendance["absent_count"] == 1
    assert attendance["late_count"] == 1
    assert attendance["excused_count"] == 1

    assert Decimal(
        str(attendance["attendance_percentage"])
    ) == Decimal("66.67")


def test_get_course_attendance_without_records(
    client,
    analytics_setup,
    analytics_enrollment,
):
    course_id = analytics_setup["course_id"]

    response = client.get(
        f"/api/v1/analytics/courses/{course_id}/attendance"
    )

    body = assert_success(response)

    attendance = body["data"]

    assert attendance["course_id"] == course_id
    assert attendance["total_records"] == 0

    assert attendance["present_count"] == 0
    assert attendance["absent_count"] == 0
    assert attendance["late_count"] == 0
    assert attendance["excused_count"] == 0

    assert attendance["attendance_percentage"] is None


def test_get_nonexistent_course_attendance(client):
    response = client.get(
        "/api/v1/analytics/courses/999999999/attendance"
    )

    assert_error(response, 404)


def test_get_course_attendance_with_invalid_id(client):
    response = client.get(
        "/api/v1/analytics/courses/0/attendance"
    )

    assert_error(response, 400)
