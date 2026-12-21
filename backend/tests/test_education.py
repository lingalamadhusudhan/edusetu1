
import os

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.dependencies import get_current_user
from app.auth_models import User


@pytest.fixture
def client():
    database_url = os.environ.get(
        "TEST_DATABASE_URL"
    )

    if not database_url:
        pytest.skip(
            "TEST_DATABASE_URL is not configured"
        )

    url = make_url(database_url)

    # Safety check: only use the dedicated test database.
    if url.database != "edusetu_test":
        raise RuntimeError(
            "Tests require the edusetu_test database"
        )

    test_engine = create_engine(database_url)

    TestSession = sessionmaker(
        bind=test_engine,
        expire_on_commit=False
    )

    Base.metadata.drop_all(test_engine)
    Base.metadata.create_all(test_engine)

    def override_get_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: User(
        id=1,
        full_name="Test Platform Admin",
        email="test-admin@example.com",
        password_hash="unused",
        role="platform_admin"
    )

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(test_engine)
        test_engine.dispose()


def create_district(client):
    response = client.post(
        "/api/v1/districts/",
        json={
            "name": "Guntur",
            "state": "Andhra Pradesh"
        }
    )

    assert response.status_code == 201

    return response.json()["id"]


def test_district_crud(client):
    district_id = create_district(client)

    response = client.get(
        f"/api/v1/districts/{district_id}"
    )

    assert response.status_code == 200

    response = client.put(
        f"/api/v1/districts/{district_id}",
        json={
            "name": "Krishna",
            "state": "Andhra Pradesh"
        }
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Krishna"

    response = client.delete(
        f"/api/v1/districts/{district_id}"
    )

    assert response.status_code == 204

    response = client.get(
        f"/api/v1/districts/{district_id}"
    )

    assert response.status_code == 404


def test_duplicate_district(client):
    create_district(client)

    response = client.post(
        "/api/v1/districts/",
        json={"name": "Guntur"}
    )

    assert response.status_code == 409


def test_create_institution(client):
    district_id = create_district(client)

    response = client.post(
        "/api/v1/institutions/",
        json={
            "name": "Demo School",
            "code": "TEST-001",
            "institution_type": "school",
            "district_id": district_id,
            "address": "Demo Address"
        }
    )

    assert response.status_code == 201
    assert response.json()["institution_type"] == "school"


def test_invalid_institution_type(client):
    response = client.post(
        "/api/v1/institutions/",
        json={
            "name": "Demo Institution",
            "code": "TEST-002",
            "institution_type": "invalid",
            "district_id": 1,
            "address": "Demo Address"
        }
    )

    assert response.status_code == 422


def test_missing_student(client):
    response = client.get(
        "/api/v1/students/99999"
    )

    assert response.status_code == 404


def test_invalid_attendance_status(client):
    response = client.post(
        "/api/v1/attendance/",
        json={
            "enrollment_id": 1,
            "attendance_date": "2026-12-09",
            "status": "unknown"
        }
    )

    assert response.status_code == 422
