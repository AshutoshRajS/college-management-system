from uuid import uuid4

import pytest

from app import create_app

from app.repositories.department_repository import (
    DepartmentRepository
)

from app.repositories.student_repository import (
    StudentRepository
)


@pytest.fixture
def client():

    app = create_app({
        "TESTING": True
    })

    with app.test_client() as client:
        yield client


@pytest.fixture
def department_payload():

    token = uuid4().hex[:8]

    return {
        "name": f"Test Department {token}",
        "code": f"T{token}".upper()
    }


@pytest.fixture
def created_department(client, department_payload):

    response = client.post(
        "/api/v1/departments",
        json=department_payload
    )

    assert response.status_code == 201

    department = response.get_json()["data"]

    try:
        yield department

    finally:
        DepartmentRepository.delete(
            department["id"]
        )


def test_get_departments(client):

    response = client.get(
        "/api/v1/departments"
    )

    assert response.status_code == 200

    assert isinstance(
        response.get_json()["data"],
        list
    )


def test_create_department(
    client,
    created_department
):

    assert created_department["id"] > 0
    assert created_department["code"].startswith("T")


def test_get_department(
    client,
    created_department
):

    department_id = created_department["id"]

    response = client.get(
        f"/api/v1/departments/{department_id}"
    )

    assert response.status_code == 200

    assert (
        response.get_json()["data"]["id"]
        == department_id
    )


def test_update_department(
    client,
    created_department
):

    department_id = created_department["id"]

    payload = {
        "name": f"Updated {uuid4().hex[:8]}",
        "code": created_department["code"]
    }

    response = client.put(
        f"/api/v1/departments/{department_id}",
        json=payload
    )

    assert response.status_code == 200

    assert (
        response.get_json()["data"]["name"]
        == payload["name"]
    )


def test_delete_department(
    client,
    created_department
):

    department_id = created_department["id"]

    response = client.delete(
        f"/api/v1/departments/{department_id}"
    )

    assert response.status_code == 200

    response = client.get(
        f"/api/v1/departments/{department_id}"
    )

    assert response.status_code == 404


def test_empty_department_name(
    client,
    department_payload
):

    department_payload["name"] = ""

    response = client.post(
        "/api/v1/departments",
        json=department_payload
    )

    assert response.status_code == 400

    assert (
        response.get_json()["error"]["code"]
        == "VALIDATION_ERROR"
    )


def test_invalid_department_code(
    client,
    department_payload
):

    department_payload["code"] = "AI@01"

    response = client.post(
        "/api/v1/departments",
        json=department_payload
    )

    assert response.status_code == 400


def test_duplicate_department_code(
    client,
    created_department
):

    payload = {
        "name": f"Duplicate {uuid4().hex[:8]}",
        "code": created_department["code"]
    }

    response = client.post(
        "/api/v1/departments",
        json=payload
    )

    assert response.status_code == 409

    assert (
        response.get_json()["error"]["code"]
        == "CONFLICT"
    )


def test_duplicate_department_name(
    client,
    created_department
):

    payload = {
        "name": created_department["name"],
        "code": f"D{uuid4().hex[:8]}".upper()
    }

    response = client.post(
        "/api/v1/departments",
        json=payload
    )

    assert response.status_code == 409


def test_department_not_found(
    client,
    created_department
):

    department_id = created_department["id"]

    DepartmentRepository.delete(department_id)

    response = client.get(
        f"/api/v1/departments/{department_id}"
    )

    assert response.status_code == 404


def test_invalid_json_body(client):

    response = client.post(
        "/api/v1/departments",
        json=["invalid", "payload"]
    )

    assert response.status_code == 400


def test_create_student_with_department(
    client,
    created_department
):

    payload = {
        "name": "Department Integration Student",
        "city": "Patna",
        "email": f"{uuid4().hex[:12]}@test.com",
        "age": 22,
        "department_id": created_department["id"]
    }

    student_id = None

    try:

        response = client.post(
            "/api/v1/students",
            json=payload
        )

        assert response.status_code == 201

        student = response.get_json()["data"]

        student_id = student["id"]

        assert (
            student["department_id"]
            == created_department["id"]
        )

    finally:

        if student_id is not None:
            StudentRepository.delete(student_id)


def test_create_student_with_invalid_department(
    client,
    created_department
):

    department_id = created_department["id"]

    DepartmentRepository.delete(department_id)

    payload = {
        "name": "Invalid Department Student",
        "city": "Patna",
        "email": f"{uuid4().hex[:12]}@test.com",
        "age": 22,
        "department_id": department_id
    }

    response = client.post(
        "/api/v1/students",
        json=payload
    )

    assert response.status_code == 400

    assert (
        response.get_json()["error"]["code"]
        == "VALIDATION_ERROR"
    )