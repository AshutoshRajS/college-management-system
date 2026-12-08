from uuid import uuid4

import pytest

from app import create_app
from app.repositories.student_repository import StudentRepository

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
        "name": "API Test Student",
        "city": "Patna",
        "email": f"api_{uuid4().hex}@example.com",
        "age": 22,
        "department_id": None
    }

@pytest.fixture
def created_student(client, student_payload):

    response = client.post(
        "/api/v1/students",
        json=student_payload
    )

    assert response.status_code == 201

    student = response.get_json()["data"]

    try:
        yield student

    finally:
        StudentRepository.delete(student["id"])

def test_get_students(client):

    response = client.get("/api/v1/students")

    assert response.status_code == 200
    assert response.get_json()["status"] == "success"
    assert isinstance(response.get_json()["data"], list)

def test_create_student(client, created_student):

    assert created_student["id"] > 0
    assert created_student["name"] == "API Test Student"
    assert created_student["age"] == 22

def test_get_student(client, created_student):

    student_id = created_student["id"]

    response = client.get(
        f"/api/v1/students/{student_id}"
    )

    assert response.status_code == 200
    assert response.get_json()["data"]["id"] == student_id

def test_update_student(client, created_student):

    student_id = created_student["id"]

    payload = {
        "name": "Updated API Student",
        "city": "Bhubaneswar",
        "email": created_student["email"],
        "age": 23,
        "department_id": None
    }

    response = client.put(
        f"/api/v1/students/{student_id}",
        json=payload
    )

    assert response.status_code == 200

    data = response.get_json()["data"]

    assert data["name"] == "Updated API Student"
    assert data["city"] == "Bhubaneswar"
    assert data["age"] == 23

def test_verify_student(client, created_student):

    student_id = created_student["id"]

    response = client.patch(
        f"/api/v1/students/{student_id}/verify"
    )

    assert response.status_code == 200
    assert response.get_json()["data"]["verified"] == 1

def test_delete_student(client, created_student):

    student_id = created_student["id"]

    response = client.delete(
        f"/api/v1/students/{student_id}"
    )

    assert response.status_code == 200

    response = client.get(
        f"/api/v1/students/{student_id}"
    )

    assert response.status_code == 404

def test_search_students(client, created_student):

    response = client.get(
        "/api/v1/students/search",
        query_string={
            "q": created_student["email"]
        }
    )

    assert response.status_code == 200

    students = response.get_json()["data"]

    assert any(
        student["id"] == created_student["id"]
        for student in students
    )

def test_invalid_age(client, student_payload):

    student_payload["age"] = 16

    response = client.post(
        "/api/v1/students",
        json=student_payload
    )

    assert response.status_code == 400

    assert (
        response.get_json()["error"]["code"]
        == "VALIDATION_ERROR"
    )

def test_student_not_found(client, created_student):

    student_id = created_student["id"]

    StudentRepository.delete(student_id)

    response = client.get(
        f"/api/v1/students/{student_id}"
    )

    assert response.status_code == 404

    assert (
        response.get_json()["error"]["code"]
        == "NOT_FOUND"
    )

def test_duplicate_email(client, created_student):

    payload = {
        "name": "Duplicate Student",
        "city": "Patna",
        "email": created_student["email"],
        "age": 22,
        "department_id": None
    }

    response = client.post(
        "/api/v1/students",
        json=payload
    )

    assert response.status_code == 409

    assert (
        response.get_json()["error"]["code"]
        == "CONFLICT"
    )

def test_invalid_json_body(client):

    response = client.post(
        "/api/v1/students",
        json=["invalid", "payload"]
    )

    assert response.status_code == 400

def test_empty_search_keyword(client):

    response = client.get(
        "/api/v1/students/search?q="
    )

    assert response.status_code == 400