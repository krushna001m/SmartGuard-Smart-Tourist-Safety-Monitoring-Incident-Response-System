from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from backend.models.db_schema import db, User
from backend.models.preference_model import TouristPreference

# =========================
# Blueprint definition
# =========================
profile_bp = Blueprint("profile", __name__)

# =====================================================
# STEP 3.3 — SAVE / UPDATE AI TRAVEL PREFERENCES
# =====================================================
@profile_bp.route("/tourist/preferences", methods=["POST"])
@login_required
def save_tourist_preferences():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid request data"}), 400

    preference = TouristPreference.query.filter_by(
        tourist_id=current_user.id
    ).first()

    if not preference:
        preference = TouristPreference(tourist_id=current_user.id)

    # Safely assign values
    preference.activity_type = data.get("activity_type")
    preference.food_preference = data.get("food_preference")

    preference.crowd_tolerance = (
        int(data.get("crowd_tolerance"))
        if data.get("crowd_tolerance") is not None else None
    )

    preference.budget_level = (
        int(data.get("budget_level"))
        if data.get("budget_level") is not None else None
    )

    preference.mobility_level = data.get("mobility_level")

    db.session.add(preference)
    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Tourist preferences saved successfully"
    }), 200


# =====================================================
# STEP 3.4 — FETCH AI TRAVEL PREFERENCES
# =====================================================
@profile_bp.route("/tourist/preferences", methods=["GET"])
@login_required
def get_tourist_preferences():
    preference = TouristPreference.query.filter_by(
        tourist_id=current_user.id
    ).first()

    if not preference:
        return jsonify({}), 200

    return jsonify({
        "activity_type": preference.activity_type,
        "food_preference": preference.food_preference,
        "crowd_tolerance": preference.crowd_tolerance,
        "budget_level": preference.budget_level,
        "mobility_level": preference.mobility_level
    }), 200


# =====================================================
# MEDICAL PROFILE — FETCH (User Model)
# =====================================================
@profile_bp.route("/tourist/medical-profile", methods=["GET"])
@login_required
def get_medical_profile():
    user = User.query.get(current_user.id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify({
        "blood_type": user.blood_type,
        "allergies": user.allergies,
        "emergency_contact": user.emergency_contact,
        "medical_conditions": user.medical_conditions
    }), 200


# =====================================================
# MEDICAL PROFILE — SAVE / UPDATE (User Model)
# =====================================================
@profile_bp.route("/tourist/medical-profile", methods=["POST"])
@login_required
def save_medical_profile():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid request data"}), 400

    user = User.query.get(current_user.id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    user.blood_type = data.get("blood_type")
    user.allergies = data.get("allergies")
    user.emergency_contact = data.get("emergency_contact")
    user.medical_conditions = data.get("medical_conditions")

    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "Medical profile updated successfully"
    }), 200
