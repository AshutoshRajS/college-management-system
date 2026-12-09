
from datetime import date
from uuid import uuid4

import pytest

from app import create_app
from app.repositories.department_repository import DepartmentRepository
from app.repositories.student_repository import StudentRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.semester_repository import SemesterRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.attendance_repository import AttendanceRepository


@pytest.fixture
def client():
    app = create_app({"TESTING": True})

    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def enrollment_setup():
    """Create temporary department, student, course and semester records."""
    token = uuid4().hex[:8]

    department_id = DepartmentRepository.create(
        name=f"Attendance Test {token}",
        code=f"AT{token[:6]}".upper(),
    )

    student_id = None
    course_id = None
    semester_id = None

    try:
        student_id = StudentRepository.create(
            name="Attendance Test Student",
            city="Bhubaneswar",
            email=f"attendance-{token}@example.com",
            age=22,
            department_id=department_id,
        )

        course_id = CourseRepository.create(
            code=f"AT{token[:6]}".upper(),
            name="Attendance Test Course",
            credits=3,
            department_id=department_id,
        )

        semester_id = SemesterRepository.create(
            name=f"Attendance Semester {token}",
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
        # Dependent enrollment and attendance fixtures are cleaned first.
        if course_id is not None:
            CourseRepository.delete(course_id)

        if semester_id is not None:
            SemesterRepository.delete(semester_id)

        if student_id is not None:
            StudentRepository.delete(student_id)

        DepartmentRepository.delete(department_id)


@pytest.fixture
def created_enrollment(enrollment_setup):
    """Create one enrollment for attendance tests."""
    enrollment_id = EnrollmentRepository.create(
        student_id=enrollment_setup["student_id"],
        course_id=enrollment_setup["course_id"],
        semester_id=enrollment_setup["semester_id"],
    )

    yield enrollment_id

    EnrollmentRepository.delete(enrollment_id)


@pytest.fixture
def created_attendance(created_enrollment):
    """Create one attendance record for tests."""
    attendance_id = AttendanceRepository.create(
        enrollment_id=created_enrollment,
        attendance_date=date(2027, 2, 10),
        status="present",
    )

    yield attendance_id

    AttendanceRepository.delete(attendance_id)


def attendance_payload(
    enrollment_id,
    attendance_date="2027-02-10",
    status="present",
):
    return {
        "enrollment_id": enrollment_id,
        "attendance_date": attendance_date,
        "status": status,
    }


def assert_success(response, expected_status=200):
    assert response.status_code == expected_status

    body = response.get_json()
    assert body["status"] == "success"
    assert "message" in body
    return body


def assert_error(response, expected_status):
    assert response.status_code == expected_status

    body = response.get_json()
    assert body["status"] == "error"
    assert "message" in body
    return body


# ---------------------------------------------------------
# GET /api/v1/attendance
# ---------------------------------------------------------

def test_get_attendance(client):
    response = client.get("/api/v1/attendance")

    body = assert_success(response)
    assert isinstance(body["data"], list)


def test_get_attendance_with_enrollment_filter(
    client, created_enrollment, created_attendance
):
    response = client.get(
        "/api/v1/attendance",
        query_string={"enrollment_id": created_enrollment},
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_attendance


def test_get_attendance_with_student_filter(
    client, enrollment_setup, created_attendance
):
    response = client.get(
        "/api/v1/attendance",
        query_string={
            "student_id": enrollment_setup["student_id"],
        },
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_attendance


def test_get_attendance_with_course_filter(
    client, enrollment_setup, created_attendance
):
    response = client.get(
        "/api/v1/attendance",
        query_string={
            "course_id": enrollment_setup["course_id"],
        },
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_attendance


def test_get_attendance_with_semester_filter(
    client, enrollment_setup, created_attendance
):
    response = client.get(
        "/api/v1/attendance",
        query_string={
            "semester_id": enrollment_setup["semester_id"],
        },
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_attendance


def test_get_attendance_with_date_filter(
    client, created_attendance
):
    response = client.get(
        "/api/v1/attendance",
        query_string={"attendance_date": "2027-02-10"},
    )

    body = assert_success(response)

    assert any(
        record["id"] == created_attendance
        for record in body["data"]
    )


def test_get_attendance_with_status_filter(
    client, created_attendance
):
    response = client.get(
        "/api/v1/attendance",
        query_string={"status": "present"},
    )

    body = assert_success(response)

    assert any(
        record["id"] == created_attendance
        for record in body["data"]
    )


def test_get_attendance_with_date_range(
    client, created_attendance
):
    response = client.get(
        "/api/v1/attendance",
        query_string={
            "start_date": "2027-02-01",
            "end_date": "2027-02-28",
        },
    )

    body = assert_success(response)

    assert any(
        record["id"] == created_attendance
        for record in body["data"]
    )


def test_get_attendance_with_combined_filters(
    client,
    enrollment_setup,
    created_enrollment,
    created_attendance,
):
    response = client.get(
        "/api/v1/attendance",
        query_string={
            "enrollment_id": created_enrollment,
            "student_id": enrollment_setup["student_id"],
            "course_id": enrollment_setup["course_id"],
            "semester_id": enrollment_setup["semester_id"],
            "attendance_date": "2027-02-10",
            "status": "present",
        },
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_attendance


@pytest.mark.parametrize(
    "query_string",
    [
        {"enrollment_id": "invalid"},
        {"student_id": "invalid"},
        {"course_id": "invalid"},
        {"semester_id": "invalid"},
        {"enrollment_id": "0"},
        {"student_id": "-1"},
        {"course_id": "1.5"},
        {"semester_id": "abc"},
    ],
)
def test_get_attendance_rejects_invalid_id_filters(
    client, query_string
):
    response = client.get(
        "/api/v1/attendance",
        query_string=query_string,
    )

    assert_error(response, 400)


@pytest.mark.parametrize(
    "query_string",
    [
        {"attendance_date": "invalid"},
        {"start_date": "2027-02-30"},
        {"end_date": "10-02-2027"},
        {
            "start_date": "2027-02-20",
            "end_date": "2027-02-10",
        },
        {"status": "invalid"},
    ],
)
def test_get_attendance_rejects_invalid_filters(
    client, query_string
):
    response = client.get(
        "/api/v1/attendance",
        query_string=query_string,
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# GET /api/v1/attendance/<id>
# ---------------------------------------------------------

def test_get_attendance_by_id(
    client, created_attendance, created_enrollment
):
    response = client.get(
        f"/api/v1/attendance/{created_attendance}"
    )

    body = assert_success(response)

    assert body["data"]["id"] == created_attendance
    assert body["data"]["enrollment_id"] == created_enrollment
    assert body["data"]["status"] == "present"
    assert body["data"]["attendance_date"] == "2027-02-10"

    assert "student_id" in body["data"]
    assert "course_id" in body["data"]
    assert "semester_id" in body["data"]


def test_get_nonexistent_attendance(client):
    response = client.get("/api/v1/attendance/999999999")

    assert_error(response, 404)


def test_get_attendance_with_invalid_id(client):
    response = client.get("/api/v1/attendance/0")

    assert_error(response, 400)


# ---------------------------------------------------------
# POST /api/v1/attendance
# ---------------------------------------------------------

def test_create_attendance(client, created_enrollment):
    payload = attendance_payload(
        created_enrollment,
        "2027-02-11",
        "present",
    )

    attendance_id = None

    try:
        response = client.post(
            "/api/v1/attendance",
            json=payload,
        )

        body = assert_success(response, 201)

        attendance_id = body["data"]["id"]

        assert body["data"]["enrollment_id"] == created_enrollment
        assert body["data"]["attendance_date"] == "2027-02-11"
        assert body["data"]["status"] == "present"

    finally:
        if attendance_id is not None:
            AttendanceRepository.delete(attendance_id)


def test_create_duplicate_attendance(
    client, created_enrollment, created_attendance
):
    response = client.post(
        "/api/v1/attendance",
        json=attendance_payload(created_enrollment),
    )

    assert_error(response, 409)


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"enrollment_id": 1},
        {
            "enrollment_id": 1,
            "attendance_date": "2027-02-10",
        },
        {
            "attendance_date": "2027-02-10",
            "status": "present",
        },
        {
            "enrollment_id": None,
            "attendance_date": "2027-02-10",
            "status": "present",
        },
        {
            "enrollment_id": 0,
            "attendance_date": "2027-02-10",
            "status": "present",
        },
        {
            "enrollment_id": "invalid",
            "attendance_date": "2027-02-10",
            "status": "present",
        },
    ],
)
def test_create_attendance_rejects_invalid_payload(
    client, payload
):
    response = client.post(
        "/api/v1/attendance",
        json=payload,
    )

    assert_error(response, 400)


def test_create_attendance_rejects_invalid_status(
    client, created_enrollment
):
    response = client.post(
        "/api/v1/attendance",
        json=attendance_payload(
            created_enrollment,
            status="pending",
        ),
    )

    assert_error(response, 400)


def test_create_attendance_rejects_invalid_date(
    client, created_enrollment
):
    response = client.post(
        "/api/v1/attendance",
        json=attendance_payload(
            created_enrollment,
            attendance_date="2027-02-30",
        ),
    )

    assert_error(response, 400)


def test_create_attendance_rejects_nonexistent_enrollment(client):
    response = client.post(
        "/api/v1/attendance",
        json=attendance_payload(999999999),
    )

    assert_error(response, 404)


def test_create_attendance_rejects_non_json_body(client):
    response = client.post(
        "/api/v1/attendance",
        data="enrollment_id=1",
        content_type="application/x-www-form-urlencoded",
    )

    assert_error(response, 400)


def test_create_attendance_rejects_json_array(client):
    response = client.post(
        "/api/v1/attendance",
        json=[1, 2, 3],
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# PUT /api/v1/attendance/<id>
# ---------------------------------------------------------

def test_update_attendance(
    client, created_attendance, created_enrollment
):
    response = client.put(
        f"/api/v1/attendance/{created_attendance}",
        json=attendance_payload(
            created_enrollment,
            attendance_date="2027-02-10",
            status="late",
        ),
    )

    body = assert_success(response)

    assert body["data"]["id"] == created_attendance
    assert body["data"]["status"] == "late"


def test_update_attendance_date(
    client, created_attendance, created_enrollment
):
    response = client.put(
        f"/api/v1/attendance/{created_attendance}",
        json=attendance_payload(
            created_enrollment,
            attendance_date="2027-02-12",
            status="present",
        ),
    )

    body = assert_success(response)

    assert body["data"]["attendance_date"] == "2027-02-12"


def test_update_nonexistent_attendance(
    client, created_enrollment
):
    response = client.put(
        "/api/v1/attendance/999999999",
        json=attendance_payload(created_enrollment),
    )

    assert_error(response, 404)


def test_update_attendance_rejects_invalid_payload(
    client, created_attendance
):
    response = client.put(
        f"/api/v1/attendance/{created_attendance}",
        json={},
    )

    assert_error(response, 400)



def test_update_attendance_rejects_duplicate(
    client, created_enrollment
):
    first_attendance_id = AttendanceRepository.create(
        enrollment_id=created_enrollment,
        attendance_date=date(2027, 2, 10),
        status="present",
    )

    second_attendance_id = AttendanceRepository.create(
        enrollment_id=created_enrollment,
        attendance_date=date(2027, 2, 11),
        status="absent",
    )

    try:
        response = client.put(
            f"/api/v1/attendance/{second_attendance_id}",
            json=attendance_payload(
                created_enrollment,
                attendance_date="2027-02-10",
                status="late",
            ),
        )

        assert_error(response, 409)

    finally:
        AttendanceRepository.delete(second_attendance_id)
        AttendanceRepository.delete(first_attendance_id)



def test_update_attendance_rejects_nonexistent_enrollment(
    client, created_attendance
):
    response = client.put(
        f"/api/v1/attendance/{created_attendance}",
        json=attendance_payload(999999999),
    )

    assert_error(response, 404)


def test_update_attendance_rejects_invalid_status(
    client, created_attendance, created_enrollment
):
    response = client.put(
        f"/api/v1/attendance/{created_attendance}",
        json=attendance_payload(
            created_enrollment,
            status="pending",
        ),
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# DELETE /api/v1/attendance/<id>
# ---------------------------------------------------------

def test_delete_attendance(
    client, created_enrollment
):
    attendance_id = AttendanceRepository.create(
        enrollment_id=created_enrollment,
        attendance_date=date(2027, 2, 15),
        status="present",
    )

    response = client.delete(
        f"/api/v1/attendance/{attendance_id}"
    )

    assert_success(response)

    assert AttendanceRepository.find_by_id(attendance_id) is None


def test_delete_nonexistent_attendance(client):
    response = client.delete(
        "/api/v1/attendance/999999999"
    )

    assert_error(response, 404)


def test_delete_attendance_with_invalid_id(client):
    response = client.delete("/api/v1/attendance/0")

    assert_error(response, 400)


# ---------------------------------------------------------
# GET /api/v1/attendance/summary
# ---------------------------------------------------------

def test_get_attendance_summary(
    client, created_attendance
):
    response = client.get("/api/v1/attendance/summary")

    body = assert_success(response)

    assert isinstance(body["data"], dict)
    assert body["data"]["present"] >= 1
    assert "absent" in body["data"]
    assert "late" in body["data"]
    assert "excused" in body["data"]


def test_get_attendance_summary_with_enrollment_filter(
    client, created_enrollment, created_attendance
):
    response = client.get(
        "/api/v1/attendance/summary",
        query_string={
            "enrollment_id": created_enrollment,
        },
    )

    body = assert_success(response)

    assert body["data"]["present"] == 1
    assert body["data"]["absent"] == 0
    assert body["data"]["late"] == 0
    assert body["data"]["excused"] == 0


def test_get_attendance_summary_with_date_range(
    client, created_attendance
):
    response = client.get(
        "/api/v1/attendance/summary",
        query_string={
            "start_date": "2027-02-01",
            "end_date": "2027-02-28",
        },
    )

    body = assert_success(response)

    assert body["data"]["present"] >= 1


@pytest.mark.parametrize(
    "query_string",
    [
        {"enrollment_id": "invalid"},
        {"enrollment_id": "0"},
        {"start_date": "invalid"},
        {"end_date": "2027-02-30"},
        {
            "start_date": "2027-02-20",
            "end_date": "2027-02-10",
        },
    ],
)
def test_get_attendance_summary_rejects_invalid_filters(
    client, query_string
):
    response = client.get(
        "/api/v1/attendance/summary",
        query_string=query_string,
    )

    assert_error(response, 400)


def test_get_attendance_summary_rejects_nonexistent_enrollment(
    client
):
    response = client.get(
        "/api/v1/attendance/summary",
        query_string={"enrollment_id": "999999999"},
    )

    assert_error(response, 404)
