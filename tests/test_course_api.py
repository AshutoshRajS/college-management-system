
from uuid import uuid4

import pytest

from app import create_app
from app.repositories.course_repository import CourseRepository
from app.repositories.department_repository import DepartmentRepository
from app.database import get_cursor
from app.repositories.student_repository import StudentRepository

@pytest.fixture
def client():
    app = create_app({"TESTING": True})

    with app.test_client() as client:
        yield client


@pytest.fixture
def department_id():
    code = "T" + uuid4().hex[:8].upper()

    department_id = DepartmentRepository.create(
        name=f"Test Department {code}",
        code=code
    )

    try:
        yield department_id
    finally:
        DepartmentRepository.delete(department_id)


@pytest.fixture
def course_payload(department_id):
    return {
        "code": "T" + uuid4().hex[:10].upper(),
        "name": "Test Software Engineering",
        "credits": 3,
        "department_id": department_id
    }


@pytest.fixture
def created_course(client, course_payload):
    response = client.post(
        "/api/v1/courses",
        json=course_payload
    )

    assert response.status_code == 201

    course = response.get_json()["data"]

    try:
        yield course
    finally:
        CourseRepository.delete(course["id"])


def test_get_courses(client):
    response = client.get("/api/v1/courses")

    assert response.status_code == 200

    body = response.get_json()

    assert body["status"] == "success"
    assert isinstance(body["data"], list)


def test_create_course(created_course, course_payload):
    assert created_course["id"] > 0
    assert created_course["code"] == course_payload["code"]
    assert created_course["name"] == course_payload["name"]
    assert created_course["credits"] == course_payload["credits"]
    assert (
        created_course["department_id"]
        == course_payload["department_id"]
    )


def test_get_course(client, created_course):
    course_id = created_course["id"]

    response = client.get(
        f"/api/v1/courses/{course_id}"
    )

    assert response.status_code == 200
    assert response.get_json()["data"]["id"] == course_id


def test_update_course(client, created_course, course_payload):
    course_id = created_course["id"]

    course_payload["name"] = "Advanced Software Engineering"
    course_payload["credits"] = 4

    response = client.put(
        f"/api/v1/courses/{course_id}",
        json=course_payload
    )

    assert response.status_code == 200

    course = response.get_json()["data"]

    assert course["name"] == "Advanced Software Engineering"
    assert course["credits"] == 4


def test_delete_course(client, created_course):
    course_id = created_course["id"]

    response = client.delete(
        f"/api/v1/courses/{course_id}"
    )

    assert response.status_code == 200

    response = client.get(
        f"/api/v1/courses/{course_id}"
    )

    assert response.status_code == 404


def test_filter_courses_by_department(
    client,
    created_course,
    department_id
):
    response = client.get(
        "/api/v1/courses",
        query_string={"department_id": department_id}
    )

    assert response.status_code == 200

    courses = response.get_json()["data"]

    assert any(
        course["id"] == created_course["id"]
        for course in courses
    )

    assert all(
        course["department_id"] == department_id
        for course in courses
    )


def test_empty_department_courses(client, department_id):
    response = client.get(
        "/api/v1/courses",
        query_string={"department_id": department_id}
    )

    assert response.status_code == 200
    assert response.get_json()["data"] == []


def test_course_department_information(created_course):
    assert "department_name" in created_course
    assert "department_code" in created_course


def test_create_course_location_header(client, course_payload):
    response = client.post(
        "/api/v1/courses",
        json=course_payload
    )

    assert response.status_code == 201

    course_id = response.get_json()["data"]["id"]

    try:
        assert response.headers["Location"] == (
            f"/api/v1/courses/{course_id}"
        )

        location_response = client.get(
            response.headers["Location"]
        )

        assert location_response.status_code == 200

    finally:
        CourseRepository.delete(course_id)


def test_course_normalization(client, course_payload):
    expected_code = course_payload["code"]

    course_payload["code"] = (
        "  " + expected_code.lower() + "  "
    )

    course_payload["name"] = "  Software Engineering  "

    response = client.post(
        "/api/v1/courses",
        json=course_payload
    )

    assert response.status_code == 201

    course = response.get_json()["data"]

    try:
        assert course["code"] == expected_code
        assert course["name"] == "Software Engineering"
    finally:
        CourseRepository.delete(course["id"])


@pytest.mark.parametrize(
    "credits",
    [0, 7, "3", 3.5, True, None]
)
def test_invalid_credits(client, course_payload, credits):
    course_payload["credits"] = credits

    response = client.post(
        "/api/v1/courses",
        json=course_payload
    )

    assert response.status_code == 400
    assert (
        response.get_json()["error"]["code"]
        == "VALIDATION_ERROR"
    )


