
from uuid import uuid4

import pytest

from app import create_app
from app.database import get_cursor
from app.repositories.semester_repository import SemesterRepository
from app.repositories.student_repository import StudentRepository
from app.services.semester_service import SemesterService


BASE_URL = "/api/v1/semesters"


@pytest.fixture
def client():
    app = create_app({"TESTING": True})

    with app.test_client() as client:
        yield client


@pytest.fixture
def semester_payload():
    return {
        "name": f"Test-{uuid4().hex[:10]}",
        "start_date": "2027-01-01",
        "end_date": "2027-06-30"
    }


@pytest.fixture
def created_semester(client, semester_payload):
    response = client.post(
        BASE_URL,
        json=semester_payload
    )

    assert response.status_code == 201

    semester = response.get_json()["data"]

    try:
        yield semester
    finally:
        SemesterRepository.delete(semester["id"])


# ==========================================
# CRUD operations
# ==========================================


def test_get_all_semesters(client, created_semester):
    response = client.get(BASE_URL)

    assert response.status_code == 200

    body = response.get_json()

    assert body["status"] == "success"
    assert isinstance(body["data"], list)

    assert any(
        semester["id"] == created_semester["id"]
        for semester in body["data"]
    )


def test_get_semester(client, created_semester):
    semester_id = created_semester["id"]

    response = client.get(
        f"{BASE_URL}/{semester_id}"
    )

    assert response.status_code == 200

    body = response.get_json()

    assert body["status"] == "success"
    assert body["data"] == created_semester


def test_create_semester(client, semester_payload):
    semester_id = None

    try:
        response = client.post(
            BASE_URL,
            json=semester_payload
        )

        assert response.status_code == 201

        body = response.get_json()
        semester = body["data"]
        semester_id = semester["id"]

        assert body["status"] == "success"
        assert semester_id > 0

        for field, value in semester_payload.items():
            assert semester[field] == value

        assert SemesterRepository.exists(semester_id)

    finally:
        if semester_id is not None:
            SemesterRepository.delete(semester_id)


def test_update_semester(client, created_semester):
    semester_id = created_semester["id"]

    payload = {
        "name": f"Updated-{uuid4().hex[:10]}",
        "start_date": "2027-07-01",
        "end_date": "2027-12-31"
    }

    response = client.put(
        f"{BASE_URL}/{semester_id}",
        json=payload
    )

    assert response.status_code == 200

    body = response.get_json()

    assert body["status"] == "success"
    assert body["data"]["id"] == semester_id

    for field, value in payload.items():
        assert body["data"][field] == value


