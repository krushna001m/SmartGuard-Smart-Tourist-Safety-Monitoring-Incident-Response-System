from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user
from backend.models.db_schema import db, DangerZone
from backend.models.service_models import ServiceLocation
from backend.models.reported_zone import ReportedDangerZone
from backend.models.reported_tourist_spot import ReportedTouristSpot
from backend.services.danger_zone_service import mark_expired_zones_invisible
from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash

service_dashboard_bp = Blueprint(
    "service_dashboard",
    __name__,
    url_prefix="/service"
)

# =========================
# PAGE ROUTES (PROTECTED)
# =========================
@service_dashboard_bp.route("/dashboard", methods=["GET"])
@login_required
def service_dashboard_page():
    return render_template("service/dashboard.html")


@service_dashboard_bp.route("/info", methods=["GET"])
@login_required
def service_info_page():
    """Render the service info page"""
    return render_template("service/service_info.html")

from backend.models.sos_alert_model import SOSAlert

@service_dashboard_bp.route("/api/alerts", methods=["GET"])
@login_required
def get_service_alerts():

    # Only EMERGENCY services
    if current_user.service_category != "EMERGENCY":
        return jsonify([])

    service_type = current_user.emergency_type

    if not service_type:
        return jsonify([])

    service_type = service_type.strip().upper()

    alerts = (
        SOSAlert.query
        .filter(SOSAlert.emergency_type.isnot(None))   # 🔥 skip old NULL rows
        .filter(db.func.upper(SOSAlert.emergency_type) == service_type)
        .order_by(SOSAlert.created_at.desc())
        .all()
    )

    return jsonify([{
        "id": a.id,
        "tourist_id": a.tourist_id,
        "lat": a.latitude,
        "lng": a.longitude,
        "emergency_type": a.emergency_type,
        "time": a.created_at.strftime("%d %b %Y, %H:%M"),
        "status": a.status
    } for a in alerts])





@service_dashboard_bp.route("/alerts")
@login_required
def service_alerts_page():
    return render_template("service/alerts.html")


@service_dashboard_bp.route("/api/me", methods=["GET"])
@login_required
def get_current_service():
    return jsonify({
        "id": current_user.id,
        "service_name": current_user.service_name,
        "service_category": current_user.service_category,
        "emergency_type": current_user.emergency_type
    })

@service_dashboard_bp.route("/location", methods=["GET"])
@login_required
def service_location_page():
    return render_template("service/location_manager.html")


@service_dashboard_bp.route("/danger-zones", methods=["GET"])
@login_required
def service_danger_zone_page():
    return render_template("service/danger_zone_manager.html")


@service_dashboard_bp.route("/tourist-spots", methods=["GET"])
@login_required
def service_tourist_spot_page():
    return render_template("service/tourist_spot_manager.html")


# =========================
# SERVICE LOCATION APIs
# =========================
@service_dashboard_bp.route("/api/location", methods=["POST"])
@login_required
def save_service_location():
    data = request.get_json() or {}

    # One location per service → overwrite
    ServiceLocation.query.filter_by(
        service_id=current_user.id
    ).delete()

    loc = ServiceLocation(
        service_id=current_user.id,
        latitude=data.get("latitude"),
        longitude=data.get("longitude")
    )

    db.session.add(loc)
    db.session.commit()

    return jsonify({"status": "saved"})


@service_dashboard_bp.route("/api/location/<int:service_id>", methods=["GET"])
@login_required
def get_service_location(service_id):

    # 🔐 Prevent cross-service access
    if service_id != current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    loc = ServiceLocation.query.filter_by(service_id=service_id).first()

    if not loc:
        return jsonify({"message": "Location not set"}), 404

    return jsonify({
        "latitude": loc.latitude,
        "longitude": loc.longitude
    })


# =========================
# DANGER ZONE APIs (SERVICE)
# =========================

