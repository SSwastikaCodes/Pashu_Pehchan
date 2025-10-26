from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from pymongo.errors import DuplicateKeyError
from datetime import datetime
from ..services.db import get_db
from ..utils.security import hash_password, verify_password, is_locked, register_failed_login, reset_failed_login
from ..models.schemas import RegisterRequest, LoginRequest

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    try:
        data = RegisterRequest.model_validate_json(request.data)
    except Exception as e:
        return jsonify({"error": "Invalid request", "detail": str(e)}), 400

    db = get_db()
    user_doc = {
        "email": data.email,
        "username": data.username,
        "passwordHash": hash_password(data.password),
        "createdAt": datetime.utcnow(),
    }
    try:
        db["users"].insert_one(user_doc)
    except DuplicateKeyError:
        return jsonify({"error": "Email or username already exists"}), 409

    return jsonify({"message": "User registered successfully"}), 201


@auth_bp.post("/login")
def login():
    try:
        data = LoginRequest.model_validate_json(request.data)
    except Exception as e:
        return jsonify({"error": "Invalid request", "detail": str(e)}), 400

    identifier = data.username_or_email
    if is_locked(identifier):
        return jsonify({"error": "Account temporarily locked. Try again later."}), 423

    db = get_db()
    user = db["users"].find_one({"$or": [{"email": identifier}, {"username": identifier}]})
    if not user or not verify_password(data.password, user.get("passwordHash", "")):
        register_failed_login(identifier)
        return jsonify({"error": "Invalid credentials"}), 401

    reset_failed_login(identifier)
    access_token = create_access_token(identity=str(user["_id"]))
    return jsonify({"access_token": access_token}), 200
