from fastapi.testclient import TestClient

from backend.main import app
from backend.app.api.chat_api import chat_service
from backend.app.providers.evidence._result import EvidenceResult


def test_chat_api_returns_evidence(monkeypatch):

    evidence = [
        EvidenceResult(
            claim="Test claim",
            status="VERIFIED",
            confidence=0.95,
            evidence=["Test source"],
            reasoning="Test verification",
        )
    ]

    fake_result = type(
        "FakeResult",
        (),
        {
            "status": "success",
            "response": "Test answer with evidence.",
            "provider": "test",
            "agent": None,
            "evidence": evidence,
        },
    )()

    monkeypatch.setattr(
        chat_service,
        "chat",
        lambda prompt: fake_result,
    )

    client = TestClient(app)

    response = client.post(
        "/chat",
        json={"prompt": "test"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["response"] == "Test answer with evidence."
    assert data["evidence"]

    assert data["evidence"][0]["claim"] == "Test claim"
    assert data["evidence"][0]["status"] == "VERIFIED"
    assert data["evidence"][0]["confidence"] == 0.95
    assert data["evidence"][0]["evidence"] == ["Test source"]
    assert data["evidence"][0]["reasoning"] == "Test verification"
