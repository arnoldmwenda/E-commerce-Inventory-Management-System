"""
tests/test_api.py

Tests for the Flask API routes. We mock the OpenFoodFacts calls so
tests don't depend on the internet. Every request needs a valid token,
so the client fixture logs in once and reuses that token.
"""

import sys
import os
from unittest.mock import patch

import pytest

# so we can import app.py and inventory.py from the project root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import inventory
from app import create_app


@pytest.fixture
def client():
    """Gives each test a fresh Flask test client and a fresh inventory list."""
    # reset inventory before each test so tests don't affect each other
    from sample_data import sample_inventory
    inventory.inventory = list(sample_inventory)
    inventory.next_id = 3

    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


@pytest.fixture
def auth_headers(client):
    """Logs in and returns an Authorization header dict ready to use."""
    response = client.post("/login", json={"username": "admin", "password": "admin123"})
    token = response.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_get_all_inventory(client, auth_headers):
    response = client.get("/inventory", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.get_json()) == 2


def test_get_single_item(client, auth_headers):
    response = client.get("/inventory/1", headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()["product_name"] == "Nutella"


def test_get_item_not_found(client, auth_headers):
    response = client.get("/inventory/999", headers=auth_headers)
    assert response.status_code == 404


def test_get_inventory_without_token(client):
    response = client.get("/inventory")
    assert response.status_code == 401


@patch("routes.openfoodfacts.get_product_by_barcode")
def test_create_item(mock_get_product, client, auth_headers):
    mock_get_product.return_value = {
        "barcode": "1234567890123",
        "product_name": "Test Cereal",
        "brand": "TestBrand",
        "ingredients": "oats, sugar"
    }

    response = client.post("/inventory", headers=auth_headers, json={
        "barcode": "1234567890123",
        "stock": 10,
        "price": 3.49
    })

    assert response.status_code == 201
    data = response.get_json()
    assert data["product_name"] == "Test Cereal"
    assert data["stock"] == 10


def test_create_item_missing_barcode(client, auth_headers):
    response = client.post("/inventory", headers=auth_headers, json={"stock": 10, "price": 3.49})
    assert response.status_code == 400


def test_create_item_duplicate_barcode(client, auth_headers):
    response = client.post("/inventory", headers=auth_headers, json={
        "barcode": "3017620422003",  # already exists in sample data
        "stock": 10,
        "price": 3.49
    })
    assert response.status_code == 400


def test_create_item_invalid_price(client, auth_headers):
    response = client.post("/inventory", headers=auth_headers, json={
        "barcode": "9999999999999",
        "stock": 10,
        "price": "expensive"
    })
    assert response.status_code == 400


def test_update_item(client, auth_headers):
    response = client.patch("/inventory/1", headers=auth_headers, json={"stock": 100, "price": 9.99})
    assert response.status_code == 200
    data = response.get_json()
    assert data["stock"] == 100
    assert data["price"] == 9.99


def test_update_item_not_found(client, auth_headers):
    response = client.patch("/inventory/999", headers=auth_headers, json={"stock": 5})
    assert response.status_code == 404


def test_delete_item(client, auth_headers):
    response = client.delete("/inventory/1", headers=auth_headers)
    assert response.status_code == 200

    # confirm it's actually gone
    response = client.get("/inventory/1", headers=auth_headers)
    assert response.status_code == 404


def test_delete_item_not_found(client, auth_headers):
    response = client.delete("/inventory/999", headers=auth_headers)
    assert response.status_code == 404


@patch("routes.openfoodfacts.get_product_by_barcode")
def test_search_by_barcode(mock_get_product, client, auth_headers):
    mock_get_product.return_value = {
        "barcode": "3017620422003",
        "product_name": "Nutella",
        "brand": "Ferrero",
        "ingredients": "sugar, palm oil"
    }

    response = client.get("/search?barcode=3017620422003", headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()["product_name"] == "Nutella"


def test_search_no_params(client, auth_headers):
    response = client.get("/search", headers=auth_headers)
    assert response.status_code == 400
