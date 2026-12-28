from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from datetime import datetime

from backend.models.db_schema import db
from backend.models.sos_alert_model import SOSAlert   # 🔥 REAL MODEL

emergency_bp = Blueprint(
    'emergency',
    __name__,
    url_prefix="/emergency"
)

# =========================
# TRIGGER SOS (REAL)
# =========================
@emergency_bp.route('/sos', methods=['POST'])
@login_required
def trigger_sos():
    data = request.get_json() or {}

    latitude = data.get("lat")
    longitude = data.get("lng")
    emergency_type = data.get("emergency_type")

    if not latitude or not longitude or not emergency_type:
        return jsonify({
            "status": "error",
            "message": "Missing data"
        }), 400

    alert = SOSAlert(
        tourist_id=current_user.id,
        latitude=latitude,
        longitude=longitude,
        emergency_type=emergency_type,
        status="NEW"
    )

    db.session.add(alert)
    db.session.commit()

    print("🚨 SOS SAVED:", alert.id, emergency_type)

    return jsonify({
        "status": "success",
        "alert_id": alert.id,
        "message": f"SOS sent to {emergency_type} services"
    })


# =========================
# GET ALL ALERTS (ADMIN)
# =========================
from backend.models.db_schema import User   # add this import

# =========================
# GET ALL ALERTS (ADMIN + SERVICE)
# =========================
@emergency_bp.route('/alerts', methods=['GET'])
@login_required
def get_all_alerts():
    alerts = (
        db.session.query(SOSAlert, User)
        .join(User, SOSAlert.tourist_id == User.id)
        .order_by(SOSAlert.created_at.desc())
        .all()
    )

    result = []
    for alert, user in alerts:
        result.append({
            "id": alert.id,
            "name": user.name,
            "mobile": user.mobile,                         # 🔥 match frontend
            "emergency_contact": user.emergency_contact,   # 🔥 match frontend
            "emergency_type": alert.emergency_type,        # 🔥 NEW
            "lat": alert.latitude,                         # 🔥 match frontend
            "lng": alert.longitude,                        # 🔥 match frontend
            "time": alert.created_at.strftime("%d %b %Y, %H:%M"),
            "status": alert.status
        })

    return jsonify(result)

# =========================
# UPDATE ALERT STATUS
# =========================
@emergency_bp.route('/alerts/<int:alert_id>/status', methods=['POST'])
@login_required
def update_alert_status(alert_id):
    data = request.get_json()
    new_status = data.get("status")

    if new_status not in ["ACKNOWLEDGED", "RESOLVED"]:
        return jsonify({"status": "error", "message": "Invalid status"}), 400

    alert = SOSAlert.query.get_or_404(alert_id)
    alert.status = new_status
    db.session.commit()

    return jsonify({
        "status": "success",
        "alert_id": alert.id,
        "new_status": alert.status
    })

# =========================
# GET ALERTS FOR SERVICE (FILTERED)
# =========================
from backend.models.service_models import Service

@emergency_bp.route('/service/alerts', methods=['GET'])
@login_required
def get_service_alerts():
    # current_user is Service here
    service = Service.query.get(current_user.id)

    # Only emergency services should see alerts
    if not service or service.service_category != "EMERGENCY":
        return jsonify([])

    emergency_type = service.emergency_type
    if not emergency_type:
        return jsonify([])
    emergency_type = emergency_type.strip().upper()

    alerts = (
        db.session.query(SOSAlert, User)
        .join(User, SOSAlert.tourist_id == User.id)
        .filter(SOSAlert.emergency_type.isnot(None))
        .filter(db.func.upper(SOSAlert.emergency_type) == emergency_type)   # 🔥 CORE FILTER
        .order_by(SOSAlert.created_at.desc())
        .all()
    )

    result = []
    for alert, user in alerts:
        result.append({
            "id": alert.id,
            "name": user.name,
            "mobile": user.mobile,
            "emergency_contact": user.emergency_contact,
            "emergency_type": alert.emergency_type,
            "lat": alert.latitude,
            "lng": alert.longitude,
            "time": alert.created_at.strftime("%d %b %Y, %H:%M"),
            "status": alert.status
        })

    return jsonify(result)
