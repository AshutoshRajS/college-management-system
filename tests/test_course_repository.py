
from uuid import uuid4

import pytest

from app.repositories.course_repository import CourseRepository
from app.repositories.department_repository import DepartmentRepository
from app.exceptions import ConflictError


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
def created_course(course_payload):
    course_id = CourseRepository.create(**course_payload)

    try:
        yield course_id
    finally:
        CourseRepository.delete(course_id)


def test_create_and_read_course(created_course, course_payload):
    course = CourseRepository.find_by_id(created_course)

    assert course is not None
    assert course["id"] == created_course
    assert course["code"] == course_payload["code"]
    assert course["name"] == course_payload["name"]
    assert course["credits"] == course_payload["credits"]
    assert course["department_id"] == course_payload["department_id"]


def test_find_all_courses(created_course):
    courses = CourseRepository.find_all()

    assert any(
        course["id"] == created_course
        for course in courses
    )


def test_find_course_by_code(created_course, course_payload):
    course = CourseRepository.find_by_code(
        course_payload["code"]
    )

    assert course is not None
    assert course["id"] == created_course


def test_find_courses_by_department(
    created_course,
    department_id
):
    courses = CourseRepository.find_by_department(
        department_id
    )

    assert any(
        course["id"] == created_course
        for course in courses
    )

    assert all(
        course["department_id"] == department_id
        for course in courses
    )


def test_course_department_join(created_course):
    course = CourseRepository.find_by_id(created_course)

    department = DepartmentRepository.get_by_id(
        course["department_id"]
    )

    assert course["department_name"] == department["name"]
    assert course["department_code"] == department["code"]


def test_course_exists(created_course):
    assert CourseRepository.exists(created_course) is True


def test_course_does_not_exist():
    assert CourseRepository.exists(-1) is False


def test_find_nonexistent_course():
    assert CourseRepository.find_by_id(-1) is None


def test_update_course(created_course, course_payload):
    updated = CourseRepository.update(
        course_id=created_course,
        code=course_payload["code"],
        name="Advanced Software Engineering",
        credits=4,
        department_id=course_payload["department_id"]
    )

    assert updated == 1

    course = CourseRepository.find_by_id(created_course)

    assert course["name"] == "Advanced Software Engineering"
    assert course["credits"] == 4


def test_delete_course(created_course):
    deleted = CourseRepository.delete(created_course)

    assert deleted == 1
    assert CourseRepository.find_by_id(created_course) is None
    assert CourseRepository.exists(created_course) is False


def test_delete_nonexistent_course():
    assert CourseRepository.delete(-1) == 0


def test_count_courses(course_payload):
    initial_count = CourseRepository.count()

    course_id = CourseRepository.create(**course_payload)

    try:
        assert CourseRepository.count() == initial_count + 1
    finally:
        CourseRepository.delete(course_id)

    assert CourseRepository.count() == initial_count


def test_duplicate_course_code(created_course, course_payload):
    with pytest.raises(ConflictError):
        CourseRepository.create(**course_payload)