# CREATE
@service_dashboard_bp.route("/api/report-zone", methods=["POST"])
@login_required
def report_zone():
    data = request.get_json() or {}

    # Parse the 'until' date if provided
    until_date = None
    if data.get("until"):
        try:
            # Get the ISO datetime sent by frontend
            # JavaScript's toISOString() ALREADY converts to UTC
            # So we just parse and store as-is
            until_iso = data.get("until")
            until_date = datetime.fromisoformat(until_iso.replace('Z', '+00:00'))
                
        except (ValueError, AttributeError) as e:
            return jsonify({"error": f"Invalid 'until' date format: {str(e)}"}), 400

    zone = ReportedDangerZone(
        service_id=current_user.id,
        latitude=data.get("lat"),
        longitude=data.get("lng"),
        radius=data.get("radius"),
        risk_type=data.get("riskType"),
        approved=False,
        until=until_date,
        visibility=data.get("visibility", True)
    )

    db.session.add(zone)
    db.session.commit()

    return jsonify({
        "status": "submitted",
        "zone": zone.to_dict()
    })


# READ
@service_dashboard_bp.route("/api/zones/<int:service_id>", methods=["GET"])
@login_required
def get_service_zones(service_id):

    if service_id != current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    # ✅ Auto-update all expired zones in DB before returning
    mark_expired_zones_invisible()
    
    zones = ReportedDangerZone.query.filter_by(service_id=service_id).all()
    
    return jsonify([z.to_dict() for z in zones])


# UPDATE
@service_dashboard_bp.route("/api/zone/<int:zone_id>", methods=["PUT"])
@login_required
def update_zone(zone_id):
    data = request.get_json() or {}

    zone = ReportedDangerZone.query.get_or_404(zone_id)

    # Ownership check
    if zone.service_id != current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    zone.risk_type = data.get("riskType", zone.risk_type)
    zone.radius = data.get("radius", zone.radius)
    zone.visibility = data.get("visibility", zone.visibility)

    # Parse the 'until' date if provided
    if data.get("until"):
        try:
            until_iso = data.get("until")
            # JavaScript's toISOString() already converts to UTC
            # Just parse and store as-is
            zone.until = datetime.fromisoformat(until_iso.replace('Z', '+00:00'))
        except (ValueError, AttributeError) as e:
            return jsonify({"error": f"Invalid 'until' date format: {str(e)}"}), 400
    elif "until" in data and data.get("until") is None:
        # Allow clearing the until date
        zone.until = None

    # Editing resets approval
    zone.approved = False

    # 🔥 Remove live danger zone if existed
    DangerZone.query.filter_by(
        reported_zone_id=zone.id
    ).delete()

    db.session.commit()

    return jsonify({
        "status": "updated",
        "zone": zone.to_dict()
    })


# DELETE (CASCADE SAFE)
@service_dashboard_bp.route("/api/zone/<int:zone_id>", methods=["DELETE"])
@login_required
def delete_zone(zone_id):

    zone = ReportedDangerZone.query.get_or_404(zone_id)

    # Ownership check
    if zone.service_id != current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    # 🔥 Remove linked live zone
    DangerZone.query.filter_by(
        reported_zone_id=zone.id
    ).delete()

    db.session.delete(zone)
    db.session.commit()

    return jsonify({"status": "deleted"})


# =========================
# TOURIST SPOT APIs (SERVICE)
# =========================

# CREATE
@service_dashboard_bp.route("/api/report-spot", methods=["POST"])
@login_required
def report_tourist_spot():
    data = request.get_json() or {}

    spot = ReportedTouristSpot(
        service_id=current_user.id,
        name=data.get("name"),
        description=data.get("description"),
        latitude=data.get("lat"),
        longitude=data.get("lng"),
        spot_type=data.get("spotType"),
        approved=False
    )

    db.session.add(spot)
    db.session.commit()

    return jsonify({
        "status": "submitted",
        "spot": spot.to_dict()
    })


# READ
@service_dashboard_bp.route("/api/spots/<int:service_id>", methods=["GET"])
@login_required
def get_service_spots(service_id):

    if service_id != current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    spots = ReportedTouristSpot.query.filter_by(service_id=service_id).all()
    return jsonify([s.to_dict() for s in spots])


