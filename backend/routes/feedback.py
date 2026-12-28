from flask import Blueprint, jsonify, request
from flask_login import current_user
from backend.models.db_schema import db
from backend.models.feedback_model import (
    ServiceFeedback,
    get_service_average_rating,
    get_all_feedbacks_for_service,
    add_or_update_feedback,
    get_user_feedback_for_service
)

# =========================
# FEEDBACK BLUEPRINT
# =========================
feedback_bp = Blueprint(
    "feedback",
    __name__,
    url_prefix="/api/feedback"
)


# =========================
# API: ADD/UPDATE FEEDBACK FOR A SERVICE
# =========================
@feedback_bp.route("/add", methods=["POST"])
def add_feedback():
    """
    Add or update feedback for a service.
    
    Request JSON:
    {
        "service_id": <int>,
        "rating": <int 1-5>,
        "comment": "<optional string>"
    }
    """
    # 🔐 Auth check
    if not current_user.is_authenticated:
        return jsonify({"error": "unauthorized"}), 401

    try:
        data = request.get_json()
        
        # Validate input
        if not data or "service_id" not in data or "rating" not in data:
            return jsonify({
                "error": "Missing required fields: service_id, rating"
            }), 400

        service_id = data.get("service_id")
        rating = data.get("rating")
        comment = data.get("comment")
        
        # Clean up comment - handle None and strip whitespace
        if comment:
            comment = str(comment).strip() or None
        else:
            comment = None

        # Validate rating
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            return jsonify({
                "error": "Rating must be an integer between 1 and 5"
            }), 400

        user_id = current_user.id

        # Use helper function to add/update feedback
        result = add_or_update_feedback(service_id, user_id, rating, comment)

        if result["success"]:
            return jsonify({
                "success": True,
                "message": result["message"],
                "feedback": result["feedback"]
            }), 201
        else:
            return jsonify({
                "success": False,
                "error": result.get("error", "Unknown error")
            }), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# API: GET SERVICE RATING & FEEDBACKS
# =========================
@feedback_bp.route("/service/<int:service_id>", methods=["GET"])
def get_service_feedbacks(service_id):
    """
    Get all feedbacks for a service with average rating.
    
    Query params:
    - limit: number of feedbacks to return (default 10)
    - offset: pagination offset (default 0)
    """
    try:
        limit = request.args.get("limit", 10, type=int)
        offset = request.args.get("offset", 0, type=int)

        # Validate pagination
        if limit > 100:
            limit = 100
        if offset < 0:
            offset = 0

        # Get average rating and feedback count
        rating_data = get_service_average_rating(service_id)

        # Get all feedbacks for the service
        feedbacks = get_all_feedbacks_for_service(service_id, limit, offset)

        return jsonify({
            "success": True,
            "service_id": service_id,
            "average_rating": rating_data["average_rating"],
            "total_feedbacks": rating_data["total_feedbacks"],
            "feedbacks": feedbacks,
            "limit": limit,
            "offset": offset
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# API: GET USER'S FEEDBACK FOR A SERVICE
# =========================
@feedback_bp.route("/user/<int:service_id>", methods=["GET"])
def get_user_service_feedback(service_id):
    """
    Get the current user's feedback for a specific service.
    Returns null if user hasn't rated the service yet.
    """
    # 🔐 Auth check
    if not current_user.is_authenticated:
        return jsonify({"error": "unauthorized"}), 401

    try:
        user_id = current_user.id
        feedback = get_user_feedback_for_service(service_id, user_id)

        if feedback:
            return jsonify({
                "success": True,
                "feedback": feedback.to_dict()
            }), 200
        else:
            return jsonify({
                "success": True,
                "feedback": None,
                "message": "User has not rated this service yet"
            }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =========================
# API: DELETE FEEDBACK (Optional - for admin or user who created it)
# =========================
@feedback_bp.route("/delete/<int:feedback_id>", methods=["DELETE"])
def delete_feedback(feedback_id):
    """
    Delete a feedback. Only the user who created it or admin can delete.
    """
    # 🔐 Auth check
    if not current_user.is_authenticated:
        return jsonify({"error": "unauthorized"}), 401

    try:
        feedback = ServiceFeedback.query.get(feedback_id)

        if not feedback:
            return jsonify({"error": "Feedback not found"}), 404

        # Check authorization (only creator or admin can delete)
        if feedback.user_id != current_user.id:
            return jsonify({"error": "You can only delete your own feedback"}), 403

        db.session.delete(feedback)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Feedback deleted successfully"
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# =========================
# API: GET AVERAGE RATING ONLY
# =========================
@feedback_bp.route("/rating/<int:service_id>", methods=["GET"])
def get_service_rating(service_id):
    """
    Get only the average rating for a service (lightweight endpoint).
    """
    try:
        rating_data = get_service_average_rating(service_id)

        return jsonify({
            "success": True,
            "service_id": service_id,
            "average_rating": rating_data["average_rating"],
            "total_feedbacks": rating_data["total_feedbacks"]
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
