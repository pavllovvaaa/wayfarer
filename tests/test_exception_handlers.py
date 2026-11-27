import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from app.core.exceptions import register_exception_handlers

@pytest.fixture
def exception_client():
    app = FastAPI()

    register_exception_handlers(app)

    @app.get("/http-error")
    def http_error():
        raise HTTPException(
            status_code=404,
            detail="Resource not found"
        )

    @app.get("/validation/{item_id}")
    def validation_error(item_id: int):
        return {"item_id": item_id}

    @app.get("/unexpected-error")
    def unexpected_error():
        raise RuntimeError("Secret internal information")

    with TestClient(
        app,
        raise_server_exceptions=False
    ) as client:
        yield client

def test_http_exception_handler(exception_client):
    response = exception_client.get("/http-error")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Resource not found"
    }

def test_validation_exception_handler(exception_client):
    response = exception_client.get("/validation/not-a-number")

    assert response.status_code == 422
    assert "detail" in response.json()
    assert isinstance(response.json()["detail"], list)

def test_unexpected_exception_handler(exception_client):
    response = exception_client.get("/unexpected-error")

    assert response.status_code == 500
    assert response.json() == {
        "detail": "Internal server error"
    }

    assert "Secret internal information" not in response.text