@pytest.mark.parametrize(
    "field",
    ["code", "name", "credits", "department_id"]
)
def test_missing_course_field(client, course_payload, field):
    course_payload.pop(field)

    response = client.post(
        "/api/v1/courses",
        json=course_payload
    )

    assert response.status_code == 400


def test_invalid_department(client, course_payload):
    course_payload["department_id"] = 999999

    response = client.post(
        "/api/v1/courses",
        json=course_payload
    )

    assert response.status_code == 400


@pytest.mark.parametrize(
    "department_id",
    ["abc", "0", "-1", "1.5", ""]
)
def test_invalid_department_filter(client, department_id):
    response = client.get(
        "/api/v1/courses",
        query_string={"department_id": department_id}
    )

    assert response.status_code == 400


def test_nonexistent_department_filter(client):
    response = client.get(
        "/api/v1/courses",
        query_string={"department_id": 999999}
    )

    assert response.status_code == 400


def test_duplicate_course_code(
    client,
    created_course,
    course_payload
):
    response = client.post(
        "/api/v1/courses",
        json=course_payload
    )

    assert response.status_code == 409
    assert response.get_json()["error"]["code"] == "CONFLICT"


def test_course_not_found(client):
    response = client.get(
        "/api/v1/courses/999999"
    )

    assert response.status_code == 404


def test_update_nonexistent_course(client, course_payload):
    response = client.put(
        "/api/v1/courses/999999",
        json=course_payload
    )

    assert response.status_code == 404


def test_delete_nonexistent_course(client):
    response = client.delete(
        "/api/v1/courses/999999"
    )

    assert response.status_code == 404


def test_invalid_json_body(client):
    response = client.post(
        "/api/v1/courses",
        json=["invalid", "body"]
    )

    assert response.status_code == 400


def test_malformed_json(client):
    response = client.post(
        "/api/v1/courses",
        data='{"code":',
        content_type="application/json"
    )

    assert response.status_code == 400


def test_unsupported_content_type(client):
    response = client.post(
        "/api/v1/courses",
        data="invalid body",
        content_type="text/plain"
    )

    assert response.status_code == 415


def test_method_not_allowed(client):
    response = client.patch("/api/v1/courses")

    assert response.status_code == 405
    assert "Allow" in response.headers




def test_delete_enrolled_course_conflict(
    client,
    created_course,
    department_id
):
    course_id = created_course["id"]
    student_id = None
    semester_id = None
    enrollment_id = None

    unique_code = uuid4().hex[:10]

    try:
        # Create a temporary student
        student_id = StudentRepository.create(
            name="Test Enrollment Student",
            city="Patna",
            email=f"{unique_code}@example.com",
            age=22,
            department_id=department_id
        )

        # Create a temporary semester
        with get_cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO semesters (
                    name,
                    start_date,
                    end_date
                )
                VALUES (%s, %s, %s)
                """,
                (
                    f"Test-{unique_code}",
                    "2026-01-01",
                    "2026-06-30"
                )
            )

            semester_id = cursor.lastrowid

        # Enroll the student in the course
        with get_cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO enrollments (
                    student_id,
                    course_id,
                    semester_id
                )
                VALUES (%s, %s, %s)
                """,
                (student_id, course_id, semester_id)
            )

            enrollment_id = cursor.lastrowid

        # Attempt to delete the enrolled course
        response = client.delete(
            f"/api/v1/courses/{course_id}"
        )

        assert response.status_code == 409

        body = response.get_json()

        assert body["status"] == "error"
        assert body["error"]["code"] == "CONFLICT"

        # Verify that the course still exists
        assert CourseRepository.exists(course_id)

        # Verify that the enrollment still exists
        with get_cursor() as cursor:
            cursor.execute(
                """
                SELECT id
                FROM enrollments
                WHERE id = %s
                """,
                (enrollment_id,)
            )

            assert cursor.fetchone() is not None

    finally:
        # Remove dependent records first
        if enrollment_id is not None:
            with get_cursor() as cursor:
                cursor.execute(
                    "DELETE FROM enrollments WHERE id = %s",
                    (enrollment_id,)
                )

        if student_id is not None:
            StudentRepository.delete(student_id)

        if semester_id is not None:
            with get_cursor() as cursor:
                cursor.execute(
                    "DELETE FROM semesters WHERE id = %s",
                    (semester_id,)
                )
