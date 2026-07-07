"""
tests/test_auth.py

Tests for the login endpoint and for the token_required decorator
protecting the inventory routes.
"""

import sys
import os

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_login_success(client):
    response = client.post("/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    assert "token" in response.get_json()


def test_login_wrong_password(client):
    response = client.post("/login", json={"username": "admin", "password": "wrongpass"})
    assert response.status_code == 401


def test_login_unknown_user(client):
    response = client.post("/login", json={"username": "nobody", "password": "admin123"})
    assert response.status_code == 401


def test_login_missing_fields(client):
    response = client.post("/login", json={"username": "admin"})
    assert response.status_code == 400


def test_inventory_requires_token(client):
    """No Authorization header at all -> 401."""
    response = client.get("/inventory")
    assert response.status_code == 401


def test_inventory_rejects_bad_token(client):
    response = client.get("/inventory", headers={"Authorization": "Bearer not.a.real.token"})
    assert response.status_code == 401


def test_inventory_works_with_valid_token(client):
    login_response = client.post("/login", json={"username": "admin", "password": "admin123"})
    token = login_response.get_json()["token"]

    response = client.get("/inventory", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
