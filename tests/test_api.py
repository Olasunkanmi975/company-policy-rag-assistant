from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_paternity_leave():
    response = client.post("/ask", json={"question": "How much paternity leave do I get?"})
    assert response.status_code == 200
    data = response.json()
    assert data["answered"] is True
    assert data["citations"][0]["doc_id"] == "08_parental_leave_policy"
    assert data["citations"][0]["section"] == "2"

def test_unknown_question_refused():
    response = client.post("/ask", json={"question": "What is the vesting schedule for employee stock options?"})
    assert response.status_code == 200
    assert response.json()["answered"] is False
    assert response.json()["citations"] == []

def test_empty_question_rejected():
    response = client.post("/ask", json={"question": "   "})
    assert response.status_code == 422
