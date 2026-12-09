
from datetime import date
from uuid import uuid4

import pytest

from app import create_app
from app.repositories.department_repository import DepartmentRepository
from app.repositories.student_repository import StudentRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.semester_repository import SemesterRepository
from app.repositories.enrollment_repository import EnrollmentRepository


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
        name=f"Enrollment Test {token}",
        code=f"ET{token[:6]}".upper(),
    )

    student_id = None
    course_id = None
    semester_id = None

    try:
        student_id = StudentRepository.create(
            name="Enrollment Test Student",
            city="Bhubaneswar",
            email=f"enrollment-{token}@example.com",
            age=22,
            department_id=department_id,
        )

        course_id = CourseRepository.create(
            code=f"ET{token[:6]}".upper(),
            name="Enrollment Test Course",
            credits=3,
            department_id=department_id,
        )

        semester_id = SemesterRepository.create(
            name=f"Enrollment Semester {token}",
            start_date=date(2026, 1, 1),
            end_date=date(2026, 5, 31),
        )

        yield {
            "department_id": department_id,
            "student_id": student_id,
            "course_id": course_id,
            "semester_id": semester_id,
        }

    finally:
        # Delete dependent records before their parent records.
        if student_id is not None:
            # Enrollment fixtures depending on this fixture are torn down first.
            pass

        if course_id is not None:
            CourseRepository.delete(course_id)

        if semester_id is not None:
            SemesterRepository.delete(semester_id)

        if student_id is not None:
            StudentRepository.delete(student_id)

        DepartmentRepository.delete(department_id)


@pytest.fixture
def created_enrollment(enrollment_setup):
    """Create one enrollment for tests that need an existing record."""
    enrollment_id = EnrollmentRepository.create(
        student_id=enrollment_setup["student_id"],
        course_id=enrollment_setup["course_id"],
        semester_id=enrollment_setup["semester_id"],
    )

    yield enrollment_id

    EnrollmentRepository.delete(enrollment_id)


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
# GET /api/v1/enrollments
# ---------------------------------------------------------

def test_get_enrollments(client):
    response = client.get("/api/v1/enrollments")

    body = assert_success(response)
    assert isinstance(body["data"], list)


def test_get_enrollments_with_student_filter(
    client, enrollment_setup, created_enrollment
):
    response = client.get(
        "/api/v1/enrollments",
        query_string={
            "student_id": enrollment_setup["student_id"],
        },
    )

    body = assert_success(response)
    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_enrollment


def test_get_enrollments_with_course_filter(
    client, enrollment_setup, created_enrollment
):
    response = client.get(
        "/api/v1/enrollments",
        query_string={
            "course_id": enrollment_setup["course_id"],
        },
    )

    body = assert_success(response)
    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_enrollment


def test_get_enrollments_with_semester_filter(
    client, enrollment_setup, created_enrollment
):
    response = client.get(
        "/api/v1/enrollments",
        query_string={
            "semester_id": enrollment_setup["semester_id"],
        },
    )

    body = assert_success(response)
    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_enrollment


def test_get_enrollments_with_combined_filters(
    client, enrollment_setup, created_enrollment
):
    response = client.get(
        "/api/v1/enrollments",
        query_string={
            "student_id": enrollment_setup["student_id"],
            "course_id": enrollment_setup["course_id"],
            "semester_id": enrollment_setup["semester_id"],
        },
    )

    body = assert_success(response)
    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_enrollment


@pytest.mark.parametrize(
    "query_string",
    [
        {"student_id": "invalid"},
        {"course_id": "invalid"},
        {"semester_id": "invalid"},
        {"student_id": "0"},
        {"course_id": "-1"},
        {"semester_id": "1.5"},
    ],
)
def test_get_enrollments_rejects_invalid_filters(
    client, query_string
):
    response = client.get(
        "/api/v1/enrollments",
        query_string=query_string,
    )

    assert_error(response, 400)


