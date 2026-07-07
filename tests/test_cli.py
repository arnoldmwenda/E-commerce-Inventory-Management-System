"""
tests/test_cli.py

Tests for the CLI functions. We mock requests so no real API calls happen.
Since the CLI now logs in first, we set cli.auth_token directly instead
of calling cli.login() in every test.
"""

import sys
import os
from unittest.mock import patch, Mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import cli


def setup_function():
    """Runs before every test in this file - pretend we're already logged in."""
    cli.auth_token = "fake-test-token"


@patch("cli.requests.post")
@patch("builtins.input", side_effect=["admin", "admin123"])
def test_login_success(mock_input, mock_post):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"token": "abc123", "expires_in_minutes": 60}
    mock_post.return_value = mock_response

    result = cli.login()

    assert result is True
    assert cli.auth_token == "abc123"


@patch("cli.requests.post")
@patch("builtins.input", side_effect=["admin", "wrongpassword"])
def test_login_failure(mock_input, mock_post):
    mock_response = Mock()
    mock_response.status_code = 401
    mock_response.json.return_value = {"error": "Invalid username or password"}
    mock_post.return_value = mock_response

    result = cli.login()

    assert result is False


@patch("cli.requests.post")
@patch("builtins.input", side_effect=["3017620422003", "20", "4.99"])
def test_add_product(mock_input, mock_post):
    mock_response = Mock()
    mock_response.status_code = 201
    mock_response.json.return_value = {"id": 1, "product_name": "Nutella"}
    mock_post.return_value = mock_response

    cli.add_product()

    mock_post.assert_called_once()
    args, kwargs = mock_post.call_args
    assert kwargs["json"]["barcode"] == "3017620422003"
    assert kwargs["json"]["stock"] == 20
    assert kwargs["json"]["price"] == 4.99
    assert kwargs["headers"]["Authorization"] == "Bearer fake-test-token"


@patch("cli.requests.delete")
@patch("builtins.input", side_effect=["1"])
def test_delete_product(mock_input, mock_delete):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"message": "Item 1 deleted"}
    mock_delete.return_value = mock_response

    cli.delete_product()

    mock_delete.assert_called_once_with(
        "http://127.0.0.1:5000/inventory/1",
        headers={"Authorization": "Bearer fake-test-token"}
    )


@patch("cli.requests.patch")
@patch("builtins.input", side_effect=["1", "15", "5.99"])
def test_update_product(mock_input, mock_patch):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"id": 1, "stock": 15, "price": 5.99}
    mock_patch.return_value = mock_response

    cli.update_product()

    mock_patch.assert_called_once()
    args, kwargs = mock_patch.call_args
    assert kwargs["json"]["stock"] == 15
    assert kwargs["json"]["price"] == 5.99
    assert kwargs["headers"]["Authorization"] == "Bearer fake-test-token"


@patch("builtins.input", side_effect=["abc"])
def test_delete_product_invalid_id(mock_input, capsys):
    cli.delete_product()
    captured = capsys.readouterr()
    assert "must be a number" in captured.out


@patch("cli.requests.get")
def test_view_inventory_empty(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = []
    mock_get.return_value = mock_response

    cli.view_inventory()
    mock_get.assert_called_once_with(
        "http://127.0.0.1:5000/inventory",
        headers={"Authorization": "Bearer fake-test-token"}
    )


@patch("cli.requests.get")
def test_view_inventory_expired_token(mock_get, capsys):
    mock_response = Mock()
    mock_response.status_code = 401
    mock_get.return_value = mock_response

    cli.view_inventory()
    captured = capsys.readouterr()
    assert "log in again" in captured.out
