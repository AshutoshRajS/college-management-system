
from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from app.repositories.department_repository import DepartmentRepository
from app.repositories.student_repository import StudentRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.semester_repository import SemesterRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.result_repository import ResultRepository
from app.repositories.attendance_repository import AttendanceRepository
from app.repositories.analytics_repository import AnalyticsRepository


# ==========================================
# Fixtures
# ==========================================

@pytest.fixture
def department_id():
    code = f"A{uuid4().hex[:8].upper()}"

    department_id = DepartmentRepository.create(
        name=f"Analytics Department {code}",
        code=code
    )

    yield department_id

    DepartmentRepository.delete(department_id)


@pytest.fixture
def student_factory(department_id):
    student_ids = []

    def create():
        student_id = StudentRepository.create(
            name="Analytics Test Student",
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
            code=f"A{uuid4().hex[:10].upper()}",
            name="Analytics Test Course",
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
            name=f"Analytics-{uuid4().hex[:10]}",
            start_date="2027-01-01",
            end_date="2027-06-30"
        )

        semester_ids.append(semester_id)
        return semester_id

    yield create

    for semester_id in reversed(semester_ids):
        SemesterRepository.delete(semester_id)


@pytest.fixture
def enrollment_factory():
    enrollment_ids = []

    def create(student_id, course_id, semester_id):
        enrollment_id = EnrollmentRepository.create(
            student_id=student_id,
            course_id=course_id,
            semester_id=semester_id
        )

        enrollment_ids.append(enrollment_id)
        return enrollment_id

    yield create

    for enrollment_id in reversed(enrollment_ids):
        EnrollmentRepository.delete(enrollment_id)


@pytest.fixture
def analytics_context(
    student_factory,
    course_factory,
    semester_factory,
    enrollment_factory
):
    student_id = student_factory()
    course_id = course_factory()
    semester_id = semester_factory()

    enrollment_id = enrollment_factory(
        student_id,
        course_id,
        semester_id
    )

    return {
        "student_id": student_id,
        "course_id": course_id,
        "semester_id": semester_id,
        "enrollment_id": enrollment_id
    }


@pytest.fixture
def result_factory():
    result_ids = []

    def create(
        enrollment_id,
        exam_type="midterm",
        marks=Decimal("75.00"),
        max_marks=Decimal("100.00")
    ):
        result_id = ResultRepository.create(
            enrollment_id=enrollment_id,
            exam_type=exam_type,
            marks=marks,
            max_marks=max_marks
        )

        result_ids.append(result_id)
        return result_id

    yield create

    for result_id in reversed(result_ids):
        ResultRepository.delete(result_id)


@pytest.fixture
def attendance_factory():
    attendance_ids = []

    def create(enrollment_id, attendance_date, status):
        attendance_id = AttendanceRepository.create(
            enrollment_id=enrollment_id,
            attendance_date=attendance_date,
            status=status
        )

        attendance_ids.append(attendance_id)
        return attendance_id

    yield create

    for attendance_id in reversed(attendance_ids):
        AttendanceRepository.delete(attendance_id)


# ==========================================
# Institutional overview
# ==========================================

def test_get_overview():
    overview = AnalyticsRepository.get_overview()

    assert overview is not None

    expected_fields = {
        "total_students",
        "total_courses",
        "total_departments",
        "total_enrollments",
        "total_attendance_records",
        "total_result_records"
    }

    assert expected_fields.issubset(overview.keys())

    for field in expected_fields:
        assert isinstance(overview[field], int)
        assert overview[field] >= 0


# ==========================================
# Student performance
# ==========================================

def test_student_performance_with_multiple_results(
    analytics_context,
    result_factory
):
    enrollment_id = analytics_context["enrollment_id"]

    result_factory(
        enrollment_id,
        exam_type="assignment",
        marks=Decimal("40.00"),
        max_marks=Decimal("50.00")
    )

    result_factory(
        enrollment_id,
        exam_type="midterm",
        marks=Decimal("45.00"),
        max_marks=Decimal("100.00")
    )

    performance = AnalyticsRepository.get_student_performance(
        analytics_context["student_id"]
    )

    assert performance is not None
    assert performance["student_id"] == analytics_context["student_id"]
    assert performance["total_assessments"] == 2
    assert Decimal(str(performance["total_marks"])) == Decimal("85.00")
    assert Decimal(str(performance["maximum_marks"])) == Decimal("150.00")


def test_student_performance_without_results(
    analytics_context
):
    performance = AnalyticsRepository.get_student_performance(
        analytics_context["student_id"]
    )

    assert performance is not None
    assert performance["student_id"] == analytics_context["student_id"]
    assert performance["total_assessments"] == 0
    assert Decimal(str(performance["total_marks"])) == Decimal("0.00")
    assert Decimal(str(performance["maximum_marks"])) == Decimal("0.00")


def test_student_performance_without_enrollments(
    student_factory
):
    student_id = student_factory()

    performance = AnalyticsRepository.get_student_performance(
        student_id
    )

    assert performance is not None
    assert performance["student_id"] == student_id
    assert performance["total_assessments"] == 0


def test_student_performance_for_nonexistent_student():
    performance = AnalyticsRepository.get_student_performance(-1)

    assert performance is None


# ==========================================
# Course performance
# ==========================================

