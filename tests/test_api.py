from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_calculate_endpoint():
    response = client.post("/api/v1/packing/calculate", json={
        "packages": [{"id": 123, "width": 10, "height": 10, "length": 10, "weight": 5}]
    })
    assert response.status_code == 200
    assert response.json()["boxes_required"] == 1

def test_empty_input_is_valid():
    response = client.post("/api/v1/packing/calculate", json={"packages": []})
    assert response.status_code == 200
    assert response.json()["boxes_required"] == 0

def test_negative_dimension_is_rejected():
    response = client.post("/api/v1/packing/calculate", json={
        "packages": [{"id": 1, "width": -1, "height": 10, "length": 10, "weight": 5}]
    })
    assert response.status_code == 422

def test_missing_field_is_rejected():
    response = client.post("/api/v1/packing/calculate", json={
        "packages": [{"id": 1, "width": 10, "height": 10, "weight": 5}]
    })
    assert response.status_code == 422

def test_unfit_package_returns_422_not_500():
    response = client.post("/api/v1/packing/calculate", json={
        "packages": [{"id": 1, "width": 500, "height": 500, "length": 500, "weight": 5}]
    })
    assert response.status_code == 422
    assert "cannot fit" in response.json()["detail"]
