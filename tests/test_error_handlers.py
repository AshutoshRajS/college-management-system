import pytest

from app import create_app


@pytest.fixture
def client():

    app = create_app({
        "TESTING": True
    })

    @app.route("/test/unexpected-error")
    def unexpected_error():
        raise RuntimeError("Simulated internal error")

    with app.test_client() as client:
        yield client


def test_not_found_error(client):

    response = client.get("/api/v1/unknown")

    assert response.status_code == 404

    data = response.get_json()

    assert data["status"] == "error"
    assert data["error"]["code"] == "NOT_FOUND"


def test_method_not_allowed(client):

    response = client.post("/api/v1/health")

    assert response.status_code == 405

    data = response.get_json()

    assert data["status"] == "error"
    assert data["error"]["code"] == "METHOD_NOT_ALLOWED"


def test_internal_server_error(client):

    response = client.get("/test/unexpected-error")

    assert response.status_code == 500

    data = response.get_json()

    assert data["status"] == "error"

    assert (
        data["error"]["code"]
        == "INTERNAL_SERVER_ERROR"
    )

    assert "Simulated internal error" not in data["message"]