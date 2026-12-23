import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
FEATURES = [
    "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
    "thalach", "exang", "oldpeak", "slope", "ca", "thal",
]
EXAMPLE = dict(zip(FEATURES, [52, 1, 1, 125, 215, 0, 1, 165, 0, 0.8, 2, 0, 2], strict=True))


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_model_info():
    response = client.get("/info")
    assert response.status_code == 200
    assert response.json() == {"model_type": "RandomForestClassifier", "features": FEATURES}


def test_root_redirects_to_swagger():
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/docs"


def test_swagger():
    assert "Swagger UI" in client.get("/docs").text
    paths = client.get("/openapi.json").json()["paths"]
    assert "post" in paths["/predict"]


@pytest.mark.parametrize(
    "values, expected",
    [
        (EXAMPLE, True),
        (dict(zip(FEATURES, [62, 1, 0, 145, 270, 1, 0, 115, 1, 2.5, 1, 2, 3], strict=True)), False),
    ],
)
def test_prediction_ignores_json_key_order(values, expected):
    response = client.post("/predict", json=dict(reversed(values.items())))
    assert response.status_code == 200
    assert list(response.json()) == ["heart_disease"]
    assert response.json()["heart_disease"] is expected


@pytest.mark.parametrize(
    "changes",
    [{"age": -1}, {"cp": 4}, {"sex": True}, {"oldpeak": "abc"}, {"target": 1}],
)
def test_invalid_input(changes):
    response = client.post("/predict", json=EXAMPLE | changes)
    assert response.status_code == 422


def test_missing_input():
    response = client.post("/predict", json={})
    assert response.status_code == 422
