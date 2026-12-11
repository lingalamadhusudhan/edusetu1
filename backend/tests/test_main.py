
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["application"] == "EduSetu"


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_education_levels():
    response = client.get("/api/education-levels")
    assert response.status_code == 200
    assert "Degree" in response.json()["levels"]


def test_roles():
    response = client.get("/api/roles")
    assert response.status_code == 200
    assert "parent" in response.json()["roles"]