def test_course_performance_with_results(
    analytics_context,
    result_factory
):
    enrollment_id = analytics_context["enrollment_id"]

    result_factory(
        enrollment_id,
        exam_type="assignment",
        marks=Decimal("40.00"),
        max_marks=Decimal("50.00")
    )

    result_factory(
        enrollment_id,
        exam_type="midterm",
        marks=Decimal("45.00"),
        max_marks=Decimal("100.00")
    )

    performance = AnalyticsRepository.get_course_performance(
        analytics_context["course_id"]
    )

    assert performance is not None
    assert performance["course_id"] == analytics_context["course_id"]
    assert performance["total_assessments"] == 2
    assert Decimal(str(performance["total_marks"])) == Decimal("85.00")
    assert Decimal(str(performance["maximum_marks"])) == Decimal("150.00")


def test_course_performance_without_results(
    analytics_context
):
    performance = AnalyticsRepository.get_course_performance(
        analytics_context["course_id"]
    )

    assert performance is not None
    assert performance["total_assessments"] == 0
    assert Decimal(str(performance["total_marks"])) == Decimal("0.00")


def test_course_performance_for_nonexistent_course():
    performance = AnalyticsRepository.get_course_performance(-1)

    assert performance is None


# ==========================================
# Semester performance
# ==========================================

def test_semester_performance_with_results(
    analytics_context,
    result_factory
):
    enrollment_id = analytics_context["enrollment_id"]

    result_factory(
        enrollment_id,
        exam_type="assignment",
        marks=Decimal("40.00"),
        max_marks=Decimal("50.00")
    )

    result_factory(
        enrollment_id,
        exam_type="midterm",
        marks=Decimal("45.00"),
        max_marks=Decimal("100.00")
    )

    performance = AnalyticsRepository.get_semester_performance(
        analytics_context["semester_id"]
    )

    assert performance is not None
    assert performance["semester_id"] == analytics_context["semester_id"]
    assert performance["total_assessments"] == 2
    assert Decimal(str(performance["total_marks"])) == Decimal("85.00")
    assert Decimal(str(performance["maximum_marks"])) == Decimal("150.00")


def test_semester_performance_without_results(
    analytics_context
):
    performance = AnalyticsRepository.get_semester_performance(
        analytics_context["semester_id"]
    )

    assert performance is not None
    assert performance["total_assessments"] == 0


def test_semester_performance_for_nonexistent_semester():
    performance = AnalyticsRepository.get_semester_performance(-1)

    assert performance is None


# ==========================================
# Student attendance
# ==========================================

def test_student_attendance_statistics(
    analytics_context,
    attendance_factory
):
    enrollment_id = analytics_context["enrollment_id"]

    attendance_factory(enrollment_id, date(2027, 1, 1), "present")
    attendance_factory(enrollment_id, date(2027, 1, 2), "present")
    attendance_factory(enrollment_id, date(2027, 1, 3), "absent")
    attendance_factory(enrollment_id, date(2027, 1, 4), "late")
    attendance_factory(enrollment_id, date(2027, 1, 5), "excused")

    attendance = AnalyticsRepository.get_student_attendance(
        analytics_context["student_id"]
    )

    assert attendance is not None
    assert attendance["total_records"] == 5
    assert attendance["present_count"] == 2
    assert attendance["absent_count"] == 1
    assert attendance["late_count"] == 1
    assert attendance["excused_count"] == 1

    # (2 present + 1 late) / (2 present + 1 absent + 1 late)
    assert Decimal(str(attendance["attendance_percentage"])) == Decimal("75.00")


def test_student_attendance_without_records(
    analytics_context
):
    attendance = AnalyticsRepository.get_student_attendance(
        analytics_context["student_id"]
    )

    assert attendance is not None
    assert attendance["total_records"] == 0
    assert attendance["present_count"] == 0
    assert attendance["absent_count"] == 0
    assert attendance["late_count"] == 0
    assert attendance["excused_count"] == 0
    assert attendance["attendance_percentage"] is None


def test_student_attendance_for_nonexistent_student():
    attendance = AnalyticsRepository.get_student_attendance(-1)

    assert attendance is None


# ==========================================
# Course attendance
# ==========================================

def test_course_attendance_statistics(
    analytics_context,
    attendance_factory
):
    enrollment_id = analytics_context["enrollment_id"]

    attendance_factory(enrollment_id, date(2027, 1, 1), "present")
    attendance_factory(enrollment_id, date(2027, 1, 2), "absent")
    attendance_factory(enrollment_id, date(2027, 1, 3), "excused")

    attendance = AnalyticsRepository.get_course_attendance(
        analytics_context["course_id"]
    )

    assert attendance is not None
    assert attendance["total_records"] == 3
    assert attendance["present_count"] == 1
    assert attendance["absent_count"] == 1
    assert attendance["late_count"] == 0
    assert attendance["excused_count"] == 1

    # Excused records are excluded: 1 / (1 + 1) * 100.
    assert Decimal(str(attendance["attendance_percentage"])) == Decimal("50.00")


def test_course_attendance_without_records(
    analytics_context
):
    attendance = AnalyticsRepository.get_course_attendance(
        analytics_context["course_id"]
    )

    assert attendance is not None
    assert attendance["total_records"] == 0
    assert attendance["attendance_percentage"] is None


def test_course_attendance_for_nonexistent_course():
    attendance = AnalyticsRepository.get_course_attendance(-1)

    assert attendance is None
