

from functools import wraps
from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import generate_password_hash, check_password_hash

auth = Blueprint("auth", __name__)

users = [
    {
        "username": "admin",
        "password_hash": generate_password_hash("admin123")
    }
]

TOKEN_EXPIRY_MINUTES = 60


def find_user(username):
    for user in users:
        if user["username"] == username:
            return user
    return None


@auth.route("/login", methods=["POST"])
def login():
   
    data = request.get_json(silent=True)

    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"error": "username and password are required"}), 400

    user = find_user(data["username"])

    if user is None or not check_password_hash(user["password_hash"], data["password"]):
        return jsonify({"error": "Invalid username or password"}), 401

    payload = {
        "username": user["username"],
        "exp": datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRY_MINUTES)
    }

    token = jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")

    return jsonify({"token": token, "expires_in_minutes": TOKEN_EXPIRY_MINUTES}), 200


def token_required(route_function):
    
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or malformed Authorization header"}), 401

        token = auth_header.split(" ", 1)[1]

        try:
            jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        return route_function(*args, **kwargs)

    return wrapper