def test_get_enrollments_rejects_nonexistent_student_filter(client):
    response = client.get(
        "/api/v1/enrollments",
        query_string={"student_id": "999999999"},
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# GET /api/v1/enrollments/<id>
# ---------------------------------------------------------

def test_get_enrollment(
    client, created_enrollment
):
    response = client.get(
        f"/api/v1/enrollments/{created_enrollment}"
    )

    body = assert_success(response)

    assert body["data"]["id"] == created_enrollment
    assert "student_id" in body["data"]
    assert "course_id" in body["data"]
    assert "semester_id" in body["data"]
    assert "enrolled_at" in body["data"]


def test_get_nonexistent_enrollment(client):
    response = client.get("/api/v1/enrollments/999999999")

    assert_error(response, 404)


def test_get_enrollment_with_invalid_id(client):
    response = client.get("/api/v1/enrollments/0")

    assert_error(response, 400)


# ---------------------------------------------------------
# POST /api/v1/enrollments
# ---------------------------------------------------------

def test_create_enrollment(client, enrollment_setup):
    payload = {
        "student_id": enrollment_setup["student_id"],
        "course_id": enrollment_setup["course_id"],
        "semester_id": enrollment_setup["semester_id"],
    }

    enrollment_id = None

    try:
        response = client.post(
            "/api/v1/enrollments",
            json=payload,
        )

        body = assert_success(response, 201)

        enrollment_id = body["data"]["id"]

        assert body["data"]["student_id"] == payload["student_id"]
        assert body["data"]["course_id"] == payload["course_id"]
        assert body["data"]["semester_id"] == payload["semester_id"]

        assert response.headers["Location"].endswith(
            f"/api/v1/enrollments/{enrollment_id}"
        )

    finally:
        if enrollment_id is not None:
            EnrollmentRepository.delete(enrollment_id)


def test_create_duplicate_enrollment(
    client, enrollment_setup, created_enrollment
):
    payload = {
        "student_id": enrollment_setup["student_id"],
        "course_id": enrollment_setup["course_id"],
        "semester_id": enrollment_setup["semester_id"],
    }

    response = client.post(
        "/api/v1/enrollments",
        json=payload,
    )

    assert_error(response, 409)


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"student_id": 1},
        {"student_id": 1, "course_id": 1},
        {"student_id": None, "course_id": 1, "semester_id": 1},
        {"student_id": 0, "course_id": 1, "semester_id": 1},
        {"student_id": "invalid", "course_id": 1, "semester_id": 1},
    ],
)
def test_create_enrollment_rejects_invalid_payload(
    client, payload
):
    response = client.post(
        "/api/v1/enrollments",
        json=payload,
    )

    assert_error(response, 400)


def test_create_enrollment_rejects_nonexistent_student(
    client, enrollment_setup
):
    response = client.post(
        "/api/v1/enrollments",
        json={
            "student_id": 999999999,
            "course_id": enrollment_setup["course_id"],
            "semester_id": enrollment_setup["semester_id"],
        },
    )

    assert_error(response, 400)


def test_create_enrollment_rejects_nonexistent_course(
    client, enrollment_setup
):
    response = client.post(
        "/api/v1/enrollments",
        json={
            "student_id": enrollment_setup["student_id"],
            "course_id": 999999999,
            "semester_id": enrollment_setup["semester_id"],
        },
    )

    assert_error(response, 400)


def test_create_enrollment_rejects_nonexistent_semester(
    client, enrollment_setup
):
    response = client.post(
        "/api/v1/enrollments",
        json={
            "student_id": enrollment_setup["student_id"],
            "course_id": enrollment_setup["course_id"],
            "semester_id": 999999999,
        },
    )

    assert_error(response, 400)


def test_create_enrollment_rejects_non_json_body(client):
    response = client.post(
        "/api/v1/enrollments",
        data="student_id=1",
        content_type="application/x-www-form-urlencoded",
    )

    assert_error(response, 400)


def test_create_enrollment_rejects_json_array(client):
    response = client.post(
        "/api/v1/enrollments",
        json=[1, 2, 3],
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# PUT /api/v1/enrollments/<id>
# ---------------------------------------------------------

def test_update_enrollment(
    client, enrollment_setup, created_enrollment
):
    token = uuid4().hex[:8]

    second_course_id = CourseRepository.create(
        code=f"UP{token[:6]}".upper(),
        name="Updated Enrollment Course",
        credits=4,
        department_id=enrollment_setup["department_id"],
    )

    try:
        response = client.put(
            f"/api/v1/enrollments/{created_enrollment}",
            json={
                "student_id": enrollment_setup["student_id"],
                "course_id": second_course_id,
                "semester_id": enrollment_setup["semester_id"],
            },
        )

        body = assert_success(response)

        assert body["data"]["id"] == created_enrollment
        assert body["data"]["course_id"] == second_course_id

    finally:
        # Restore the original course before deleting Course B.
        EnrollmentRepository.update(
            enrollment_id=created_enrollment,
            student_id=enrollment_setup["student_id"],
            course_id=enrollment_setup["course_id"],
            semester_id=enrollment_setup["semester_id"],
        )

        CourseRepository.delete(second_course_id)



def test_update_nonexistent_enrollment(
    client, enrollment_setup
):
    response = client.put(
        "/api/v1/enrollments/999999999",
        json={
            "student_id": enrollment_setup["student_id"],
            "course_id": enrollment_setup["course_id"],
            "semester_id": enrollment_setup["semester_id"],
        },
    )

    assert_error(response, 404)


def test_update_enrollment_rejects_invalid_payload(
    client, created_enrollment
):
    response = client.put(
        f"/api/v1/enrollments/{created_enrollment}",
        json={},
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# DELETE /api/v1/enrollments/<id>
# ---------------------------------------------------------

def test_delete_enrollment(
    client, enrollment_setup
):
    enrollment_id = EnrollmentRepository.create(
        student_id=enrollment_setup["student_id"],
        course_id=enrollment_setup["course_id"],
        semester_id=enrollment_setup["semester_id"],
    )

    response = client.delete(
        f"/api/v1/enrollments/{enrollment_id}"
    )

    assert_success(response)

    assert EnrollmentRepository.find_by_id(enrollment_id) is None


def test_delete_nonexistent_enrollment(client):
    response = client.delete(
        "/api/v1/enrollments/999999999"
    )

    assert_error(response, 404)
