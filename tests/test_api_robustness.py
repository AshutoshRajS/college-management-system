from uuid import uuid4

import pytest

from app import create_app
from app.exceptions import DatabaseError

from app.repositories.student_repository import (
    StudentRepository
)

from app.repositories.department_repository import (
    DepartmentRepository
)


@pytest.fixture
def client():

    app = create_app({
        "TESTING": True
    })

    with app.test_client() as client:
        yield client


@pytest.fixture
def student_payload():

    return {
        "name": "Robustness Test Student",
        "city": "Patna",
        "email": f"{uuid4().hex[:12]}@test.com",
        "age": 22,
        "department_id": None
    }


@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/v1/students",
        "/api/v1/departments"
    ]
)
def test_malformed_json(client, endpoint):

    response = client.post(
        endpoint,
        data='{"name": "Invalid JSON"',
        content_type="application/json"
    )

    assert response.status_code == 400
    assert response.is_json
    assert response.get_json()["status"] == "error"


@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/v1/students",
        "/api/v1/departments"
    ]
)
def test_unsupported_content_type(client, endpoint):

    response = client.post(
        endpoint,
        data="plain text request",
        content_type="text/plain"
    )

    assert response.status_code == 415
    assert response.is_json


@pytest.mark.parametrize(
    "field",
    ["name", "city", "email", "age"]
)
def test_missing_student_field(
    client,
    student_payload,
    field
):

    student_payload.pop(field)

    response = client.post(
        "/api/v1/students",
        json=student_payload
    )

    assert response.status_code == 400

    assert (
        response.get_json()["error"]["code"]
        == "VALIDATION_ERROR"
    )


@pytest.mark.parametrize(
    "age",
    ["22", 22.5, True, None]
)
def test_invalid_age_type(
    client,
    student_payload,
    age
):

    student_payload["age"] = age

    response = client.post(
        "/api/v1/students",
        json=student_payload
    )

    assert response.status_code == 400


@pytest.mark.parametrize(
    "field",
    ["name", "code"]
)
def test_missing_department_field(client, field):

    payload = {
        "name": "Test Department",
        "code": "TEST01"
    }

    payload.pop(field)

    response = client.post(
        "/api/v1/departments",
        json=payload
    )

    assert response.status_code == 400


def test_method_not_allowed_header(client):

    response = client.post("/api/v1/health")

    assert response.status_code == 405
    assert "Allow" in response.headers
    assert "GET" in response.headers["Allow"]


def test_student_location_header(
    client,
    student_payload
):

    response = client.post(
        "/api/v1/students",
        json=student_payload
    )

    assert response.status_code == 201

    student_id = response.get_json()["data"]["id"]

    try:

        assert response.headers["Location"] == (
            f"/api/v1/students/{student_id}"
        )

        get_response = client.get(
            response.headers["Location"]
        )

        assert get_response.status_code == 200

    finally:

        StudentRepository.delete(student_id)


def test_department_location_header(client):

    token = uuid4().hex[:8]

    response = client.post(
        "/api/v1/departments",
        json={
            "name": f"Header Test {token}",
            "code": f"T{token}".upper()
        }
    )

    assert response.status_code == 201

    department_id = response.get_json()["data"]["id"]

    try:

        assert response.headers["Location"] == (
            f"/api/v1/departments/{department_id}"
        )

        get_response = client.get(
            response.headers["Location"]
        )

        assert get_response.status_code == 200

    finally:

        DepartmentRepository.delete(department_id)


def test_database_health_failure(
    client,
    monkeypatch
):

    def simulate_database_failure():

        raise DatabaseError(
            "Simulated database connection failure"
        )

    monkeypatch.setattr(
        "app.routes.health_routes.get_cursor",
        simulate_database_failure
    )

    response = client.get(
        "/api/v1/health/database"
    )

    assert response.status_code == 503
    assert response.get_json()["status"] == "error"

    assert "Simulated" not in (
        response.get_json()["message"]
    )


def test_database_operation_failure(
    client,
    monkeypatch
):

    def simulate_database_failure():

        raise DatabaseError(
            "Sensitive internal database details"
        )

    monkeypatch.setattr(
        StudentRepository,
        "find_all",
        staticmethod(simulate_database_failure)
    )

    response = client.get("/api/v1/students")

    assert response.status_code == 500

    data = response.get_json()

    assert data["error"]["code"] == "DATABASE_ERROR"

    assert "Sensitive internal" not in data["message"]


def test_server_health_without_database(
    client,
    monkeypatch
):

    def simulate_database_failure():

        raise DatabaseError("Database unavailable")

    monkeypatch.setattr(
        "app.routes.health_routes.get_cursor",
        simulate_database_failure
    )

    app_response = client.get("/api/v1/health")

    db_response = client.get(
        "/api/v1/health/database"
    )

    assert app_response.status_code == 200
    assert db_response.status_code == 503