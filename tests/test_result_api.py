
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


# ---------------------------------------------------------
# Fixtures
# ---------------------------------------------------------

@pytest.fixture
def client():
    app = create_app({"TESTING": True})

    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def enrollment_setup():
    """Create temporary department, student, course and semester."""

    token = uuid4().hex[:8]

    department_id = DepartmentRepository.create(
        name=f"Result Test {token}",
        code=f"RT{token[:6]}".upper(),
    )

    student_id = None
    course_id = None
    semester_id = None

    try:
        student_id = StudentRepository.create(
            name="Result Test Student",
            city="Bhubaneswar",
            email=f"result-{token}@example.com",
            age=22,
            department_id=department_id,
        )

        course_id = CourseRepository.create(
            code=f"RT{token[:6]}".upper(),
            name="Result Test Course",
            credits=3,
            department_id=department_id,
        )

        semester_id = SemesterRepository.create(
            name=f"Result Semester {token}",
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
        # Child records are cleaned by dependent fixtures first.
        if course_id is not None:
            CourseRepository.delete(course_id)

        if semester_id is not None:
            SemesterRepository.delete(semester_id)

        if student_id is not None:
            StudentRepository.delete(student_id)

        DepartmentRepository.delete(department_id)


@pytest.fixture
def created_enrollment(enrollment_setup):
    """Create one enrollment for result tests."""

    enrollment_id = EnrollmentRepository.create(
        student_id=enrollment_setup["student_id"],
        course_id=enrollment_setup["course_id"],
        semester_id=enrollment_setup["semester_id"],
    )

    yield enrollment_id

    EnrollmentRepository.delete(enrollment_id)


@pytest.fixture
def created_result(created_enrollment):
    """Create one result for tests."""

    result_id = ResultRepository.create(
        enrollment_id=created_enrollment,
        exam_type="midterm",
        marks=Decimal("75.00"),
        max_marks=Decimal("100.00"),
    )

    yield result_id

    ResultRepository.delete(result_id)


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

def result_payload(
    enrollment_id,
    exam_type="midterm",
    marks=75.00,
    max_marks=100.00,
):
    return {
        "enrollment_id": enrollment_id,
        "exam_type": exam_type,
        "marks": marks,
        "max_marks": max_marks,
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
# GET /api/v1/results
# ---------------------------------------------------------

def test_get_results(client):
    response = client.get("/api/v1/results")

    body = assert_success(response)

    assert isinstance(body["data"], list)


def test_get_results_with_enrollment_filter(
    client,
    created_enrollment,
    created_result,
):
    response = client.get(
        "/api/v1/results",
        query_string={
            "enrollment_id": created_enrollment,
        },
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_result


def test_get_results_with_student_filter(
    client,
    enrollment_setup,
    created_result,
):
    response = client.get(
        "/api/v1/results",
        query_string={
            "student_id": enrollment_setup["student_id"],
        },
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_result


def test_get_results_with_course_filter(
    client,
    enrollment_setup,
    created_result,
):
    response = client.get(
        "/api/v1/results",
        query_string={
            "course_id": enrollment_setup["course_id"],
        },
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_result


def test_get_results_with_semester_filter(
    client,
    enrollment_setup,
    created_result,
):
    response = client.get(
        "/api/v1/results",
        query_string={
            "semester_id": enrollment_setup["semester_id"],
        },
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_result


def test_get_results_with_exam_type_filter(
    client,
    created_result,
):
    response = client.get(
        "/api/v1/results",
        query_string={
            "exam_type": "midterm",
        },
    )

    body = assert_success(response)

    assert any(
        result["id"] == created_result
        for result in body["data"]
    )


def test_get_results_with_combined_filters(
    client,
    enrollment_setup,
    created_enrollment,
    created_result,
):
    response = client.get(
        "/api/v1/results",
        query_string={
            "enrollment_id": created_enrollment,
            "student_id": enrollment_setup["student_id"],
            "course_id": enrollment_setup["course_id"],
            "semester_id": enrollment_setup["semester_id"],
            "exam_type": "midterm",
        },
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_result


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
def test_get_results_rejects_invalid_id_filters(
    client,
    query_string,
):
    response = client.get(
        "/api/v1/results",
        query_string=query_string,
    )

    assert_error(response, 400)


def test_get_results_rejects_invalid_exam_type(client):
    response = client.get(
        "/api/v1/results",
        query_string={
            "exam_type": "practical",
        },
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# GET /api/v1/results/<id>
# ---------------------------------------------------------

def test_get_result_by_id(
    client,
    created_result,
    created_enrollment,
):
    response = client.get(
        f"/api/v1/results/{created_result}"
    )

    body = assert_success(response)

    assert body["data"]["id"] == created_result
    assert body["data"]["enrollment_id"] == created_enrollment
    assert body["data"]["exam_type"] == "midterm"

    assert float(body["data"]["marks"]) == 75.00
    assert float(body["data"]["max_marks"]) == 100.00

    assert "student_id" in body["data"]
    assert "course_id" in body["data"]
    assert "semester_id" in body["data"]


def test_get_nonexistent_result(client):
    response = client.get(
        "/api/v1/results/999999999"
    )

    assert_error(response, 404)


def test_get_result_with_invalid_id(client):
    response = client.get(
        "/api/v1/results/0"
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# GET /api/v1/results/enrollment/<enrollment_id>
# ---------------------------------------------------------

def test_get_results_by_enrollment(
    client,
    created_enrollment,
    created_result,
):
    response = client.get(
        f"/api/v1/results/enrollment/{created_enrollment}"
    )

    body = assert_success(response)

    assert len(body["data"]) == 1
    assert body["data"][0]["id"] == created_result


def test_get_results_by_nonexistent_enrollment(client):
    response = client.get(
        "/api/v1/results/enrollment/999999999"
    )

    # ResultService currently raises ValidationError
    # when the enrollment does not exist.
    assert_error(response, 400)


def test_get_results_by_enrollment_with_invalid_id(client):
    response = client.get(
        "/api/v1/results/enrollment/0"
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# POST /api/v1/results
# ---------------------------------------------------------

def test_create_result(client, created_enrollment):
    payload = result_payload(
        created_enrollment,
        exam_type="assignment",
        marks=85.50,
        max_marks=100.00,
    )

    result_id = None

    try:
        response = client.post(
            "/api/v1/results",
            json=payload,
        )

        body = assert_success(response, 201)

        result_id = body["data"]["id"]

        assert body["data"]["enrollment_id"] == created_enrollment
        assert body["data"]["exam_type"] == "assignment"
        assert float(body["data"]["marks"]) == 85.50
        assert float(body["data"]["max_marks"]) == 100.00

        assert response.headers["Location"].endswith(
            f"/api/v1/results/{result_id}"
        )

    finally:
        if result_id is not None:
            ResultRepository.delete(result_id)


@pytest.mark.parametrize(
    "exam_type",
    [
        "assignment",
        "quiz",
        "midterm",
        "endterm",
    ],
)
def test_create_result_with_valid_exam_types(
    client,
    created_enrollment,
    exam_type,
):
    result_id = None

    try:
        response = client.post(
            "/api/v1/results",
            json=result_payload(
                created_enrollment,
                exam_type=exam_type,
            ),
        )

        body = assert_success(response, 201)

        result_id = body["data"]["id"]

        assert body["data"]["exam_type"] == exam_type

    finally:
        if result_id is not None:
            ResultRepository.delete(result_id)


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"enrollment_id": 1},
        {
            "enrollment_id": 1,
            "exam_type": "midterm",
        },
        {
            "enrollment_id": 1,
            "marks": 75,
            "max_marks": 100,
        },
        {
            "exam_type": "midterm",
            "marks": 75,
            "max_marks": 100,
        },
    ],
)
def test_create_result_rejects_missing_fields(
    client,
    payload,
):
    response = client.post(
        "/api/v1/results",
        json=payload,
    )

    assert_error(response, 400)


@pytest.mark.parametrize(
    "payload",
    [
        {
            "enrollment_id": 0,
            "exam_type": "midterm",
            "marks": 75,
            "max_marks": 100,
        },
        {
            "enrollment_id": -1,
            "exam_type": "midterm",
            "marks": 75,
            "max_marks": 100,
        },
        {
            "enrollment_id": "invalid",
            "exam_type": "midterm",
            "marks": 75,
            "max_marks": 100,
        },
        {
            "enrollment_id": None,
            "exam_type": "midterm",
            "marks": 75,
            "max_marks": 100,
        },
    ],
)
def test_create_result_rejects_invalid_enrollment_id(
    client,
    payload,
):
    response = client.post(
        "/api/v1/results",
        json=payload,
    )

    assert_error(response, 400)


@pytest.mark.parametrize(
    "exam_type",
    [
        "practical",
        "project",
        "",
        None,
        123,
    ],
)
def test_create_result_rejects_invalid_exam_type(
    client,
    created_enrollment,
    exam_type,
):
    response = client.post(
        "/api/v1/results",
        json=result_payload(
            created_enrollment,
            exam_type=exam_type,
        ),
    )

    assert_error(response, 400)


@pytest.mark.parametrize(
    "marks, max_marks",
    [
        (-1, 100),
        (101, 100),
        (75, 0),
        (75, -100),
        ("invalid", 100),
        (75, "invalid"),
        (True, 100),
        (75, False),
        ("NaN", 100),
        ("Infinity", 100),
        (75.123, 100),
        (75, 100.123),
        (10000, 10000),
        (75, 10000),
    ],
)
def test_create_result_rejects_invalid_marks(
    client,
    created_enrollment,
    marks,
    max_marks,
):
    response = client.post(
        "/api/v1/results",
        json=result_payload(
            created_enrollment,
            marks=marks,
            max_marks=max_marks,
        ),
    )

    assert_error(response, 400)


def test_create_result_with_nonexistent_enrollment(client):
    response = client.post(
        "/api/v1/results",
        json=result_payload(999999999),
    )

    # ResultService currently reports this as ValidationError.
    assert_error(response, 400)


def test_create_result_rejects_non_json_body(client):
    response = client.post(
        "/api/v1/results",
        data="enrollment_id=1",
        content_type="application/x-www-form-urlencoded",
    )

    assert_error(response, 400)


def test_create_result_rejects_json_array(client):
    response = client.post(
        "/api/v1/results",
        json=[1, 2, 3],
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# PUT /api/v1/results/<id>
# ---------------------------------------------------------

def test_update_result(
    client,
    created_result,
    created_enrollment,
):
    response = client.put(
        f"/api/v1/results/{created_result}",
        json=result_payload(
            created_enrollment,
            exam_type="endterm",
            marks=90.50,
            max_marks=100,
        ),
    )

    body = assert_success(response)

    assert body["data"]["id"] == created_result
    assert body["data"]["exam_type"] == "endterm"
    assert float(body["data"]["marks"]) == 90.50


def test_update_result_marks(
    client,
    created_result,
    created_enrollment,
):
    response = client.put(
        f"/api/v1/results/{created_result}",
        json=result_payload(
            created_enrollment,
            exam_type="midterm",
            marks=88,
            max_marks=100,
        ),
    )

    body = assert_success(response)

    assert float(body["data"]["marks"]) == 88.00


def test_update_result_with_unchanged_values(
    client,
    created_result,
    created_enrollment,
):
    response = client.put(
        f"/api/v1/results/{created_result}",
        json=result_payload(
            created_enrollment,
            exam_type="midterm",
            marks=75,
            max_marks=100,
        ),
    )

    body = assert_success(response)

    assert body["data"]["id"] == created_result


def test_update_nonexistent_result(
    client,
    created_enrollment,
):
    response = client.put(
        "/api/v1/results/999999999",
        json=result_payload(created_enrollment),
    )

    assert_error(response, 404)


def test_update_result_with_invalid_id(client):
    response = client.put(
        "/api/v1/results/0",
        json={
            "enrollment_id": 1,
            "exam_type": "midterm",
            "marks": 75,
            "max_marks": 100,
        },
    )

    assert_error(response, 400)


def test_update_result_rejects_missing_fields(
    client,
    created_result,
):
    response = client.put(
        f"/api/v1/results/{created_result}",
        json={},
    )

    assert_error(response, 400)


def test_update_result_rejects_invalid_marks(
    client,
    created_result,
    created_enrollment,
):
    response = client.put(
        f"/api/v1/results/{created_result}",
        json=result_payload(
            created_enrollment,
            marks=120,
            max_marks=100,
        ),
    )

    assert_error(response, 400)


def test_update_result_rejects_invalid_exam_type(
    client,
    created_result,
    created_enrollment,
):
    response = client.put(
        f"/api/v1/results/{created_result}",
        json=result_payload(
            created_enrollment,
            exam_type="practical",
        ),
    )

    assert_error(response, 400)


def test_update_result_rejects_nonexistent_enrollment(
    client,
    created_result,
):
    response = client.put(
        f"/api/v1/results/{created_result}",
        json=result_payload(999999999),
    )

    assert_error(response, 400)


# ---------------------------------------------------------
# DELETE /api/v1/results/<id>
# ---------------------------------------------------------

def test_delete_result(
    client,
    created_enrollment,
):
    result_id = ResultRepository.create(
        enrollment_id=created_enrollment,
        exam_type="quiz",
        marks=Decimal("20.00"),
        max_marks=Decimal("25.00"),
    )

    response = client.delete(
        f"/api/v1/results/{result_id}"
    )

    assert_success(response)

    assert ResultRepository.find_by_id(result_id) is None


def test_delete_nonexistent_result(client):
    response = client.delete(
        "/api/v1/results/999999999"
    )

    assert_error(response, 404)


def test_delete_result_with_invalid_id(client):
    response = client.delete(
        "/api/v1/results/0"
    )

    assert_error(response, 400)