# UPDATE
@service_dashboard_bp.route("/api/spot/<int:spot_id>", methods=["PUT"])
@login_required
def update_tourist_spot(spot_id):
    data = request.get_json() or {}

    spot = ReportedTouristSpot.query.get_or_404(spot_id)

    # Ownership check
    if spot.service_id != current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    spot.name = data.get("name", spot.name)
    spot.description = data.get("description", spot.description)
    spot.spot_type = data.get("spotType", spot.spot_type)

    # Editing resets approval
    spot.approved = False

    db.session.commit()

    return jsonify({
        "status": "updated",
        "spot": spot.to_dict()
    })


# DELETE
@service_dashboard_bp.route("/api/spot/<int:spot_id>", methods=["DELETE"])
@login_required
def delete_tourist_spot(spot_id):

    spot = ReportedTouristSpot.query.get_or_404(spot_id)

    # Ownership check
    if spot.service_id != current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    db.session.delete(spot)
    db.session.commit()

    return jsonify({"status": "deleted"})


# =========================
# SERVICE INFO & PROFILE MANAGEMENT
# =========================

# =====================================================
# GET SERVICE INFORMATION (API)
# =====================================================
@service_dashboard_bp.route("/api/info", methods=["GET"])
@login_required
def get_service_info():
    """Get service information for the info page"""
    try:
        # Determine service_type to display
        service_type_display = current_user.service_type
        if not service_type_display and current_user.service_category == "EMERGENCY":
            service_type_display = current_user.emergency_type
        
        # Format time objects properly (db.Time objects don't have strftime)
        opening_time_str = ""
        closing_time_str = ""
        
        if current_user.opening_time:
            opening_time_str = str(current_user.opening_time)[:5]  # HH:MM
        else:
            opening_time_str = "09:00"
            
        if current_user.closing_time:
            closing_time_str = str(current_user.closing_time)[:5]  # HH:MM
        else:
            closing_time_str = "21:00"
        
        return jsonify({
            "name": current_user.service_name,
            "email": current_user.email,
            "category": current_user.service_category,
            "service_type": service_type_display or "Not specified",
            "emergency_type": current_user.emergency_type,
            "opening_time": opening_time_str,
            "closing_time": closing_time_str,
            "success": True
        }), 200
    except Exception as e:
        print(f"Error in get_service_info: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "success": False,
            "message": f"Error loading service info: {str(e)}"
        }), 500


# =====================================================
# UPDATE SERVICE PROFILE (API)
# =====================================================
@service_dashboard_bp.route("/update-profile", methods=["POST"])
@login_required
def update_service_profile():
    """Update service profile information"""
    try:
        from datetime import datetime as dt
        
        data = request.get_json()
        
        if not data:
            return jsonify({"success": False, "message": "No data provided"}), 400
        
        # Update basic info
        if "name" in data:
            current_user.service_name = data["name"]
        
        # Update timing - convert string to time object
        if "opening_time" in data and data["opening_time"]:
            try:
                # Convert "HH:MM" string to time object
                time_obj = dt.strptime(data["opening_time"], "%H:%M").time()
                current_user.opening_time = time_obj
            except ValueError as e:
                return jsonify({"success": False, "message": f"Invalid opening_time format: {str(e)}"}), 400
        
        if "closing_time" in data and data["closing_time"]:
            try:
                # Convert "HH:MM" string to time object
                time_obj = dt.strptime(data["closing_time"], "%H:%M").time()
                current_user.closing_time = time_obj
            except ValueError as e:
                return jsonify({"success": False, "message": f"Invalid closing_time format: {str(e)}"}), 400
        
        db.session.commit()
        
        return jsonify({
            "success": True,
            "message": "Service profile updated successfully"
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": f"Error updating profile: {str(e)}"
        }), 500


# =====================================================
# CHANGE PASSWORD (API)
# =====================================================
@service_dashboard_bp.route("/change-password", methods=["POST"])
@login_required
def change_service_password():
    """Change service password"""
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
