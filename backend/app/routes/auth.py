from flask_jwt_extended import create_access_token, create_refresh_token
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)
from app import db
from app.models.user import User

auth_bp = Blueprint("auth", __name__)

# ---------------- REGISTER ----------------
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "user")   # ✅ role add

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already exists"}), 400

    hashed_password = generate_password_hash(password)

    new_user = User(
        name=name,
        email=email,
        password=hashed_password,
        role=role
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 201


# ---------------- LOGIN ----------------

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password, password):
        return jsonify({"error": "Invalid credentials"}), 401

    additional_claims = {
        "role": user.role
    }

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims=additional_claims
    )

    refresh_token = create_refresh_token(
        identity=str(user.id)
    )

    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token
    }), 200

# ---------------- PROFILE ----------------
@auth_bp.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role
    })


# ---------------- ADMIN ONLY ----------------
@auth_bp.route("/admin-only", methods=["GET"])
@jwt_required()
def admin_only():
    claims = get_jwt()

    if claims.get("role") != "admin":
        return jsonify({"error": "Admins only!"}), 403

    return jsonify({"message": "Welcome Admin 🔥"})

# ---------------- REFRESH TOKEN ----------------
@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():

    user_id = get_jwt_identity()

    user = User.query.get(int(user_id))

    additional_claims = {
        "role": user.role
    }

    new_access_token = create_access_token(
        identity=user_id,
        additional_claims=additional_claims
    )

    return jsonify({
        "access_token": new_access_token
    }), 200

# ---------------- LOGOUT ----------------
from app.models.token_blocklist import TokenBlocklist

@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():

    jti = get_jwt()["jti"]

    revoked_token = TokenBlocklist(jti=jti)

    db.session.add(revoked_token)
    db.session.commit()

    return jsonify({"message": "Successfully logged out"}), 200