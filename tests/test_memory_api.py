from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_memory_api_remember_recall():

    key = "__pytest_api_memory__"

    response = client.post(
        "/memory/remember",
        params={
            "key": key,
            "value": "api_value",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "saved"

    response = client.get(
        "/memory/recall",
        params={
            "key": key,
        },
    )

    assert response.status_code == 200
    assert response.json()["value"] == "api_value"


def test_memory_api_development_history():

    response = client.post(
        "/memory/development",
        params={
            "event_type": "decision",
            "title": "__pytest_api_decision__",
            "description": "API integration test",
            "reason": "Verify external agent access",
            "component": "memory_api",
            "result": "API works",
            "version": "52C",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "__pytest_api_decision__"
    assert data["reason"] == "Verify external agent access"
    assert data["component"] == "memory_api"

    event_id = data["id"]

    response = client.get(
        f"/memory/development/{event_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == event_id

    response = client.delete(
        f"/memory/development/{event_id}"
    )

    assert response.status_code == 200
    assert response.json()["deleted"] is True
