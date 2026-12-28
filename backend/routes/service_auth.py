from flask import Blueprint, request, jsonify, render_template, redirect, session
from flask_login import login_user, logout_user
from werkzeug.security import generate_password_hash, check_password_hash

from backend.models.db_schema import db
from backend.models.service_models import Service

# =========================
# SERVICE AUTH BLUEPRINT
# =========================
service_auth_bp = Blueprint(
    "service_auth",
    __name__,
    url_prefix="/service"
)

# =========================
# PAGE ROUTES
# =========================
@service_auth_bp.route("/login", methods=["GET"])
def service_login_page():
    return render_template("service/service_login.html")


@service_auth_bp.route("/signup", methods=["GET"])
def service_signup_page():
    return render_template("service/service_signup.html")


# =========================
# API: SERVICE SIGNUP
# =========================
@service_auth_bp.route("/api/signup", methods=["POST"])
def service_signup():
    data = request.get_json()

    # Prevent duplicate signup
    if Service.query.filter_by(email=data["email"]).first():
        return jsonify({
            "status": "error",
            "message": "Service already exists"
        }), 409

    service_category = data.get("service_category", "NON_EMERGENCY")

    # 🔒 Force emergency_type only if EMERGENCY
    if service_category == "EMERGENCY":
        emergency_type = data.get("emergency_type")
    else:
        emergency_type = None

    service = Service(
        service_name=data["service_name"],
        email=data["email"],
        password=generate_password_hash(data["password"]),
        service_type=data.get("service_type"),
        service_category=service_category,
        emergency_type=emergency_type,
        approved=0
    )

    db.session.add(service)
    db.session.commit()

    return jsonify({"status": "success"})


# =========================
# API: SERVICE LOGIN
# =========================
@service_auth_bp.route("/api/login", methods=["POST"])
def service_login():
    data = request.get_json()

    service = Service.query.filter_by(email=data["email"]).first()

    if not service or not check_password_hash(service.password, data["password"]):
        return jsonify({
            "status": "error",
            "message": "Invalid credentials"
        }), 401

    # ✅ CREATE FLASK SESSION
    login_user(service)
    session["role"] = "service"

    return jsonify({
        "status": "success",
        "service_id": service.id,
        "approved": service.approved,
        "service_category": service.service_category,
        "emergency_type": service.emergency_type
    })

from flask_login import current_user, login_required
# =========================
# SERVICE LOGOUT
# =========================
@service_auth_bp.route("/logout", methods=["GET"])
def service_logout():
    logout_user()
    session.clear()
    return redirect("/service/login")