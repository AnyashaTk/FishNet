from fastapi.testclient import TestClient

from fishnet.api import app


def test_health_without_model(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    client = TestClient(app)
    assert client.get("/health").json() == {"model_exists": False}
    response = client.post(
        "/predict",
        json={
            "points": [{"ship": 1, "record": 1, "time": "00:00:00", "latitude": 0, "longitude": 0}]
        },
    )
    assert response.status_code == 503


def test_api_validates_request(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    client = TestClient(app)
    assert client.post("/predict", json={"points": []}).status_code == 422
