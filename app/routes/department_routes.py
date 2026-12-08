from flask import Blueprint, request, url_for

from app.services.department_service import (
    DepartmentService
)

from app.exceptions import ValidationError
from app.utils.responses import success_response


department_bp = Blueprint(
    "departments",
    __name__
)


def get_department_payload():

    data = request.get_json()

    if not isinstance(data, dict):
        raise ValidationError(
            "Request body must be a JSON object."
        )

    return {
        "name": data.get("name"),
        "code": data.get("code")
    }


@department_bp.route(
    "/departments",
    methods=["GET"]
)
def get_departments():

    departments = (
        DepartmentService.get_all_departments()
    )

    return success_response(
        data=departments,
        message="Departments retrieved successfully"
    )


@department_bp.route(
    "/departments/<int:department_id>",
    methods=["GET"]
)
def get_department(department_id):

    department = DepartmentService.get_department(
        department_id
    )

    return success_response(
        data=department,
        message="Department retrieved successfully"
    )


@department_bp.route(
    "/departments",
    methods=["POST"]
)
def create_department():

    payload = get_department_payload()

    department_id = DepartmentService.add_department(
        **payload
    )

    department = DepartmentService.get_department(
        department_id
    )

    response, status_code = success_response(
        data=department,
        message="Department created successfully",
        status_code=201
    )

    response.headers["Location"] = url_for(
        "departments.get_department",
        department_id=department_id
    )

    return response, status_code


@department_bp.route(
    "/departments/<int:department_id>",
    methods=["PUT"]
)
def update_department(department_id):

    payload = get_department_payload()

    department = DepartmentService.update_department(
        department_id,
        **payload
    )

    return success_response(
        data=department,
        message="Department updated successfully"
    )


@department_bp.route(
    "/departments/<int:department_id>",
    methods=["DELETE"]
)
def delete_department(department_id):

    DepartmentService.delete_department(
        department_id
    )

    return success_response(
        message="Department deleted successfully"
    )