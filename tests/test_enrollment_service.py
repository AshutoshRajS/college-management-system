
from unittest.mock import patch, MagicMock

import pytest

from app.services.enrollment_service import EnrollmentService

from app.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError
)


@pytest.fixture
def repositories():
    with (
        patch(
            "app.services.enrollment_service.StudentRepository"
        ) as students,
        patch(
            "app.services.enrollment_service.CourseRepository"
        ) as courses,
        patch(
            "app.services.enrollment_service.SemesterRepository"
        ) as semesters,
        patch(
            "app.services.enrollment_service.EnrollmentRepository"
        ) as enrollments
    ):
        students.find_by_id.return_value = {
            "id": 1,
            "name": "Test Student"
        }

        courses.exists.return_value = True
        semesters.exists.return_value = True

        enrollments.find_by_id.return_value = {
            "id": 10,
            "student_id": 1,
            "course_id": 2,
            "semester_id": 3
        }

        enrollments.find_by_combination.return_value = None
        enrollments.has_academic_records.return_value = False
        enrollments.update.return_value = 1
        enrollments.delete.return_value = 1
        enrollments.create.return_value = 25

        yield {
            "students": students,
            "courses": courses,
            "semesters": semesters,
            "enrollments": enrollments
        }


@pytest.fixture
def valid_payload():
    return {
        "student_id": 1,
        "course_id": 2,
        "semester_id": 3
    }


# ==========================================
# ID validation
# ==========================================


@pytest.mark.parametrize(
    "value",
    [None, 0, -1, 1.5, "1", True, False, [], {}]
)
def test_invalid_student_id(value):
    with pytest.raises(ValidationError):
        EnrollmentService.validate_id(
            value,
            "Student ID"
        )


@pytest.mark.parametrize(
    "value",
    [None, 0, -1, 1.5, "1", True, False]
)
def test_invalid_course_id(value):
    with pytest.raises(ValidationError):
        EnrollmentService.validate_id(
            value,
            "Course ID"
        )


@pytest.mark.parametrize(
    "value",
    [None, 0, -1, 1.5, "1", True, False]
)
def test_invalid_semester_id(value):
    with pytest.raises(ValidationError):
        EnrollmentService.validate_id(
            value,
            "Semester ID"
        )


def test_valid_positive_integer():
    EnrollmentService.validate_id(1, "Enrollment ID")


# ==========================================
# Foreign key validation
# ==========================================


def test_student_does_not_exist(repositories):
    repositories["students"].find_by_id.return_value = None

    with pytest.raises(ValidationError):
        EnrollmentService.validate_student(99)


def test_course_does_not_exist(repositories):
    repositories["courses"].exists.return_value = False

    with pytest.raises(ValidationError):
        EnrollmentService.validate_course(99)


def test_semester_does_not_exist(repositories):
    repositories["semesters"].exists.return_value = False

    with pytest.raises(ValidationError):
        EnrollmentService.validate_semester(99)


def test_valid_enrollment_validation(
    repositories,
    valid_payload
):
    result = EnrollmentService.validate_enrollment(
        **valid_payload
    )

    assert result == valid_payload

    repositories["students"].find_by_id.assert_called_once_with(1)
    repositories["courses"].exists.assert_called_once_with(2)
    repositories["semesters"].exists.assert_called_once_with(3)


def test_invalid_student_stops_enrollment_validation(
    repositories,
    valid_payload
):
    repositories["students"].find_by_id.return_value = None

    with pytest.raises(ValidationError):
        EnrollmentService.validate_enrollment(
            **valid_payload
        )

    repositories["courses"].exists.assert_not_called()
    repositories["semesters"].exists.assert_not_called()


# ==========================================
# Filter validation
# ==========================================


def test_no_filter_validation(repositories):
    result = EnrollmentService.validate_filters()

    assert result == {
        "student_id": None,
        "course_id": None,
        "semester_id": None
    }


@pytest.mark.parametrize(
    "field",
    ["student_id", "course_id", "semester_id"]
)
def test_each_filter_is_validated(
    repositories,
    field
):
    payload = {field: 1}

    result = EnrollmentService.validate_filters(
        **payload
    )

    assert result[field] == 1


def test_invalid_filter_stops_query(repositories):
    repositories["students"].find_by_id.return_value = None

    with pytest.raises(ValidationError):
        EnrollmentService.get_all_enrollments(
            student_id=99
        )

    repositories["enrollments"].find_all.assert_not_called()


def test_get_all_enrollments(repositories):
    expected = [
        {"id": 1},
        {"id": 2}
    ]

    repositories["enrollments"].find_all.return_value = expected

    result = EnrollmentService.get_all_enrollments()

    assert result == expected
    repositories["enrollments"].find_all.assert_called_once_with(
        student_id=None,
        course_id=None,
        semester_id=None
    )


def test_get_enrollments_with_filters(
    repositories
):
    EnrollmentService.get_all_enrollments(
        student_id=1,
        semester_id=3
    )

    repositories["enrollments"].find_all.assert_called_once_with(
        student_id=1,
        course_id=None,
        semester_id=3
    )


# ==========================================
# Retrieve enrollment
# ==========================================


