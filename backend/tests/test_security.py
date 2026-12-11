
import os

import pytest

from fastapi.testclient import TestClient

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

from app import models
from app.auth_models import User

from app.security import (
    hash_password,
    verify_password
)


TEST_PASSWORD = "EduSetu-Test-Password-123!"


@pytest.fixture
def client():
    url = os.environ.get("TEST_DATABASE_URL")

    if not url:
        pytest.fail("TEST_DATABASE_URL is required")

    if make_url(url).database != "edusetu_test":
        raise RuntimeError(
            "Dedicated test database required"
        )

    engine = create_engine(url)

    TestSession = sessionmaker(
        bind=engine,
        expire_on_commit=False
    )

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with TestSession() as db:
        district = models.District(
            name="Demo District",
            state="Andhra Pradesh"
        )

        db.add(district)
        db.flush()

        school_a = models.Institution(
            name="School A",
            code="TEST-A",
            institution_type="school",
            district_id=district.id,
            address="Demo"
        )

        school_b = models.Institution(
            name="School B",
            code="TEST-B",
            institution_type="school",
            district_id=district.id,
            address="Demo"
        )

        db.add_all([school_a, school_b])
        db.flush()

        db.add_all([
            User(
                full_name="Test Platform Admin",
                email="admin@example.com",
                role="platform_admin",
                password_hash=hash_password(TEST_PASSWORD)
            ),
            User(
                full_name="School A Admin",
                email="schoola@example.com",
                role="institution_admin",
                institution_id=school_a.id,
                password_hash=hash_password(TEST_PASSWORD)
            ),
            User(
                full_name="Test Officer",
                email="officer@example.com",
                role="government_officer",
                password_hash=hash_password(TEST_PASSWORD)
            )
        ])

        from datetime import date

        db.add_all([
            models.Student(
                institution_id=school_a.id,
                admission_number="A-001",
                full_name="Demo Student A",
                date_of_birth=date(2011, 1, 1)
            ),
            models.Student(
                institution_id=school_b.id,
                admission_number="B-001",
                full_name="Demo Student B",
                date_of_birth=date(2011, 1, 1)
            )
        ])

        db.commit()

    def override_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def login(client, email="admin@example.com"):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": TEST_PASSWORD
        }
    )

    assert response.status_code == 200

    return {
        "Authorization":
            "Bearer " + response.json()["access_token"]
    }


def test_password_hash():
    hashed = hash_password(TEST_PASSWORD)

    assert hashed != TEST_PASSWORD
    assert hashed.startswith("$argon2id$")
    assert verify_password(TEST_PASSWORD, hashed)
    assert not verify_password("wrong-password", hashed)


def test_login_success(client):
    headers = login(client)

    response = client.get(
        "/api/v1/auth/me",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["role"] == "platform_admin"
    assert "password_hash" not in response.json()


def test_invalid_password(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@example.com",
            "password": "wrong-password"
        }
    )

    assert response.status_code == 401


def test_unauthenticated_students(client):
    response = client.get("/api/v1/students/")

    assert response.status_code == 401


def test_institution_isolation(client):
    headers = login(client, "schoola@example.com")

    response = client.get(
        "/api/v1/students/",
        headers=headers
    )

    assert response.status_code == 200

    students = response.json()

    assert len(students) == 1
    assert students[0]["full_name"] == "Demo Student A"

    response = client.get(
        "/api/v1/students/2",
        headers=headers
    )

    assert response.status_code == 404


def test_government_private_data_denied(client):
    headers = login(client, "officer@example.com")

    response = client.get(
        "/api/v1/students/",
        headers=headers
    )

    assert response.status_code == 403


def test_refresh_token_rotation(client):
    login(client)

    old_cookie = client.cookies.get("edusetu_refresh")

    response = client.post("/api/v1/auth/refresh")

    assert response.status_code == 200

    new_cookie = client.cookies.get("edusetu_refresh")

    assert old_cookie != new_cookie


def test_logout_revokes_access(client):
    headers = login(client)

    response = client.post("/api/v1/auth/logout")

    assert response.status_code == 204

    response = client.get(
        "/api/v1/auth/me",
        headers=headers
    )

    assert response.status_code == 401


def test_role_escalation_denied(client):
    headers = login(client, "schoola@example.com")

    response = client.post(
        "/api/v1/users/",
        headers=headers,
        json={
            "full_name": "Unauthorized Admin",
            "email": "unauthorized@example.com",
            "password": TEST_PASSWORD,
            "role": "platform_admin"
        }
    )

    assert response.status_code == 403
