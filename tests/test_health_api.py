import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app({
        "TESTING": True
    })

    with app.test_client() as client:
        yield client


def test_health_check(client):

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"


def test_database_health_check(client):

    response = client.get(
        "/api/v1/health/database"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "success"