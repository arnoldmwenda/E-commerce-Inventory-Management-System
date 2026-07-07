"""
tests/test_openfoodfacts.py

Tests for the OpenFoodFacts service. We mock requests.get so these
tests don't actually hit the internet. This module doesn't touch
auth at all, so nothing changes here.
"""

import sys
import os
from unittest.mock import patch, Mock
import requests

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services import openfoodfacts


@patch("services.openfoodfacts.requests.get")
def test_get_product_success(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "status": 1,
        "product": {
            "product_name": "Nutella",
            "brands": "Ferrero",
            "ingredients_text": "sugar, palm oil, hazelnuts"
        }
    }
    mock_get.return_value = mock_response

    result = openfoodfacts.get_product_by_barcode("3017620422003")

    assert result["product_name"] == "Nutella"
    assert result["brand"] == "Ferrero"


@patch("services.openfoodfacts.requests.get")
def test_get_product_not_found(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"status": 0}
    mock_get.return_value = mock_response

    result = openfoodfacts.get_product_by_barcode("0000000000000")

    assert result is None


@patch("services.openfoodfacts.requests.get")
def test_get_product_bad_status_code(mock_get):
    mock_response = Mock()
    mock_response.status_code = 500
    mock_get.return_value = mock_response

    result = openfoodfacts.get_product_by_barcode("3017620422003")

    assert result is None


@patch("services.openfoodfacts.requests.get")
def test_get_product_timeout(mock_get):
    mock_get.side_effect = requests.exceptions.Timeout

    result = openfoodfacts.get_product_by_barcode("3017620422003")

    assert result is None


@patch("services.openfoodfacts.requests.get")
def test_search_by_name_success(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "products": [
            {"code": "111", "product_name": "Nutella", "brands": "Ferrero"},
            {"code": "222", "product_name": "Nutella B-ready", "brands": "Ferrero"}
        ]
    }
    mock_get.return_value = mock_response

    results = openfoodfacts.search_products_by_name("Nutella")

    assert len(results) == 2
    assert results[0]["product_name"] == "Nutella"


@patch("services.openfoodfacts.requests.get")
def test_search_by_name_no_results(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"products": []}
    mock_get.return_value = mock_response

    results = openfoodfacts.search_products_by_name("asdkfjaslkdfj")

    assert results == []