def test_get_enrollment(repositories):
    result = EnrollmentService.get_enrollment(10)

    assert result["id"] == 10


def test_get_missing_enrollment(repositories):
    repositories["enrollments"].find_by_id.return_value = None

    with pytest.raises(NotFoundError):
        EnrollmentService.get_enrollment(99)


def test_get_enrollment_rejects_invalid_id():
    with pytest.raises(ValidationError):
        EnrollmentService.get_enrollment(-1)


# ==========================================
# Create enrollment
# ==========================================


def test_add_enrollment(
    repositories,
    valid_payload
):
    result = EnrollmentService.add_enrollment(
        **valid_payload
    )

    assert result == 25

    repositories["enrollments"].create.assert_called_once_with(
        **valid_payload
    )


def test_add_duplicate_enrollment(
    repositories,
    valid_payload
):
    repositories["enrollments"].find_by_combination.return_value = {
        "id": 10,
        **valid_payload
    }

    with pytest.raises(ConflictError):
        EnrollmentService.add_enrollment(
            **valid_payload
        )

    repositories["enrollments"].create.assert_not_called()


def test_invalid_student_prevents_creation(
    repositories,
    valid_payload
):
    repositories["students"].find_by_id.return_value = None

    with pytest.raises(ValidationError):
        EnrollmentService.add_enrollment(
            **valid_payload
        )

    repositories["enrollments"].create.assert_not_called()


def test_database_duplicate_conflict(
    repositories,
    valid_payload
):
    repositories["enrollments"].create.side_effect = ConflictError(
        "Database constraint violated."
    )

    with pytest.raises(ConflictError):
        EnrollmentService.add_enrollment(
            **valid_payload
        )


# ==========================================
# Update enrollment
# ==========================================


def test_update_enrollment(
    repositories,
    valid_payload
):
    updated = {
        **valid_payload,
        "course_id": 4
    }

    repositories["enrollments"].find_by_id.side_effect = [
        {
            "id": 10,
            **valid_payload
        },
        {
            "id": 10,
            **updated
        }
    ]

    result = EnrollmentService.update_enrollment(
        enrollment_id=10,
        **updated
    )

    assert result["course_id"] == 4

    repositories["enrollments"].update.assert_called_once_with(
        enrollment_id=10,
        **updated
    )


def test_update_missing_enrollment(
    repositories,
    valid_payload
):
    repositories["enrollments"].find_by_id.return_value = None

    with pytest.raises(NotFoundError):
        EnrollmentService.update_enrollment(
            enrollment_id=99,
            **valid_payload
        )

    repositories["enrollments"].update.assert_not_called()


def test_unchanged_update_skips_write(
    repositories,
    valid_payload
):
    result = EnrollmentService.update_enrollment(
        enrollment_id=10,
        **valid_payload
    )

    assert result["id"] == 10

    repositories["enrollments"].update.assert_not_called()
    repositories["enrollments"].has_academic_records.assert_not_called()


def test_update_blocked_after_attendance_or_results(
    repositories,
    valid_payload
):
    repositories["enrollments"].has_academic_records.return_value = True

    updated = {
        **valid_payload,
        "course_id": 4
    }

    with pytest.raises(ConflictError):
        EnrollmentService.update_enrollment(
            enrollment_id=10,
            **updated
        )

    repositories["enrollments"].update.assert_not_called()


def test_update_duplicate_combination(
    repositories,
    valid_payload
):
    updated = {
        **valid_payload,
        "course_id": 4
    }

    repositories["enrollments"].find_by_combination.return_value = {
        "id": 20,
        **updated
    }

    with pytest.raises(ConflictError):
        EnrollmentService.update_enrollment(
            enrollment_id=10,
            **updated
        )

    repositories["enrollments"].update.assert_not_called()


def test_update_database_conflict(
    repositories,
    valid_payload
):
    updated = {
        **valid_payload,
        "course_id": 4
    }

    repositories["enrollments"].update.side_effect = ConflictError(
        "Database constraint violated."
    )

    with pytest.raises(ConflictError):
        EnrollmentService.update_enrollment(
            enrollment_id=10,
            **updated
        )


def test_update_with_invalid_reference(
    repositories,
    valid_payload
):
    repositories["courses"].exists.return_value = False

    with pytest.raises(ValidationError):
        EnrollmentService.update_enrollment(
            enrollment_id=10,
            **valid_payload
        )

    repositories["enrollments"].update.assert_not_called()


# ==========================================
# Delete enrollment
# ==========================================


def test_delete_enrollment(repositories):
    result = EnrollmentService.delete_enrollment(10)

    assert result == 1

    repositories["enrollments"].delete.assert_called_once_with(10)


def test_delete_missing_enrollment(repositories):
    repositories["enrollments"].find_by_id.return_value = None

    with pytest.raises(NotFoundError):
        EnrollmentService.delete_enrollment(99)

    repositories["enrollments"].delete.assert_not_called()


def test_delete_with_academic_records_conflict(
    repositories
):
    repositories["enrollments"].delete.side_effect = ConflictError(
        "Database constraint violated."
    )

    with pytest.raises(ConflictError):
        EnrollmentService.delete_enrollment(10)
