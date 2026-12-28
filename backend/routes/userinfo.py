from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from backend.models.db_schema import db
from werkzeug.security import check_password_hash, generate_password_hash

userinfo_bp = Blueprint('userinfo', __name__)

# =========================
# USER INFO PAGE
# =========================
@userinfo_bp.route('/tourist/userinfo-page')
@login_required
def userinfo_page():
    return render_template('tourist/userinfo.html')


# =========================
# GET USER INFO (API)
# =========================
@userinfo_bp.route('/tourist/userinfo', methods=['GET'])
@login_required
def get_userinfo():
    return jsonify({
        "name": current_user.name,
        "email": current_user.email,
        "age": current_user.age,
        "gender": current_user.gender,
        "mobile": current_user.mobile
    })


# =========================
# UPDATE USER INFO (API)
# =========================
@userinfo_bp.route('/tourist/userinfo', methods=['POST'])
@login_required
def update_userinfo():
    data = request.json

    current_user.name = data.get('name')
    current_user.age = data.get('age')
    current_user.gender = data.get('gender')
    current_user.mobile = data.get('mobile')

    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "User info updated"
    })


# =========================
# CHANGE PASSWORD (API)
# =========================
@userinfo_bp.route('/tourist/change-password', methods=['POST'])
@login_required
def change_tourist_password():
    """Change tourist password"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"success": False, "message": "No data provided"}), 400
        
        current_password = data.get("current_password")
        new_password = data.get("new_password")
        
        if not current_password or not new_password:
            return jsonify({
                "success": False,
                "message": "Current password and new password are required"
            }), 400
        
        # Verify current password
        if not check_password_hash(current_user.password, current_password):
            return jsonify({
                "success": False,
                "message": "Current password is incorrect"
            }), 401
        
        # Validate new password
        if len(new_password) < 6:
            return jsonify({
                "success": False,
                "message": "New password must be at least 6 characters long"
            }), 400
        
        # Update password
        current_user.password = generate_password_hash(new_password)
        db.session.commit()
        
        return jsonify({
            "success": True,
            "message": "Password updated successfully"
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": f"Error changing password: {str(e)}"
        }), 500

