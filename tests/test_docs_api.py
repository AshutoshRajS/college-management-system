
import re

import pytest
import yaml

from openapi_spec_validator import validate

from app import create_app


@pytest.fixture
def app():
    return create_app({"TESTING": True})


@pytest.fixture
def client(app):
    with app.test_client() as client:
        yield client


def test_swagger_ui(client):
    response = client.get("/docs")

    assert response.status_code == 200
    assert b"swagger-ui" in response.data


def test_openapi_spec_available(client):
    response = client.get("/openapi.yaml")

    assert response.status_code == 200

    spec = yaml.safe_load(response.data)

    assert spec["openapi"] == "3.0.3"
    assert "paths" in spec


def test_openapi_spec_valid(client):
    response = client.get("/openapi.yaml")

    assert response.status_code == 200

    spec = yaml.safe_load(response.data)

    validate(spec)


def test_openapi_matches_registered_routes(app, client):
    response = client.get("/openapi.yaml")

    assert response.status_code == 200

    spec = yaml.safe_load(response.data)

    http_methods = {
        "get",
        "post",
        "put",
        "patch",
        "delete"
    }

    documented_routes = set()

    for path, operations in spec["paths"].items():
        for method in operations:
            if method in http_methods:
                documented_routes.add(
                    (method.upper(), path)
                )

    registered_routes = set()

    for rule in app.url_map.iter_rules():
        if not rule.rule.startswith("/api/v1/"):
            continue

        path = rule.rule.removeprefix("/api/v1")

        path = re.sub(
            r"<(?:[^:>]+:)?([^>]+)>",
            r"{\1}",
            path
        )

        for method in rule.methods:
            if method.lower() in http_methods:
                registered_routes.add(
                    (method, path)
                )

    missing = registered_routes - documented_routes
    extra = documented_routes - registered_routes

    assert documented_routes == registered_routes, (
        f"Undocumented routes: {missing}; "
        f"Unregistered documented routes: {extra}"
    )


def test_semester_openapi_request_schema(client):
    response = client.get("/openapi.yaml")

    assert response.status_code == 200

    spec = yaml.safe_load(response.data)

    schema = spec["components"]["schemas"]["SemesterInput"]

    assert schema["type"] == "object"

    assert set(schema["required"]) == {
        "name",
        "start_date",
        "end_date"
    }

    properties = schema["properties"]

    assert properties["name"]["type"] == "string"

    for field in ("start_date", "end_date"):
        assert properties[field]["type"] == "string"
        assert properties[field]["format"] == "date"


def test_semester_openapi_name_length(client):
    from app.services.semester_service import SemesterService

    response = client.get("/openapi.yaml")

    assert response.status_code == 200

    spec = yaml.safe_load(response.data)

    name_schema = (
        spec["components"]["schemas"]
        ["SemesterInput"]["properties"]["name"]
    )

    assert name_schema["maxLength"] == (
        SemesterService.MAX_NAME_LENGTH
    )


def test_semester_openapi_request_body(client):
    response = client.get("/openapi.yaml")

    assert response.status_code == 200

    spec = yaml.safe_load(response.data)

    request_body = (
        spec["components"]["requestBodies"]["SemesterBody"]
    )

    assert request_body["required"] is True

    assert (
        request_body["content"]["application/json"]
        ["schema"]["$ref"]
        == "#/components/schemas/SemesterInput"
    )


def test_semester_openapi_response_codes(client):
    response = client.get("/openapi.yaml")

    assert response.status_code == 200

    spec = yaml.safe_load(response.data)

    paths = spec["paths"]

    expected = {
        ("/semesters", "get"): {
            "200", "500"
        },
        ("/semesters", "post"): {
            "201", "400", "409", "415", "500"
        },
        ("/semesters/{semester_id}", "get"): {
            "200", "404", "500"
        },
        ("/semesters/{semester_id}", "put"): {
            "200", "400", "404", "409", "415", "500"
        },
        ("/semesters/{semester_id}", "delete"): {
            "200", "404", "409", "500"
        }
    }

    for (path, method), expected_codes in expected.items():
        actual_codes = set(
            paths[path][method]["responses"]
        )

        assert expected_codes.issubset(actual_codes), (
            f"Missing response codes for {method.upper()} "
            f"{path}: {expected_codes - actual_codes}"
        )