def test_delete_semester(client, created_semester):
    semester_id = created_semester["id"]

    response = client.delete(
        f"{BASE_URL}/{semester_id}"
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "success"

    assert not SemesterRepository.exists(semester_id)


# ==========================================
# Response behaviour
# ==========================================


def test_creation_location_header(
    client,
    semester_payload
):
    semester_id = None

    try:
        response = client.post(
            BASE_URL,
            json=semester_payload
        )

        assert response.status_code == 201

        semester_id = response.get_json()["data"]["id"]

        assert response.headers["Location"] == (
            f"{BASE_URL}/{semester_id}"
        )

        follow_up = client.get(
            response.headers["Location"]
        )

        assert follow_up.status_code == 200

    finally:
        if semester_id is not None:
            SemesterRepository.delete(semester_id)


def test_iso_date_serialization(
    client,
    created_semester
):
    response = client.get(
        f"{BASE_URL}/{created_semester['id']}"
    )

    assert response.status_code == 200

    semester = response.get_json()["data"]

    assert semester["start_date"] == "2027-01-01"
    assert semester["end_date"] == "2027-06-30"


def test_semester_name_normalization(
    client,
    semester_payload
):
    original_name = semester_payload["name"]
    semester_payload["name"] = f"  {original_name}  "

    semester_id = None

    try:
        response = client.post(
            BASE_URL,
            json=semester_payload
        )

        assert response.status_code == 201

        semester = response.get_json()["data"]
        semester_id = semester["id"]

        assert semester["name"] == original_name

    finally:
        if semester_id is not None:
            SemesterRepository.delete(semester_id)


def test_semester_ordering(client, created_semester):
    response = client.get(BASE_URL)

    assert response.status_code == 200

    semesters = response.get_json()["data"]

    keys = [
        (semester["start_date"], semester["id"])
        for semester in semesters
    ]

    assert keys == sorted(keys, reverse=True)


def test_update_unchanged_semester(
    client,
    created_semester,
    semester_payload
):
    response = client.put(
        f"{BASE_URL}/{created_semester['id']}",
        json=semester_payload
    )

    assert response.status_code == 200
    assert response.get_json()["data"] == created_semester


# ==========================================
# Input validation
# ==========================================


@pytest.mark.parametrize(
    "field",
    ["name", "start_date", "end_date"]
)
def test_missing_required_field(
    client,
    semester_payload,
    field
):
    semester_payload.pop(field)

    response = client.post(
        BASE_URL,
        json=semester_payload
    )

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == (
        "VALIDATION_ERROR"
    )


@pytest.mark.parametrize(
    "name",
    [
        None,
        "",
        "   ",
        123,
        True,
        "A" * (SemesterService.MAX_NAME_LENGTH + 1)
    ]
)
def test_invalid_semester_name(
    client,
    semester_payload,
    name
):
    semester_payload["name"] = name

    response = client.post(
        BASE_URL,
        json=semester_payload
    )

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == (
        "VALIDATION_ERROR"
    )


@pytest.mark.parametrize(
    "value",
    [
        None,
        "",
        20270101,
        "2027-1-1",
        "2027-02-30",
        "2027-13-01",
        "01-01-2027",
        "2027-01-01T00:00:00"
    ]
)
def test_invalid_start_date(
    client,
    semester_payload,
    value
):
    semester_payload["start_date"] = value

    response = client.post(
        BASE_URL,
        json=semester_payload
    )

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == (
        "VALIDATION_ERROR"
    )


def test_invalid_end_date(client, semester_payload):
    semester_payload["end_date"] = "2027-02-30"

    response = client.post(
        BASE_URL,
        json=semester_payload
    )

    assert response.status_code == 400


def test_invalid_date_range(client, semester_payload):
    semester_payload["start_date"] = "2027-06-30"
    semester_payload["end_date"] = "2027-01-01"

    response = client.post(
        BASE_URL,
        json=semester_payload
    )

    assert response.status_code == 400


def test_equal_start_and_end_dates(
    client,
    semester_payload
):
    semester_payload["end_date"] = (
        semester_payload["start_date"]
    )

    response = client.post(
        BASE_URL,
        json=semester_payload
    )

    assert response.status_code == 400


def test_invalid_update(
    client,
    created_semester,
    semester_payload
):
    semester_payload["end_date"] = "2026-01-01"

    semester_id = created_semester["id"]

    response = client.put(
        f"{BASE_URL}/{semester_id}",
        json=semester_payload
    )

    assert response.status_code == 400

    # Ensure invalid updates do not modify the record.
    response = client.get(
        f"{BASE_URL}/{semester_id}"
    )

    assert response.get_json()["data"] == created_semester


# ==========================================
# Database conflicts
# ==========================================


def test_duplicate_semester_name(
    client,
    created_semester,
    semester_payload
):
    response = client.post(
        BASE_URL,
        json=semester_payload
    )

    assert response.status_code == 409

    assert response.get_json()["error"]["code"] == (
        "CONFLICT"
    )


def test_update_duplicate_semester_name(
    client,
    created_semester,
    semester_payload
):
    second_payload = {
        **semester_payload,
        "name": f"Second-{uuid4().hex[:10]}"
    }

    second_id = None

    try:
        response = client.post(
            BASE_URL,
            json=second_payload
        )

        assert response.status_code == 201

        second_id = response.get_json()["data"]["id"]

        response = client.put(
            f"{BASE_URL}/{second_id}",
            json=semester_payload
        )

        assert response.status_code == 409

        assert response.get_json()["error"]["code"] == (
            "CONFLICT"
        )

    finally:
        if second_id is not None:
            SemesterRepository.delete(second_id)


# ==========================================
# Nonexistent resources
# ==========================================


@pytest.fixture
def missing_semester_id(created_semester):
    semester_id = created_semester["id"]

    SemesterRepository.delete(semester_id)

    return semester_id


def test_get_nonexistent_semester(
    client,
    missing_semester_id
):
    response = client.get(
        f"{BASE_URL}/{missing_semester_id}"
    )

    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == (
        "NOT_FOUND"
    )


def test_update_nonexistent_semester(
    client,
    missing_semester_id,
    semester_payload
):
    response = client.put(
        f"{BASE_URL}/{missing_semester_id}",
        json=semester_payload
    )

    assert response.status_code == 404


def test_delete_nonexistent_semester(
    client,
    missing_semester_id
):
    response = client.delete(
        f"{BASE_URL}/{missing_semester_id}"
    )

    assert response.status_code == 404


# ==========================================
# HTTP request robustness
# ==========================================


def test_invalid_json_object(client):
    response = client.post(
        BASE_URL,
        json=["invalid", "payload"]
    )

    assert response.status_code == 400


def test_malformed_json(client):
    response = client.post(
        BASE_URL,
        data='{"name":',
        content_type="application/json"
    )

    assert response.status_code == 400


def test_unsupported_content_type(client):
    response = client.post(
        BASE_URL,
        data="invalid request",
        content_type="text/plain"
    )

    assert response.status_code == 415


def test_method_not_allowed(client):
    response = client.patch(BASE_URL)

    assert response.status_code == 405
    assert "Allow" in response.headers


# ==========================================
# Foreign key integrity
# ==========================================


def test_delete_semester_with_enrollments(
    client,
    created_semester
):
    semester_id = created_semester["id"]

    student_id = None
    enrollment_id = None

    try:
        # Use an existing course without modifying it.
        with get_cursor() as cursor:
            cursor.execute(
                """
                SELECT id, department_id
                FROM courses
                ORDER BY id
                LIMIT 1
                """
            )

            course = cursor.fetchone()

        assert course is not None, (
            "At least one seeded course is required."
        )

        student_id = StudentRepository.create(
            name="Test Semester Student",
            city="Patna",
            email=f"{uuid4().hex}@example.com",
            age=22,
            department_id=course["department_id"]
        )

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
                (
                    student_id,
                    course["id"],
                    semester_id
                )
            )

            enrollment_id = cursor.lastrowid

        response = client.delete(
            f"{BASE_URL}/{semester_id}"
        )

        assert response.status_code == 409

        assert response.get_json()["error"]["code"] == (
            "CONFLICT"
        )

        assert SemesterRepository.exists(semester_id)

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
        # Delete child records before parent records.
        if enrollment_id is not None:
            with get_cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM enrollments
                    WHERE id = %s
                    """,
                    (enrollment_id,)
                )

        if student_id is not None:
            StudentRepository.delete(student_id)
