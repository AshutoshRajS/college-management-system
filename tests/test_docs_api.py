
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
