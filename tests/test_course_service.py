
from unittest.mock import patch

import pytest

from app.services.course_service import CourseService
from app.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError
)


@pytest.fixture
def valid_payload():
    return {
        "code": "CS201",
        "name": "Software Engineering",
        "credits": 3,
        "department_id": 1
    }


@pytest.mark.parametrize(
    "code",
    ["", "   ", None, 123, "A" * 16, "CS@201"]
)
def test_invalid_course_code(valid_payload, code):
    valid_payload["code"] = code

    with pytest.raises(ValidationError):
        CourseService.validate_course(**valid_payload)


@pytest.mark.parametrize(
    "name",
    ["", "   ", None, 123, "A" * 101]
)
def test_invalid_course_name(valid_payload, name):
    valid_payload["name"] = name

    with pytest.raises(ValidationError):
        CourseService.validate_course(**valid_payload)


@pytest.mark.parametrize(
    "credits",
    [0, -1, 7, 3.5, "3", True, False, None]
)
def test_invalid_credits(valid_payload, credits):
    valid_payload["credits"] = credits

    with pytest.raises(ValidationError):
        CourseService.validate_course(**valid_payload)


@pytest.mark.parametrize("credits", [1, 6])
@patch(
    "app.services.course_service.DepartmentRepository.exists",
    return_value=True
)
def test_valid_credit_boundaries(
    mock_exists,
    valid_payload,
    credits
):
    valid_payload["credits"] = credits

    CourseService.validate_course(**valid_payload)

    mock_exists.assert_called_once_with(1)


@pytest.mark.parametrize(
    "department_id",
    [0, -1, "1", 1.5, True, None]
)
def test_invalid_department_id(valid_payload, department_id):
    valid_payload["department_id"] = department_id

    with pytest.raises(ValidationError):
        CourseService.validate_course(**valid_payload)


@patch(
    "app.services.course_service.DepartmentRepository.exists",
    return_value=False
)
def test_nonexistent_department(mock_exists, valid_payload):
    with pytest.raises(
        ValidationError,
        match="Department does not exist"
    ):
        CourseService.validate_course(**valid_payload)


@patch(
    "app.services.course_service.DepartmentRepository.exists",
    return_value=True
)
def test_valid_course(mock_exists, valid_payload):
    CourseService.validate_course(**valid_payload)

    mock_exists.assert_called_once_with(1)


@patch(
    "app.services.course_service.CourseRepository.find_all"
)
def test_get_all_courses(mock_find_all):
    mock_find_all.return_value = [{"id": 1}]

    result = CourseService.get_all_courses()

    assert result == [{"id": 1}]
    mock_find_all.assert_called_once_with()


@patch(
    "app.services.course_service.CourseRepository.find_by_department"
)
@patch(
    "app.services.course_service.DepartmentRepository.exists",
    return_value=True
)
def test_filter_courses(mock_exists, mock_find):
    mock_find.return_value = [{"id": 1, "department_id": 2}]

    result = CourseService.get_all_courses(department_id=2)

    assert result == [{"id": 1, "department_id": 2}]

    mock_exists.assert_called_once_with(2)
    mock_find.assert_called_once_with(2)


@patch(
    "app.services.course_service.CourseRepository.find_by_id"
)
def test_get_course(mock_find):
    mock_find.return_value = {
        "id": 1,
        "name": "Software Engineering"
    }

    result = CourseService.get_course(1)

    assert result["id"] == 1
    mock_find.assert_called_once_with(1)


@patch(
    "app.services.course_service.CourseRepository.find_by_id",
    return_value=None
)
def test_course_not_found(mock_find):
    with pytest.raises(NotFoundError):
        CourseService.get_course(999999)


@patch(
    "app.services.course_service.CourseRepository.create",
    return_value=100
)
@patch(
    "app.services.course_service.DepartmentRepository.exists",
    return_value=True
)
def test_create_course_normalization(mock_exists, mock_create):
    course_id = CourseService.add_course(
        code="  cs201  ",
        name="  Software Engineering  ",
        credits=3,
        department_id=1
    )

    assert course_id == 100

    mock_create.assert_called_once_with(
        "CS201",
        "Software Engineering",
        3,
        1
    )


@patch(
    "app.services.course_service.CourseRepository.create"
)
def test_invalid_course_not_inserted(mock_create, valid_payload):
    valid_payload["credits"] = 10

    with pytest.raises(ValidationError):
        CourseService.add_course(**valid_payload)

    mock_create.assert_not_called()


@patch(
    "app.services.course_service.CourseRepository.create",
    side_effect=ConflictError("Database constraint violated.")
)
@patch(
    "app.services.course_service.DepartmentRepository.exists",
    return_value=True
)
def test_duplicate_course_conflict(
    mock_exists,
    mock_create,
    valid_payload
):
    with pytest.raises(ConflictError):
        CourseService.add_course(**valid_payload)


@patch(
    "app.services.course_service.CourseRepository.update",
    return_value=1
)
@patch(
    "app.services.course_service.DepartmentRepository.exists",
    return_value=True
)
@patch(
    "app.services.course_service.CourseRepository.find_by_id"
)
def test_update_course(mock_find, mock_exists, mock_update):
    mock_find.side_effect = [
        {
            "id": 1,
            "name": "Software Engineering",
            "credits": 3
        },
        {
            "id": 1,
            "name": "Advanced Software Engineering",
            "credits": 4
        }
    ]

    result = CourseService.update_course(
        course_id=1,
        code=" cs201 ",
        name=" Advanced Software Engineering ",
        credits=4,
        department_id=1
    )

    assert result["name"] == "Advanced Software Engineering"
    assert result["credits"] == 4

    mock_update.assert_called_once_with(
        1,
        "CS201",
        "Advanced Software Engineering",
        4,
        1
    )


@patch(
    "app.services.course_service.CourseRepository.update"
)
@patch(
    "app.services.course_service.CourseRepository.find_by_id",
    return_value=None
)
def test_update_nonexistent_course(
    mock_find,
    mock_update,
    valid_payload
):
    with pytest.raises(NotFoundError):
        CourseService.update_course(
            course_id=999999,
            **valid_payload
        )

    mock_update.assert_not_called()


@patch(
    "app.services.course_service.CourseRepository.delete",
    return_value=1
)
def test_delete_course(mock_delete):
    assert CourseService.delete_course(1) == 1

    mock_delete.assert_called_once_with(1)


@patch(
    "app.services.course_service.CourseRepository.delete",
    return_value=0
)
def test_delete_nonexistent_course(mock_delete):
    with pytest.raises(NotFoundError):
        CourseService.delete_course(999999)


@patch(
    "app.services.course_service.CourseRepository.delete",
    side_effect=ConflictError("Database constraint violated.")
)
def test_delete_course_conflict(mock_delete):
    with pytest.raises(ConflictError):
        CourseService.delete_course(1)
