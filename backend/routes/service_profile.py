from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user

from backend.models.db_schema import db
from backend.models.service_profile_model import ServiceProfile

# =========================
# Blueprint
# =========================
service_profile_bp = Blueprint("service_profile", __name__)

# =====================================================
# ✅ PAGE ROUTE — OPEN SERVICE PROFILE FORM
# =====================================================
@service_profile_bp.route("/service/profile", methods=["GET"])
@login_required
def service_profile_page():
    """
    Renders the Service Profile HTML page
    """
    return render_template("service/profile.html")


# =====================================================
# FETCH SERVICE PROFILE (API)
# =====================================================
@service_profile_bp.route("/service/profile/data", methods=["GET"])
@login_required
def get_service_profile():
    profile = ServiceProfile.query.filter_by(
        service_id=current_user.id
    ).first()

    if not profile:
        return jsonify({}), 200

    return jsonify({
        "activity_type": profile.activity_type,
        "food_type": profile.food_type,
        "budget_level": profile.budget_level,
        "crowd_level": profile.crowd_level,
        "mobility_support": profile.mobility_support,
        "safety_notes": profile.safety_notes
    }), 200


# =====================================================
# SAVE / UPDATE SERVICE PROFILE (API)
# =====================================================
@service_profile_bp.route("/service/profile/data", methods=["POST"])
@login_required
def save_service_profile():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid request data"}), 400

    profile = ServiceProfile.query.filter_by(
        service_id=current_user.id
    ).first()

    if not profile:
        profile = ServiceProfile(service_id=current_user.id)

    profile.activity_type = data.get("activity_type")
    profile.food_type = data.get("food_type")
    profile.budget_level = int(data.get("budget_level", 0)) or None
    profile.crowd_level = int(data.get("crowd_level", 0)) or None
    profile.mobility_support = data.get("mobility_support")
    profile.safety_notes = data.get("safety_notes")

    db.session.add(profile)
    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Service profile saved successfully"
    }), 200
